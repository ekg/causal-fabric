"""Lane-local tests for Round-18 lane ``round18_heterodox4``.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox4.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox4 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox4"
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
    assert res["lane"] == sections.LANE == "round18_heterodox4"
    assert res["owner"] == sections.OWNER == "round18-heterodox4"
    assert res["prefix"] == sections.PREFIX == "R18HET4-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "d34c40d"
    assert res["audited_head"] == sections.AUDITED_HEAD == "d34c40d"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["check_count"] == 12
    assert man["failed_checks"] == res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len(res["checks"]) == 12
    assert not _has_float(res)
    assert "Fraction(" not in RESULTS.read_text(encoding="utf-8")


def test_manifest_owned_sources_and_target_hashes():
    man = load_manifest()
    for rel in run_all.OWNED_SOURCES:
        p = ROOT / rel
        assert p.exists(), rel
        assert man["owned_source_sha256"][rel] == sha256_file(p), rel
    assert man["claim_count"] == 17
    assert man["audited_target_sha256"], "audited targets present"
    for rel in (
        "ROUND18_BRIEF.md",
        "claims.tsv",
        "report_round18.md",
        "manuscript_round18.md",
        "experiments/round18_coherent_construction/data/results.json",
        "experiments/round18_geometry_monotones/notes.md",
        "experiments/round18_geometry_monotones/claims.tsv",
        "experiments/round18_geometry_monotones/data/results.json",
        "experiments/round18_ca_bridge/data/results.json",
        "experiments/round18_ca_bridge/notes.md",
        "experiments/round18_ca_spacetime/notes.md",
        "experiments/round18_operator_matroids/core.py",
        "experiments/round18_moment_spectral/claims.tsv",
        "experiments/round18_mm_audit/notes.md",
    ):
        assert rel in man["audited_target_sha256"], rel


def test_claims_schema_and_statuses():
    with CLAIMS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0]
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    data = rows[1:]
    assert len(data) == 17
    allowed = {"proved", "independently reproduced", "conjectural",
               "refuted", "open"}
    ids = []
    for row in data:
        assert len(row) == 9
        assert row[0].startswith("R18HET4-")
        ids.append(row[0])
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-heterodox4"
        assert row[8] == "18"
        assert all(cell.strip() for cell in row)
    assert ids == ["R18HET4-%02d" % i for i in range(1, 18)]


def test_static_hygiene_of_lane_modules():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_heterodox4/__init__.py",
        "experiments/round18_heterodox4/core.py",
        "experiments/round18_heterodox4/sections.py",
        "experiments/round18_heterodox4/run_all.py",
        "tests/test_round18_heterodox4.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module.split(".")[0])
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), rel
        assert not (set(imports) & forbidden), rel
        for name in imports:
            if name == "experiments":
                continue
            assert name != "experiments.round18_geometry_monotones", rel
            assert name != "experiments.round18_coherent_construction", rel


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.jsonable(run_all.build_results())
    text = run_all.canonical_json(rebuilt)
    assert text == RESULTS.read_text(encoding="utf-8")


def test_remediation_and_stale_findings():
    rem = core.remediation_consistency_report()
    man = core.manifest_integrity_report()
    assert man["all_ok"] and man["lane_count"] >= 27
    ccoh = rem["coherent_construction"]
    assert ccoh["results_statement_open"]
    assert ccoh["reduction_statement_forward_open"]
    assert ccoh["manifest_notes_open"]
    assert ccoh["claims_theorem2_open"]
    assert ccoh["results_n2_brackets"] == {"T_pauli": [6, 12],
                                           "T_trivial": [6, 16]}
    assert not ccoh["residual_check_name_old"]
    assert not ccoh["residual_check_detail_says_conditional"]
    geo = rem["geometry_monotones"]
    assert geo["notes_stale_count"] == 0  # post-audit coordinator remediation
    assert not geo["claim06_stale_mstar3"]
    assert geo["results_OA_values_corrected"]
    assert geo["claims02_mstar_corrected"]
    cab = rem["ca_bridge"]
    assert cab["results_R18CAB_04_statement_has_full_window_caveat"]
    assert cab["results_R18CAB_04_mentions_VXA_bound"]
    assert cab["claims_R18CAB_04_has_full_window_caveat"]
    assert cab["results_R18CAB_08_status"] == "refuted"
    assert not cab["notes_stale_reversible_heading"]
    assert not cab["notes_stale_reversible_paragraph"]
    assert not cab["notes_stale_zero_gap_item"]
    assert not cab["notes_stale_VXA_bound"]
    cas = rem["ca_spacetime_notes"]
    assert not cas["notes_identity_slip_present"]
    assert cas["notes_identity_both_sides_zero_line"] is None
    assert cas["results_R18CA_04_has_identity_caveat"]
    assert cas["results_R18CA_05_has_identity_caveat"]
    assert all(rem["ca_nonlinear"].values())
    assert all(rem["operator_matroids"].values())
    assert all(rem["geometry_compression"].values())
    mom = rem["moment_spectral"]
    assert not mom["claims_R18MOM_02_stale_notation"]
    assert mom["notes_stale_notation_line"] is None
    assert mom["results_has_correct_label"]
    root = rem["root_claims"]
    assert not root["R18GEOM_06_stale_mstar3"]
    assert not root["R18MOM_02_stale_D2"]
    assert root["R18CAB_04_corrected_caveat"]
    assert root["R18CAB_08_refuted_status"]
    assert root["R18CA_04_identity_caveat"]
    assert root["R18CA_05_n_ge_5"]
    assert root["R18CAN_02_nonidentity"]
    assert root["R18CAN_07_tau_caveat"]
    assert rem["root_vs_lane_status_diffs"]["root_missing"] == 0
    assert rem["root_vs_lane_status_diffs"]["status_mismatch_count"] == 10


def test_oa_gf4_certificates():
    oa = core.oa_gf4_report()
    assert oa["buggy_table_is_gf4_field"] is False
    assert oa["buggy_identities"] == {"1*1": 3, "2*2": 2, "2*3": 3}
    assert oa["true_OA_profile_is_4_16_16_4_16_4_4"]
    assert oa["alternative_OA_convention_matches"]
    assert oa["T_trivial_profile_is_4_4_16_4_16_4_4"]
    assert oa["buggy_OA_plus_equals_T_trivial"]
    assert oa["buggy_OA_plus_profile_is_4_4_16_4_16_4_4"]
    assert oa["true_OA_pt_rank_16_both"]
    assert oa["buggy_OA_pt_rank_pair"] == [4, 10]
    assert oa["true_OA_slice_Mat4_both"]
    assert oa["T_trivial_slice_C4"]
    assert oa["T_pauli_slice_Mat4"]
    assert oa["slice_algebra"]["OA_plus"]["word_spans"] == [16, 16, 16]
    assert oa["slice_algebra"]["OA_minus"]["generation_degree"] == 1


def test_coherent_theorem_certificates():
    coh = core.coherent_theorem_report()
    assert coh["theorem1_lemma_counterexample"]["refutes_span_equals_D_r"]
    assert coh["theorem1_lemma_counterexample"]["span_u_dim"] == 3
    assert coh["target_1_to_8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert coh["target_minimality_exact"]
    assert coh["pauli_quadratic_upper_1_to_8"] == [
        2, 9, 35, 135, 527, 2079, 8255, 32895]
    assert coh["pauli_obstructed_n1_to_5"]
    assert coh["pauli_n6_margin"] == -3
    for k in ("T_trivial", "T_pauli"):
        assert coh["box_n1"][k]["bijective_matching"]
        assert coh["box_n2"][k]["bijective_matching"]
        assert coh["box_n2"][k]["matched_count"] == 6
    assert coh["box_n2"]["T_pauli"]["coeffs"] == [1, 1, -1, 1, -1, -1]
    tension = coh["theorem2_tension_with_quadratic_bound"]
    assert tension[1]["N"] == 16 and tension[1]["N_over_2"] == 8
    assert tension[1]["quadratic_upper_M_4"] == 9
    assert tension[1]["upper_exceeds_N_over_2"]
    assert tension[1]["lower_proved"] == 6 and tension[1]["straddles_N_over_2"]
    assert tension[2]["N"] == 64 and tension[2]["quadratic_upper_M_8"] == 35
    assert tension[2]["lower_proved"] == 12


def test_q2_robustness_certificates():
    q2 = core.q2_robustness_report()
    assert all(q2["pauli_products"].values())
    assert q2["matched_profile_4_4_16_4_16_4_4"]
    assert q2["contraction_trivial_eq_S_trivial"]
    assert q2["contraction_pauli_eq_S_pauli"]
    assert q2["M2_profile_4_4_4_flat"]
    assert q2["M2_box_2_3"]["bijective_matching"]
    assert q2["M2_box_2_3"]["terms"] == [[0, 0, 0], [1, 3, 2]]
    assert q2["M2_slice_block_rank_formula"]["tuples_checked"] == 81
    assert q2["M2_slice_block_rank_formula"]["rank_formula_holds_81"]
    assert q2["M2_slice_block_rank_formula"]["nonzero_ranks"] == [0, 2, 4]
    assert q2["boxes_n1"]["T_trivial"]["ok"]
    assert q2["boxes_n1"]["T_pauli"]["ok"]
    rs = q2["rank_squeeze"]
    assert rs["exact_rank_T_trivial"] == 16
    assert rs["exact_rank_T_pauli"] == 16
    assert rs["border_rank_equals_rank_both"]
    tc = q2["two_cover_intersection_audit"]
    assert tc["Q_pairwise_ok"] and tc["K_pairwise_ok"]


def test_operator_matroids_certificates():
    opm = core.operator_matroids_report()
    assert opm["charpolys_match_all_7_masks"]
    assert opm["all_cuts_flat_both"]
    assert opm["norm_sq_trace_6_both"]
    assert opm["grams_differ_on_pair_cuts"]
    assert opm["maxrank_T_sk_2"]
    assert opm["maxrank_S_prime_3"]
    assert opm["S_prime_witness_det"] == "-2"
    assert opm["ncrank_both_3"]["W_sk_blowup_d2_rank"] == 6
    assert opm["ncrank_both_3"]["both_equal_3"]
    assert opm["singleton_ranks_T_sk_S_prime"] == [3, 3]
    assert opm["multiplicativity_witness"]["fails_multiplicativity"]
    assert opm["multiplicativity_witness"]["witness_rank"] == 2
    assert opm["dm_inequality_holds_on_pair"] == (True, True)


def test_ca_certificates():
    ca = core.ca_inverse_layout_report()
    assert ca["inverse_checked_count"] == 38
    assert ca["inverse_all_ok"]
    assert ca["decimation_all_ok"]
    assert ca["decimation_count"] == 39
    assert ca["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"]
    assert not ca["n5_conjugacy"]["P5_eq_Q5"]
    assert ca["two_power_shared_gaps"] == [1, 0, 1, 0]
    assert ca["two_power_separate_gaps"] == [1, 4, 9, 20]
    assert ca["identity_omega_edge"]["strict_less"]
    sg = core.ca_sparse_and_semigroup_report()
    exa = sg["sparse_counterexamples"]["example_a"]
    exb = sg["sparse_counterexamples"]["example_b"]
    assert exa["X_A"] == 2 and exa["V_times_X_A"] == 16
    assert exa["refutes_unqualified_formula"] and exa["same_transfer_polynomial"]
    assert exb["X_A"] == 20 and exb["V_times_X_A"] == 160
    assert exb["claimed_N2_N2minus1"] == 192
    assert exb["refutes_unqualified_formula"] and exb["same_transfer_polynomial"]
    assert sg["semigroup_sizes_match_audit"]
    assert sg["semigroup_unreachable_units_match_audit"]
    assert sg["semigroup_all_rev_inv_closed"]
    assert sg["semigroup_mixed_zero"]
    mm = sg["semigroup_notes_max_word_length_mismatches"]
    assert [m["N"] for m in mm] == [2, 3, 4, 6, 9, 12]
    assert [m["recomputed"] for m in mm] == [2, 2, 3, 4, 11, 9]


def test_moment_and_primary_sources():
    mom = core.moment_notation_report()
    assert mom["true_normalized_profile"] == ["1/3", "2/3"]
    assert mom["all_legs_filtered_normalized_profile"] == ["1/9", "8/9"]
    assert mom["notation_is_inconsistent"]
    src = sections.primary_sources_with_hashes()
    ids = [s["id"] for s in src]
    assert ids == ["CLVW20", "KMZ20", "CVZ17", "CARRIED_UNVERIFIED"]
    for s in src:
        assert len(s["normalized_quote_sha256"]) == 64
    assert sections.STARTUP_WEB_SEARCH["web_search_response_ids"] == [
        "my0y2tonkpd0if"]


def test_verdict_ledger_and_discrepancies():
    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_reframing", "confirmed_with_counterexample",
               "refuted", "outdated", "open"}
    assert len(sections.VERDICT_LEDGER) == 34
    counts = {}
    for v in sections.VERDICT_LEDGER:
        assert v["verdict"] in allowed
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    assert counts == {"confirmed": 19, "confirmed_with_qualification": 5,
                      "refuted": 8, "open": 1,
                      "confirmed_with_reframing": 1}
    assert len(sections.DISCREPANCY_REGISTER) == 10
    assert [d["id"] for d in sections.DISCREPANCY_REGISTER] == [
        "D%02d" % i for i in range(1, 11)]
    assert len(sections.REDIRECTED_QUESTIONS) == 8
    assert len(sections.HIDDEN_ASSUMPTIONS) == 10
    assert len(sections.CONFLATION_REGISTER) == 8
    assert len(sections.NARRATIVE_SECTIONS) == 9
    assert len(sections.RESIDUAL_RISKS) >= 6
