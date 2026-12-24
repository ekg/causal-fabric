"""Lane-local tests for Round-18 lane ``round18_heterodox6``.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox6.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox6 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox6"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_heterodox6"
    assert res["owner"] == sections.OWNER == "round18-heterodox6"
    assert res["prefix"] == sections.PREFIX == "R18HET6-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "1c9c316"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["check_count"] == 14
    assert man["failed_checks"] == res["failed_checks"] == []
    assert res["all_checks_pass"] is True
    assert all(c["ok"] for c in res["checks"])
    assert len(res["checks"]) == 14
    assert not _has_float(res)
    assert "Fraction(" not in RESULTS.read_text(encoding="utf-8")


def test_manifest_owned_sources_and_targets():
    man = load_manifest()
    for rel in run_all.OWNED_SOURCES:
        p = ROOT / rel
        assert p.exists(), rel
        assert man["owned_source_sha256"][rel] == sha256_file(p), rel
    assert man["claim_count"] == 18
    assert man["audited_target_count"] == len(man["audited_target_sha256"])
    assert man["missing_targets"] == []
    for rel in (
        "ROUND18_BRIEF.md", "claims.tsv", "report_round18.md",
        "manuscript_round18.md", "GOAL_SPEC.md", "STATUS.md", "README.md",
        "ASSUMPTIONS.md", "COUNTEREXAMPLES.md", "REFINEMENT.md",
        "experiments/round18_algebraic_restriction/claims.tsv",
        "experiments/round18_algebraic_asymptotic/data/results.json",
        "experiments/round18_spectral_exotic2/core.py",
        "experiments/round18_spectral_exotic2/data/results.json",
        "experiments/round18_ca_analytic/claims.tsv",
        "experiments/round18_ca_general/claims.tsv",
        "experiments/round18_ca_process2/claims.tsv",
    ):
        assert rel in man["audited_target_sha256"], rel


def test_claims_schema_and_statuses():
    with CLAIMS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    data = rows[1:]
    assert len(data) == 18
    allowed = {"proved", "independently reproduced", "conjectural",
               "refuted", "open"}
    ids = []
    for row in data:
        assert len(row) == 9
        assert row[0].startswith("R18HET6-")
        ids.append(row[0])
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-heterodox6"
        assert row[8] == "18"
        assert all(cell.strip() for cell in row)
    assert ids == ["R18HET6-%02d" % i for i in range(1, 19)]


def test_static_hygiene_and_no_floats():
    r = core.check_hygiene()
    assert r["ok"], r["problems"]
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_heterodox6/__init__.py",
        "experiments/round18_heterodox6/core.py",
        "experiments/round18_heterodox6/sections.py",
        "experiments/round18_heterodox6/run_all.py",
        "tests/test_round18_heterodox6.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        imports = []
        full = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    full.append(alias.name)
                    imports.append(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    full.append(node.module)
                    imports.append(node.module.split(".")[0])
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), rel
        assert not (set(imports) & forbidden), rel
        assert not [m for m in full
                    if m.startswith("experiments.")
                    and not m.startswith("experiments.round18_heterodox6")], rel


def test_provenance_and_startup_sources():
    r = core.check_provenance_contract(sections)
    assert r["ok"], r["missing_files"]
    for key in ("web_search_response_ids", "fetch_content_response_ids", "queries"):
        assert sections.STARTUP[key]
    keys = {s["key"] for s in sections.SOURCES}
    assert {"WZ25", "VWXXZ24", "ADVWXXZ26", "CVZ17", "KMZ20", "CLVW20",
            "VBCLNWZ25", "VZ26", "HEXAGON", "HSMR2019"}.issubset(keys)
    res = load_results()
    assert res["startup"]["web_search_response_ids"] == ["my0ztw1rtejfkf"]
    assert "my0ztpzu6xnwns" in res["startup"]["fetch_content_response_ids"]


def test_manifest_root_integrity_structure():
    r = core.check_manifest_root_integrity()
    assert r["ok"], (r["manifest"]["results_hash_failures"],
                     r["missing_from_root"][:3])
    assert r["lane_count_excluding_self"] >= 48
    assert r["root_claim_total"] >= 4684
    assert r["root_round18_claims"] >= 674
    assert r["root_duplicate_ids"] == []
    assert r["missing_from_root_count"] == 0
    assert r["manifest"]["results_hash_failures"] == []
    assert r["manifest"]["claim_count_failures"] == []
    assert r["test_files_excluding_self"] >= 303
    assert r["round18_test_files_excluding_self"] >= 48
    assert isinstance(r["manifest"]["live_self_hash_mismatches"], list)
    assert isinstance(r["manifest"]["audited_target_drift_count"], int)


def test_balanced_rigidity_refutation_and_pt_witness():
    r = core.check_balanced_rigidity_refutation()
    assert r["ok"], r
    for key in ("GHZ_3", "GHZ_4"):
        g = r[key]
        assert g["balanced"] is True
        assert g["all_invertible"] is True
        assert g["party0_nonunitary"] is True
        assert g["transformed_equals_original"] is True
        assert g["local_determinants"][0] == "2"
        assert g["local_determinants"][1] == "1/2"
    pt = r["pt_ranks"]
    assert pt["T_F2_2_trivial_PT_rank"] == 4
    assert pt["T_F2_2_pauli_PT_rank"] == 16
    assert pt["T_C4_trivial_PT_rank"] == 4
    assert pt["T_F2_2_trivial_filter_party2_diag_1_2_1_1_PT_rank"] == 16


def test_determinant_replacement_exact():
    r = core.check_determinant_replacement()
    assert r["ok"], r
    assert r["slice_full_rank_counts"] == {
        "C4_trivial": 4, "F2_2_trivial": 4, "F2_2_pauli": 4,
    }
    det = r["det_symbolic"]
    assert det["C4_trivial_monomials"] == 10
    assert det["C4_trivial_ratio_to_character_product"] == "-1"
    assert det["F2_2_trivial_monomials"] == 11
    assert det["F2_2_trivial_ratio_to_character_product"] == "1"
    assert det["F2_2_pauli_monomials"] == 10
    assert det["F2_2_pauli_ratio_to_q_squared"] == "-1"
    assert det["F2_2_pauli_q_symmetric_rank"] == 4
    assert det["F2_2_pauli_q_irreducible_over_C"] is True
    assert r["gl_scaling_test"]["transformed_equals_scaled_det"] is True
    ledger = r["matched_pair_pattern_ledger"]
    assert ledger["pairs_total"] == 13
    assert ledger["patterns_differ_count"] == 11
    assert ledger["patterns_equal_count"] == 2
    assert r["root_R18AR_statuses"] == {
        "R18AR-04": "refuted", "R18AR-05": "proved",
        "R18AR-06": "proved", "R18AR-07": "proved", "R18AR-08": "proved",
    }


def test_target13_46_supersession_exact():
    r = core.check_target13_46_supersession()
    assert r["ok"], r
    assert [x["target"] for x in r["table"]] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert [x["r_max"] for x in r["table"]] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert all(x["r_boundary_ok"] and x["target_minimality_ok"] for x in r["table"])
    assert [x["trivial_obstructed"] for x in r["table"]] == [True] * 3 + [False] * 5
    assert [x["pauli_obstructed"] for x in r["table"]] == [True] * 5 + [False] * 3
    assert r["obstruction_inequalities"]["n2_left"] == 231
    assert r["obstruction_inequalities"]["n3_left"] == 4005
    assert r["superseded_claim_updates"]["R18CN2E-08"] is True
    assert r["superseded_claim_updates"]["R18CTN2-07"] is True
    assert r["manuscript_updated"] is True
    assert r["report_updated"] is True
    assert isinstance(r["stale_scan"]["unqualified"], list)
    assert isinstance(r["known_residual_stale_rows"], list)


def test_spectral_exotic2_kron_fix():
    r = core.check_spectral_exotic2_kron_fix()
    assert r["ok"], r
    k = r["three_party_K_ranks"]
    assert k["M2"] == [4, 16, 16, 4]
    assert k["Delta_4"] == [4, 12, 12, 4]
    assert k["T_sk"] == [3, 9, 3, 0]
    assert k["S_prime"] == [3, 8, 3, 0]
    assert k["<4>_3"] == [4, 12, 12, 4]
    ks = r["kron_and_sum"]
    assert ks["K1_W3"] == 2
    assert ks["K1_Tx"] == 2
    assert ks["K1_W3_tensor_W3"] == 12
    assert ks["K1_W3_oplus_Tx"] == 12
    assert ks["W3_profile"] == [2, 2, 2]
    assert ks["Tx_profile"] == [1, 2, 2]
    assert ks["W3_tensor_Tx_profile"] == [2, 4, 4]
    assert ks["raw_K1_multiplicativity_fails"] is True
    assert ks["phi_K_units"] == {
        "r=2": {"K1": 2, "phi_K": 2},
        "r=3": {"K1": 6, "phi_K": 3},
        "r=4": {"K1": 12, "phi_K": 4},
    }
    assert ks["phi_K_W3_tensor_W3"] == 4
    assert ks["phi_K_multiplicativity_witness_invalid"] is True
    assert r["sibling_results_values"]["K1_W3xW3"] == 12
    assert "not refuted" in r["sibling_results_values"]["phi_multiplicativity_text"]
    assert r["claims_updated"] is True
    assert r["manifest_consistent"] is True
    assert r["tests_reflect_fixed_values"] is True


def test_ca_analytic_non_subadditivity_and_status():
    r = core.check_ca_analytic_non_subadditivity_status()
    assert r["ok"], r
    got = [(w["n"], w["R_star_p"], w["R_star_q"], w["R_star_pq"])
           for w in r["witnesses"]]
    assert got == [(8, 1, 1, 3), (10, 1, 1, 4), (11, 1, 1, 3), (12, 2, 2, 5)]
    assert all(w["units"] and w["violates_subadditivity"] for w in r["witnesses"])
    assert r["layoutwise_subadditivity"]["failures"] == 0
    assert r["layoutwise_subadditivity"]["checks"] > 1000
    st = r["status_inversion"]
    assert st["R18CAA-10_lane_raw"] == "proved (refuted subadditivity)"
    assert st["R18CAA-10_root"] == "refuted"
    assert st["R18CAA-14_lane_raw"] == "proved (register) / open (O6)"
    assert st["R18CAA-14_root"] == "proved"
    assert isinstance(r["canonical_status_flattening"]["count"], int)


def test_ca_intrinsic_cost_scope():
    r = core.check_ca_intrinsic_cost_scope()
    assert r["ok"], r
    assert r["rule150_rows_checked"] == 38
    assert r["rule150_failures"] == 0
    assert r["bh_family_rows"] == 60
    assert r["bh_family_failures"] == 0
    head = r["rule150_rows_head"]
    row4 = next(x for x in head if x["n"] == 4)
    row5 = next(x for x in head if x["n"] == 5)
    row7 = next(x for x in head if x["n"] == 7)
    assert row4["P_equals_Q"] is True
    assert row5["same_affine_orbit"] is True
    assert row5["R_star_P"] == 1 and row5["R_star_Q"] == 1
    assert row7["R_star_P"] == 1 and row7["R_star_Q"] == 2
    assert row7["shared_layout_min_gap"] == 0
    states = {x["n"]: (x["states_P"], x["states_Q"]) for x in r["sigma_star_states"]}
    assert states == {5: (4, 4), 7: (4, 16), 8: (4, 16),
                      10: (4, 64), 11: (4, 64), 13: (4, 256)}
    assert all(r["scope_checks"].values())


def test_group_algebra_asymptotic_conditions():
    r = core.check_group_algebra_asymptotic_conditions()
    assert r["ok"], r
    for name in ("F2_2_trivial", "F2_2_pauli"):
        prof = r["A_profiles"][name]
        assert prof["ranks"] == [4, 4, 4]
        assert prof["all_flat_rank_d"] is True
    assert len(r["wedderburn_ledger"]) == 11
    for row in r["wedderburn_ledger"]:
        assert row["dim_ok"] is True
        assert row["sum_blocks_squared"] == row["d"]
        assert row["R_at_omega_2"] == row["d"]
    assert r["omega_checks"]["omega_upper_lt_3"] is True
    assert r["omega_checks"]["omega_ge_2"] is True
    assert all(r["status_conditions"].values())
    assert "present" in r["manuscript_parenthetical"]


def test_manuscript_proofs_and_references():
    r = core.check_manuscript_proofs_references()
    assert r["ok"], r
    assert r["statement_count"] == 18
    assert r["statement_count_all_markers"] == 20
    assert r["reference_count"] >= 28
    assert r["doi_mentions"] >= 21
    assert r["unique_doi_count"] >= 21
    kc = r["key_checks"]
    assert kc["ref25_has_christandl"] is True
    assert kc["ref12_has_2_371552"] is True
    assert kc["ref12_doi_soda"] is True
    assert kc["ref27_hexagon_ai_caveat"] is True
    assert kc["ref28_wz25_bull_doi"] is True
    assert kc["theorem_5_2_has_proof"] is True
    assert kc["theorem_5_3_has_proof"] is True
    assert kc["section4_3_targets_obstructed"] is True
    assert kc["source_novelty2_broken_ref"] is True
    assert isinstance(r["statements_missing_explicit_proof_qed"], list)
    assert r["appendix_A_lane_coverage"]["covered"] >= 20
    assert isinstance(r["broken_lane_references"], list)


def test_docs_counts_and_claim_manifest_consistency():
    docs = core.check_docs_counts_stale()
    assert docs["ok"], docs
    ac = docs["actual_counts"]
    assert ac["round18_lanes_excluding_self"] >= 48
    assert ac["root_claims_total"] >= 4684
    assert ac["root_round18_claims"] >= 674
    assert ac["test_files_excluding_self"] >= 303
    assert ac["round18_test_files_excluding_self"] >= 48
    assert ac["manifest_results_hashes"] >= 48
    assert ac["manifest_verify_style_hashes"] >= 300
    assert set(docs["stale_pattern_flags"].keys()) == {
        "27_lanes", "4397_claims", "387_round18", "3491_tests",
        "282_files", "174_hashes",
    }
    assert docs["other_doc_flags"]["goal_spec_G18_present"] is True
    assert docs["other_doc_flags"]["refinement_R41_present"] is True
    con = core.check_claim_manifest_doc_consistency()
    assert con["ok"], con
    assert con["manifest_claim_counts_ok"] == con["lanes"]
    assert con["unregistered_in_tools"] == []
    assert isinstance(con["failing_audit_lane_results"], list)
    assert isinstance(con["manifest_live_self_hash_mismatches"], list)


def test_verdict_and_discrepancy_ledger():
    r = core.check_verdict_and_discrepancy_ledger()
    assert r["ok"], r
    assert len(r["verdicts"]) == 24
    assert r["verdict_counts"] == {
        "confirmed": 13, "qualified": 5, "refuted": 5, "open": 1,
    }
    ids = sorted(d["id"] for d in r["discrepancy_register"])
    assert ids == ["D%02d" % i for i in range(1, 19)]
    assert r["discrepancy_counts"] == {
        "high": 1, "informational": 3, "low": 10, "medium": 4,
    }
    assert r["discrepancy_total"] == 18
    assert len(r["open_ledger"]) >= 5
    assert len(r["residual_risks"]) >= 4


def test_deterministic_rebuild_same_process():
    a = run_all.canonical_json(run_all.build_results())
    b = run_all.canonical_json(run_all.build_results())
    assert a == b
    assert "Fraction(" not in a
