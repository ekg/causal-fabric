"""Tests for Round-17 fresh adversarial audit lane `round17_audit2`."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
from pathlib import Path

from experiments.round17_audit2 import audit_extra, core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_audit2"
RESULTS = json.loads((LANE / "data" / "results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _claims():
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _lines(rel):
    p = ROOT / rel
    if not p.exists():
        return []
    return p.read_text(encoding="utf-8").splitlines()


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_audit2"
    assert RESULTS["owner"] == "round17-audit2"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17AUDIT2-"
    assert RESULTS["command"] == "python3 -m experiments.round17_audit2.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_audit2.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    assert MANIFEST["results_file"] == "data/results.json"
    assert MANIFEST["lane"] == "round17_audit2"
    assert MANIFEST["command"] == "python3 -m experiments.round17_audit2.run_all"
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_audit2.py"
    assert len(MANIFEST["source_sha256"]) == 7
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    for required in [
        "experiments/round17_audit2/core.py",
        "experiments/round17_audit2/audit_extra.py",
        "experiments/round17_audit2/run_all.py",
        "experiments/round17_audit2/notes.md",
        "experiments/round17_audit2/claims.tsv",
        "tests/test_round17_audit2.py",
    ]:
        assert required in MANIFEST["source_sha256"]
    # deterministic rebuild reproduces the committed canonical JSON bytes
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode("utf-8")
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_count():
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    assert 20 <= len(rows) - 1 <= 32
    ids = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in ids
        ids.add(r[0])
        assert r[7] == "round17-audit2"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    build_claims = (ROOT / "tools" / "build_claims.py").read_text(encoding="utf-8")
    assert '"experiments/round17_audit2/claims.tsv": "R17AUDIT2-"' in build_claims
    assert MANIFEST["claim_count"] == len(rows) - 1


def test_exact_checks_zero_failures():
    assert RESULTS["check_summary"]["check_failures"] == 0
    checks = RESULTS["exact_checks"]
    assert len(checks) == RESULTS["check_summary"]["check_count"] == 97
    assert all(c["ok"] is True for c in checks)
    names = {c["name"] for c in checks}
    for required in [
        "pair_one_body_grams_identical_diag12",
        "pair_normalized_charpoly_x2_minus_x_plus_2over9",
        "hyperdet_values_T_2_S_0",
        "entropy_identity_1_minus_h13_equals_third_log_32_27",
        "price_gap_equals_half_log_32_27",
        "wrong_equality_5_3_minus_log2_3_equals_half_log_is_false",
        "unit_triangle_P_D2_3over2_P_U2_3over2_log2_3_minus_1",
        "four_point_star_triangle_ineq_and_cayley_menger_minus32",
        "gegenbauer_36_rows_closed_form_nonzero_denominator_positive",
        "odd_measure_barycentre_0_segment_0_triangle_integral_3",
        "D4_Q8_all_14_cuts_isospectral_crossing_rank20",
        "OA_phase_pair_Tplus_Tminus_equal_all_14_cuts_flat",
    ]:
        assert required in names, required


def test_independent_central_pair_recomputation():
    pair, checks = core.recompute_pair_core()
    assert all(ok for _, ok, _ in checks)
    assert pair["grams_identical"] is True
    assert pair["charpoly_normalized"] == ["1", "-1", "2/9"]
    assert pair["tensor_ranks"]["T"] == 2 and pair["tensor_ranks"]["S"] == 3
    assert pair["hyperdet"]["Det_T"] == "2" and pair["hyperdet"]["Det_S"] == "0"
    assert pair["hyperdet"]["scaling_law_all_hold"] is True
    assert len(pair["hyperdet"]["scaling_checks"]) == 12
    assert pair["gl_equivalence_to_diag2"]["output_exponents"] == ["1/2", "1/2"]
    assert pair["gl_equivalence_to_diag2"]["det_nonzero"] is True
    assert pair["restriction_incomparable"] is True
    assert pair["det_normalized_GHZ"] == "1/4"
    assert pair["det_unnormalized_diag2"] == "1"
    # stored results agree
    stored = RESULTS["independent_recomputations"]["pair_core"]
    assert stored["hyperdet"]["Det_T"] == "2"
    assert stored["tensor_ranks"]["S"] == 3


def test_exact_log_identities_and_honest_arithmetic():
    cvz, checks = core.recompute_cvz_and_entropy()
    assert all(ok for _, ok, _ in checks)
    assert cvz["one_minus_h13_equals_third_log2_32_27"] is True
    assert cvz["price_gap_equals_half_log2_32_27"] is True
    assert cvz["price_gap_equals_three_halves_one_minus_h13"] is True
    assert cvz["wrong_doc_equality_holds"] is False
    assert cvz["comparison"]["separates"] is True
    assert cvz["comparison"]["integer_witness"] == "32 > 27"
    assert cvz["psi_XW_grid_mismatches"] == 0
    assert cvz["psi_XW_grid_points_checked"] == 343
    assert cvz["boundary_sample"]["positive"] is True
    assert "19683" in cvz["boundary_sample"]["integer_witness"]
    # direct LF check: 5/3 - log2 3 != (1/2) log2(32/27)
    one_minus = core.LF(core.Fr(5, 3), core.Fr(-1))
    half = core.LF(core.Fr(5, 2), core.Fr(-3, 2))
    third = core.LF(core.Fr(5, 3), core.Fr(-1))
    assert one_minus == third and one_minus != half
    # correct price gap matches 3/2 of one_minus
    assert half == one_minus.scale(core.Fr(3, 2))


def test_spectral_space_price_and_axioms():
    sspace, checks = core.recompute_spectral_space()
    assert all(ok for _, ok, _ in checks)
    gp = sspace["GP_axiom_checks"]
    assert all(gp[k] is True for k in gp)
    assert sspace["unit_equilateral"]["P_D2"] == "3/2"
    assert sspace["unit_equilateral"]["P_U2"] == "-1+3/2*log2(3)"
    assert sspace["unit_equilateral"]["gap"] == "5/2-3/2*log2(3)"
    assert sspace["unit_equilateral"]["gap_equals_half_log2_32_27"] is True
    assert sspace["four_point_star"]["cayley_menger_det"] == "-32"
    assert sspace["four_point_star"]["triangle_inequalities_hold"] is True
    assert "D_2=(diag(1,sqrt2) tensor I tensor I)GHZ_3" in sspace["unit_equilateral"]["local_filtering_caveat"]
    assert sspace["side_2over3_prices"]["H_D2"] == "1"
    assert sspace["side_2over3_prices"]["H_U2"] == "-2/3+log2(3)"


def test_normalization_free_models_and_families():
    norm, checks = core.recompute_normalization()
    assert all(ok for _, ok, _ in checks)
    assert norm["free_normalization_model"]["derived_checks"] == 40
    assert norm["free_normalization_model"]["derived_failures"] == 0
    assert norm["free_normalization_model"]["violates_power_identity"] is True
    assert norm["free_perimeter_model"]["derived_checks"] == 55
    assert norm["free_perimeter_model"]["derived_failures"] == 0
    assert norm["free_perimeter_model"]["sum_delta_pairs"] == "3"
    assert norm["free_lower_endpoint_model"]["derived_checks"] == 50
    assert norm["pair_delta_polytope"]["vertex_count"] == 5
    assert norm["three_point_star_scan"]["ordered_valid_triples_1_to_6"] == 156
    fam, fchecks = core.recompute_determination_and_families()
    assert all(ok for _, ok, _ in fchecks)
    assert fam["three_qutrit_balanced_family"]["prose_claim_all_Grams_2I3_is_false_for_Delta3"] is True
    assert fam["three_qutrit_balanced_family"]["entries"]["Delta_3"]["gram_scalar"] == "1"
    assert fam["three_qutrit_balanced_family"]["entries"]["U_3"]["gram_scalar"] == "2"
    assert fam["all_d_Dd_Ud"]["coefficients_equal"] is True
    assert all(row["separates"] for row in fam["all_d_Dd_Ud"]["table_d_2_to_12"] if row["d"] != 3)
    assert [row for row in fam["all_d_Dd_Ud"]["table_d_2_to_12"] if row["d"] == 3][0]["sign"] == 0
    assert fam["four_party_D4_Q8"]["Q8_same_all_14"] is True
    assert fam["four_party_D4_Q8"]["crossing_rank"] == 20
    assert fam["four_party_D4_Q8"]["Z8_crossing_rank"] == 8
    assert fam["four_party_OA_AME44"]["all_14_cuts_flat"] is True
    assert fam["four_party_OA_AME44"]["all_six_column_pairs_bijective"] is True


def test_higherdim_proof_audit_and_finite_certificates():
    hd, checks = audit_extra.recompute_higherdim()
    assert all(ok for _, ok, _ in checks)
    fc = hd["finite_checks"]
    assert fc["gegenbauer_row_count"] == 36
    assert all(r["ok"] for r in fc["gegenbauer_rows"])
    assert all(r["ode_residual_zero"] for r in fc["ode_rows"])
    assert all(r["ok"] for r in fc["n3_direct_rows"])
    assert [r["direct"] for r in fc["n3_direct_rows"][:3]] == ["1", "1/4", "-1/24"]
    assert len(fc["n2_fourier_rows"]) == 20 and all(r["ok"] for r in fc["n2_fourier_rows"])
    assert len(fc["odd_harmonic_rows"]) == 20 and all(r["ok"] for r in fc["odd_harmonic_rows"])
    assert fc["odd_measure"]["barycentre"] == ["0", "0", "0"]
    assert fc["odd_measure"]["triangle_support_nu"] == "3"
    ps = hd["proof_step_audit"]
    assert ps["H1_signed_support_representation"]["A6_implies_HL"] is True
    assert ps["H2_cosine_injectivity"]["verdict"] == "sound"
    assert "f(w)+f(-w)" in ps["H5_Funk_injectivity_kills_nu"]["n2_formula_note"]
    assert ps["conclusion_all_dimensional_theorem"]["abstract_geometric_price_characterization"] is True
    assert ps["conclusion_all_dimensional_theorem"]["is_tensor_spectral_point_existence"] is False
    assert RESULTS["higherdim_proof_audit"] == hd["proof_step_audit"]


def test_verdict_ledger_and_verdicts():
    led = RESULTS["verdict_ledger"]
    entries = led["entries"]
    assert led["summary"]["total"] == len(entries) == 66
    counts = led["summary"]["counts"]
    assert counts == {"replicated": 39, "replicated_with_qualification": 16, "refuted": 7, "underdetermined": 4}
    assert sum(counts.values()) == len(entries)
    by_id = {e["global_id"]: e for e in entries}
    assert by_id["R17UNCOND-12"]["verdict"] == "replicated"
    assert by_id["R17GEO-15"]["verdict"] == "replicated"
    assert by_id["R17HDIM-03"]["verdict"] == "replicated_with_qualification"
    assert by_id["R17UNCOND-06"]["verdict"] == "replicated_with_qualification"
    target_entries = [e for e in entries if e["lane"] in ("round17_uncond", "round17_geoexist", "round17_higherdim")]
    assert len(target_entries) == 54
    assert not any(e["verdict"] == "refuted" for e in target_entries)
    assert any(e["lane"] == "external" and e["verdict"] == "underdetermined" for e in entries)
    assert any(e["lane"] == "coordinator_docs" and e["verdict"] == "refuted" for e in entries)
    v = RESULTS["verdicts"]
    assert v["central_post_remediation_D2U2"]["verdict"] == "replicated"
    assert "does NOT eliminate the local-filtering loophole" in v["central_post_remediation_D2U2"]["summary"]
    assert v["higherdim_all_dimensional_Conjecture_F"]["verdict"] == "replicated_with_qualification"
    assert "not a tensor spectral-point existence" in v["higherdim_all_dimensional_Conjecture_F"]["summary"]
    assert v["coordinator_repairs"]["verdict"] == "partially_repaired_with_remaining_contradictions"


def test_coordinator_repairs_grounded_and_short_list():
    coord = RESULTS["coordinator_repairs_audit"]
    grouped = {g["id"]: g for g in coord["grouped_findings"]}
    # core contradictions must be present in this snapshot; if docs are later
    # repaired they may disappear, so only ground findings that are present.
    if "ARITH-LOG-GAP" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["ARITH-LOG-GAP"]["locations"]}
        assert ("report_round17.md", 38) in locs
        assert ("GOAL_SPEC.md", 215) in locs
        assert ("manuscript_round17.md", 180) in locs
        rx = re.compile(r"5/3\s*[-\u2212]\s*log_?2\s*3\s*=\s*\(?1/2\)?\s*log_?2\s*\(32/27\)")
        for rel, ln in [("report_round17.md", 38), ("GOAL_SPEC.md", 215), ("manuscript_round17.md", 180)]:
            assert rx.search(_lines(rel)[ln - 1])
    if "LOCAL-FILTERING-OVERCLAIM" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["LOCAL-FILTERING-OVERCLAIM"]["locations"]}
        assert ("report_round17.md", 305) in locs
        assert "no local-filtering loophole" in _lines("report_round17.md")[304]
    if "D6-STALE-REPORT" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["D6-STALE-REPORT"]["locations"]}
        assert ("report_round17.md", 408) in locs
        assert "D6 honest negative preserved" in _lines("report_round17.md")[407]
    if "CENTRAL-OPEN-STALE" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["CENTRAL-OPEN-STALE"]["locations"]}
        assert ("manuscript_round17.md", 327) in locs
        assert ("report_round17.md", 450) in locs
        assert "unconditional" in _lines("manuscript_round17.md")[326]
    if "HIGHERDIM-OPEN-STALE" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["HIGHERDIM-OPEN-STALE"]["locations"]}
        assert ("report_round17.md", 239) in locs
        assert ("report_round17.md", 281) in locs
        assert ("report_round17.md", 480) in locs
    if "UNCOND-GRAM-SUMMARY" in grouped:
        locs = {(x["file"], x["line"]) for x in grouped["UNCOND-GRAM-SUMMARY"]["locations"]}
        assert ("experiments/round17_uncond/notes.md", 493) in locs
        assert ("experiments/round17_uncond/claims.tsv", 20) in locs
    assert coord["foundations_supersession_ok"] is True
    assert coord["unscoped_d2_open_count"] == 0
    measured = coord["measured_counts"]
    assert measured["round17_manifest_hashes_excl_audit2"] == 106
    assert measured["round17_manifests_excl_audit2"] == 14
    assert measured["round17_claim_files_excl_audit2"] == 16
    assert measured["root_claims_total"] == 3572
    assert measured["root_claims_r17"] == 297
    assert RESULTS["acceptance_evidence"]["exact_checks_zero_failures"] is True


def test_target_data_crosscheck():
    cross = RESULTS["target_data_crosscheck"]
    assert cross["uncond"]["check_count"] == 41 and cross["uncond"]["check_failures"] == 0
    assert cross["uncond"]["claim_status_counts"]
    assert cross["geoexist"]["B_equal_D2_U2"] is True
    assert cross["geoexist"]["B_equal_D2_GHZ"] is False
    assert cross["geoexist"]["local_GL_equiv_D2_GHZ"] is True
    assert cross["geoexist"]["all_transport_ok"] is True
    assert cross["higherdim"]["summary"]["all_ok"] is True
    assert cross["adv"]["total_checks"] == 94 and cross["adv"]["failures"] == 0
    assert cross["adv"]["verdict_counts"] == {"refuted": 0, "replicated": 100, "replicated_with_qualification": 75, "underdetermined": 41}
    assert cross["adv_D6_consistency"] is True
    assert cross["uncond_claim19_gram_discrepancy"] is True
    assert cross["uncond"]["three_qutrit_gram_scalars"] == {"Delta_3": "1", "U_3": "2", "A_3": "2"}
    assert cross["independent_matches_target"] is True


def test_no_floats_and_no_sibling_imports():
    def walk(x):
        if isinstance(x, float):
            raise AssertionError("float found in results.json")
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(RESULTS)
    # AST import audit of own modules: stdlib or own relative imports only
    stdlib_ok = {
        "__future__", "annotations", "dataclasses", "fractions", "hashlib", "itertools",
        "json", "math", "pathlib", "re", "csv", "typing",
    }
    for rel in ["experiments/round17_audit2/core.py", "experiments/round17_audit2/audit_extra.py", "experiments/round17_audit2/run_all.py"]:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root in stdlib_ok, (rel, alias.name)
                    assert "round17" not in alias.name, (rel, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0:
                    mod = (node.module or "").split(".")[0]
                    assert mod in stdlib_ok, (rel, node.module)
                    assert "round17" not in (node.module or ""), (rel, node.module)
                else:
                    # own package relative import only
                    assert node.module in (None, "core"), (rel, node.module)
    # no dynamic import/eval/exec calls (AST call audit; avoid matching names like poly_eval)
    for rel in ["experiments/round17_audit2/core.py", "experiments/round17_audit2/audit_extra.py", "experiments/round17_audit2/run_all.py"]:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    assert node.func.id not in {"eval", "exec", "__import__"}, (rel, node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    assert node.func.attr not in {"import_module", "system", "popen"}, (rel, node.func.attr)
    src_all = "\n".join((ROOT / rel).read_text(encoding="utf-8") for rel in [
        "experiments/round17_audit2/core.py",
        "experiments/round17_audit2/audit_extra.py",
        "experiments/round17_audit2/run_all.py",
    ])
    for bad in ("__import__(", "import importlib", "exec("):
        assert bad not in src_all, bad
