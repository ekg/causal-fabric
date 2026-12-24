"""Lane-local tests for round18_heterodox7 (Wave-13 independent audit)."""
import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox7 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox7"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_results_and_manifest_schema():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_heterodox7"
    assert res["owner"] == sections.OWNER == "round18-heterodox7"
    assert res["prefix"] == sections.PREFIX == "R18HET7-"
    assert res["round"] == 18
    assert res["base_commit"] == sections.BASE_COMMIT == "ea9e198"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["summary"]["check_count"] == 14
    assert man["failed_checks"] == res["summary"]["failed_checks"] == []
    assert res["summary"]["all_checks_passed"] is True
    assert all(c["ok"] for c in res["checks"])
    assert man["all_checks_passed"] is True
    for rel, h in man["owned_source_sha256"].items():
        assert h == sha256_file(ROOT / rel), rel
    assert man["test_sha256"] == sha256_file(
        ROOT / "tests" / "test_round18_heterodox7.py")
    assert man["claim_count"] == 16


def test_claims_and_hygiene():
    rows = list(csv.DictReader(CLAIMS.open(encoding="utf-8"), delimiter="\t"))
    assert len(rows) == 16
    assert [r["id"] for r in rows] == ["R18HET7-%02d" % i for i in range(1, 17)]
    assert all(r["owner"] == "round18-heterodox7" for r in rows)
    assert all(r["round"] == "18" for r in rows)
    assert all(r["status"] in ("proved", "refuted", "conjectural",
                               "independently reproduced") for r in rows)
    prov = core.provenance_report()
    assert prov["no_floats_rng_clock_thirdparty_sibling_import"] is True
    assert prov["hygiene_issues"] == []
    # AST scan: no float literals, forbidden imports, sibling imports
    for f in ("core.py", "sections.py", "run_all.py", "__init__.py"):
        tree = ast.parse((LANE_DIR / f).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            assert not isinstance(node, ast.Constant) or \
                not isinstance(node.value, float)
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert not a.name.startswith("experiments.") or \
                        "round18_heterodox7" in a.name


def test_deterministic_rebuild_equals_committed(capsys):
    before = RESULTS.read_bytes()
    man_before = MANIFEST.read_bytes()
    code = run_all.main()
    capsys.readouterr()
    assert code == 0
    assert RESULTS.read_bytes() == before
    assert MANIFEST.read_bytes() == man_before
    assert "Fraction(" not in RESULTS.read_text(encoding="utf-8")


def test_oa3_recomputations():
    r = core.oa3_audit()
    dp = r["determinant_polynomials"]
    assert dp["T_C4_trivial"]["monomials"] == 10
    assert dp["T_C4_trivial"]["equals_minus_character_product_over_Qi"]
    assert dp["T_F2_2_trivial"]["monomials"] == 11
    assert dp["T_F2_2_trivial"]["equals_character_product"]
    assert dp["T_F2_2_pauli"]["monomials"] == 10
    assert dp["T_F2_2_pauli"]["equals_minus_q_squared"]
    assert r["gl_scaling_test"]["ok"]
    assert r["block_ledger_ok"]
    assert r["same_order_pairs"] == 13 and r["separated_all_n_pairs"] == 11
    assert r["d4_n2_multiset"] == {"1": 16, "2": 16, "4": 4}
    assert r["epsilon_values"]["OA_plus"] == "96"
    assert r["epsilon_values"]["OA_minus"] == "48"
    assert r["epsilon_values"]["<4>_4"] == "24"
    assert r["OA_plus_R"] == "1/84934656"
    assert r["OA_minus_R"] == "-1/5308416"
    assert r["unit_I_parenthetical"]["claim_parenthetical_correct"] is False
    d = r["dual_slice_data"]
    assert d["m0"]["03|12"]["witness_rank"] == 3
    assert d["m0"]["03|12"]["detpoly_identically_zero"] is True
    assert d["m0"]["03|12"]["common_kernel_dim"] == 1
    assert d["m1"]["03|12"]["witness_rank"] == 2
    assert d["m1"]["03|12"]["common_kernel_dim"] == 2


def test_crm_recomputations():
    r = core.crm_audit()
    assert r["targets_1_12"][:8] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert r["rmax_1_8"] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert r["target_minimality_ok"] and r["rmax_boundary_ok"]
    assert r["box_N4_ok"] and r["box_N16_ok"] and r["box_N16_count"] == 6
    mg = r["mixing_lemma_grid"]
    assert mg["invertible_matrices"] == 48 and mg["pairs"] == 2304
    assert mg["diag_condition_pairs"] == 32
    assert mg["matching_weighted_perm_equivalence"]
    assert r["min_obstruction_exceptions_n24"] == [12]
    assert r["CALG_multiset"]["size"] == 2079
    assert r["CALG_multiset"]["max_t_plus_u"] == 65
    assert r["CALG_multiset"]["sum_inv_t"] == "4223/66"


def test_mf4_recomputations():
    r = core.mf4_audit()
    assert r["basis_det"] == "-8" and r["basis_det_ok"]
    assert r["all_49_pair_laws_ok"]
    assert r["mean7"]["fails_multiplicativity"]
    assert r["geom7"]["fails_additivity_exact"]
    assert r["two_two_mean"]["fails_multiplicativity"]
    assert r["min7"]["fails_additivity"]
    assert r["prod22"]["fails_normalization"]
    w = r["slice_rank_witness"]
    assert w["dims"] == (4, 4, 4) and w["flattening_ranks"] == [2, 2, 4]
    assert w["sr_product"] == 2 and w["ok"]
    sr = r["slice_rank_rows"]
    assert sr["Y3"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True}
    assert sr["U3"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True}
    assert sr["M2"]["slice_rank_window"] == {"lower": 3, "upper": 4, "exact": False}
    assert r["koszul_3party"]["M2"] == [4, 16, 16, 4]
    assert r["koszul_3party"]["Delta4"] == [4, 12, 12, 4]
    kf = r["koszul_axiom_failures"]
    assert kf["normalization_fail"] and kf["additivity_fail"]
    assert kf["multiplicativity_fail"]
    assert kf["K1_W3_tensor_W3"] == 12 and kf["phi_K_W3xW3"] == "4"
    assert kf["phi_K_multiplicativity_not_refuted"]
    assert r["koszul_monotonicity_witness"]["K1_2_3"] == 2
    assert r["koszul_monotonicity_witness"]["K1_S_dims3"] == 4


def test_mmh_recomputations():
    r = core.mmh_audit()
    assert r["koszul_cap_closed_form_ok"]
    assert [x["exact"] for x in r["koszul_cap_square_rows"]] == [
        "6", "81/5", "30", "625/13", "70"]
    assert r["koszul_cap_catalogue"]["(3,4,4)"]["cap"] == "176/7"
    assert r["m2_projection_search"]["witness_rank_gf2"] == 12
    assert r["quadratic_asymptotic"]["identity_ok"]
    assert all(r["omega_brackets"].values())
    assert r["strassen_7_ok"] and r["strassen_49_M4_ok"]
    rect = {tuple(x["dims"]): x for x in r["rectangular_rows"]}
    assert rect[(2, 2, 5)]["exact"] and rect[(2, 3, 6)]["exact"]
    assert rect[(3, 3, 5)]["upper_floor"] == 7 and not rect[(3, 3, 5)]["exact"]
    assert r["rank_product_table"]["64"]["upper"] == 110592


def test_mmas2_order8_refutation_and_padding():
    r = core.mmas2_audit()
    assert r["kmz_formula"]["formats"] == 64
    assert r["kmz_formula"]["min1_count"] == 37 and r["kmz_formula"]["min1_ok"]
    assert r["strict_gap_ok"]
    cm = r["chain_matched"]
    assert cm["order16_all_three_matched"] is True
    assert cm["order8_all_three_matched"] is False
    assert cm["C4_plus_M2_flat"] is False
    assert cm["C4_plus_M2_singleton_spec"] == {"1/12": 4, "1/6": 4}
    assert r["padding"]["profile_ok"]
    assert all(v["equal"] for v in r["order16_gr_blindness"].values())


def test_cm3_eca_and_gc2_pt():
    c = core.cm3_audit()
    ec = c["eca_classification"]
    assert ec["q_min_distribution"] == {"1": 6, "2": 22, "3": 88, "4": 140}
    assert ec["nondecreasing_count"] == 256 and ec["strict_count"] == 254
    assert ec["left_permutive_full"] == [30, 45, 75, 105, 120, 135, 150, 180, 210, 225]
    assert ec["right_permutive_only_q3"] == [86, 89, 101, 106, 149, 154, 166, 169]
    assert ec["extreme_permutive_formula_all_rules_ok"]
    assert c["rule150_family"]["n_count"] == 38 and c["rule150_family"]["all_ok"]
    assert c["ring_wrap_witness"]["ok"] and c["layout_conflict_witness"]["ok"]
    assert c["nonlinear_pair"]["separation_10_vs_8_k2_3_4"]
    g = core.gc2_audit()
    assert g["pt_formula_ok"]
    assert g["direct_pt_ranks_small"] == {
        "C6_triv": 6, "S3_triv": 18, "Z2Z4_triv": 8, "Z2Z4_nontriv": 32,
        "D4_triv": 20, "D4_nontriv": 32, "Q8_triv": 20}
    assert g["pt_separated_pairs"] == 17
    assert g["rank_windows_separated_pairs"] == 15
    assert g["cohomology"]["Z4xZ4"]["dim_H2_F2"] == 3
    assert all(v["identity_ok"] for v in g["det_identity_checks"].values())


def test_residues_and_docs_findings():
    res = core.residues_audit()
    assert res["majorization"]["flat_is_majorization_minimum"]
    assert res["majorization"]["spectrum_majorizes_flat"]
    assert not res["majorization"]["flat_majorizes_spectrum"]
    assert res["ghz_balanced_rigidity"]["all_ok"]
    assert res["target13_46_scan"]["unqualified_target13_46_open_claim_rows"] == []
    sr = res["stale_residues"]
    assert sr["algebraic_asymptotic_results_flag_true"] is True
    assert sr["mm_decouple_notes_body_Alt3_open"] is True
    assert sr["spx2_notes_body_kron_stale"] is True
    assert sr["spx2_results_stale_text_6_not_4"] is True
    assert res["spx2_kron_fix"]["K1_W3_tensor_W3"] == 12
    man = core.manifest_root_report()
    assert man["lane_count_excluding_self"] == 59
    assert man["root_claim_total"] == 4830
    assert man["root_r18_claims"] == 820
    assert man["manifest_hash_mismatch"] == {
        "audited_target_sha256": 134, "cited_text_sha256": 1}
    assert len(man["live_self_hash_mismatch"]) == 1
    failed = {x["lane"] for x in man["audit_lanes_with_failed_checks"]}
    assert failed == {"round18_heterodox6", "round18_reconciliation_audit",
                      "round18_source_novelty2"}
    assert man["manuscript_stale_n16_open_phrase_present"] is True


def test_verdict_and_discrepancy_ledger():
    res = load_results()
    assert len(res["verdict_ledger"]) == 20
    assert len(res["discrepancy_register"]) == 14
    vc = {}
    for v in res["verdict_ledger"]:
        vc[v["status"]] = vc.get(v["status"], 0) + 1
    assert vc == {"confirmed": 12, "qualified": 3, "refuted": 4, "open": 1}
    dc = {}
    for d in res["discrepancy_register"]:
        dc[d["severity"]] = dc.get(d["severity"], 0) + 1
    assert dc == {"medium": 4, "low": 7, "informational": 3}
