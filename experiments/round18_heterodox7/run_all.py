"""Deterministic runner for round18_heterodox7.

Writes canonical data/results.json (sorted keys, indent 2, trailing newline)
and manifest.json with SHA-256/bytes of results, owned files and test.
"""
import hashlib
import json
import os
import sys

from . import core, sections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def mk(cid, name, ok, detail):
    return {"id": cid, "name": name, "ok": bool(ok), "detail": detail}


def build_checks(prov, man, oa3, crm, mf4, mmh, mmas2, cm3, gc2, res, cons):
    checks = []
    # C01
    ok = (prov["no_floats_rng_clock_thirdparty_sibling_import"] and
          not prov["hygiene_issues"] and
          len(prov["startup_web_search_ids"]) >= 1 and
          len(prov["fetch_content_ids"]) >= 1 and
          len(prov["exact_arithmetic"]) >= 2)
    checks.append(mk("C01", "provenance_and_exact_arithmetic_contract", ok, {
        "startup_web_search_ids": prov["startup_web_search_ids"],
        "fetch_content_ids": prov["fetch_content_ids"],
        "hygiene_issues": prov["hygiene_issues"],
        "caps": prov["caps"],
    }))
    # C02
    exp_status = {"proved": 583, "independently reproduced": 159,
                  "conjectural": 55, "refuted": 23}
    failed_lanes = {x["lane"] for x in man["audit_lanes_with_failed_checks"]}
    ok = (man["results_hash_failures"] == [] and
          man["claim_count_failures"] == [] and
          man["missing_registration_or_reproduce"] == [] and
          man["missing_tests"] == [] and
          man["lane_count_excluding_self"] == 59 and
          man["root_claim_total"] == 4830 and
          man["root_r18_claims"] == 820 and
          man["root_r18_status_counts"] == exp_status and
          man["root_duplicate_ids"] == [] and
          man["root_lane_map_failure_count"] == 0 and
          man["root_field_mismatch_count"] == 0 and
          man["status_canonical_diffs"] == [] and
          man["test_files_total"] == 314 and
          man["test_files_r18"] == 59 and
          man["manifest_hash_mismatch"].get("audited_target_sha256") == 134 and
          man["manifest_hash_mismatch"].get("cited_text_sha256") == 1 and
          len(man["live_self_hash_mismatch"]) == 1 and
          failed_lanes == {"round18_heterodox6", "round18_reconciliation_audit",
                           "round18_source_novelty2"} and
          len(man["bare_numeric_claim_id_lanes"]) == 7 and
          bool(man["stale_doc_count_patterns"]) and
          man["manuscript_stale_n16_open_phrase_present"] is True)
    checks.append(mk("C02", "manifest_root_document_integrity", ok, {
        "lanes": man["lane_count_excluding_self"],
        "root_claims": man["root_claim_total"],
        "root_r18": man["root_r18_claims"],
        "root_r18_status_counts": man["root_r18_status_counts"],
        "test_files_total": man["test_files_total"],
        "test_files_r18": man["test_files_r18"],
        "def_test_total": man["def_test_total"],
        "def_test_r18": man["def_test_r18"],
        "manifest_hash_mismatch": man["manifest_hash_mismatch"],
        "audited_target_drift_total": man["audited_target_drift_total"],
        "audited_target_drift_by_lane": man["audited_target_drift_by_lane"],
        "live_self_hash_mismatch": man["live_self_hash_mismatch"],
        "audit_lanes_with_failed_checks": man["audit_lanes_with_failed_checks"],
        "bare_numeric_claim_id_lanes": man["bare_numeric_claim_id_lanes"],
        "stale_doc_count_patterns": man["stale_doc_count_patterns"],
        "doc_lane_token_coverage": man["doc_lane_token_coverage"],
        "key_lane_presence_in_docs": man["key_lane_presence_in_docs"],
        "status_conditional_flattened_to_proved_count":
            man["status_conditional_flattened_to_proved_count"],
    }))
    # C03 OA3
    dp = oa3["determinant_polynomials"]
    dual = oa3["dual_slice_data"]
    ok = (dp["T_C4_trivial"]["monomials"] == 10 and
          dp["T_C4_trivial"]["equals_minus_character_product_over_Qi"] and
          dp["T_F2_2_trivial"]["monomials"] == 11 and
          dp["T_F2_2_trivial"]["equals_character_product"] and
          dp["T_F2_2_pauli"]["monomials"] == 10 and
          dp["T_F2_2_pauli"]["equals_minus_q_squared"] and
          oa3["gl_scaling_test"]["ok"] and oa3["block_ledger_ok"] and
          oa3["same_order_pairs"] == 13 and
          oa3["separated_all_n_pairs"] == 11 and
          len(oa3["unseparated_pairs"]) == 2 and
          oa3["d4_n2_ok"] and oa3["tensor_power_identities"]["ok"] and
          oa3["epsilon_values"] == {
              "OA_plus": "96", "OA_minus": "48", "T_F2_2_trivial": "192",
              "T_F2_2_pauli": "0", "K4": "288", "m0": "0", "m1": "0",
              "<2>_4": "0", "<3>_4": "0", "<4>_4": "24"} and
          oa3["OA_plus_R"] == "1/84934656" and
          oa3["OA_minus_R"] == "-1/5308416" and
          dual["m0"]["03|12"]["witness_rank"] == 3 and
          dual["m0"]["03|12"]["detpoly_identically_zero"] is True and
          dual["m0"]["03|12"]["common_kernel_dim"] == 1 and
          dual["m1"]["03|12"]["witness_rank"] == 2 and
          dual["m1"]["03|12"]["common_kernel_dim"] == 2 and
          oa3["OA_profiles"]["OA_plus"] == [4, 16, 16, 4, 16, 4, 4] and
          oa3["OA_profiles"]["OA_minus"] == [4, 16, 16, 4, 16, 4, 4] and
          oa3["unit_I_parenthetical"]["claim_parenthetical_correct"] is False)
    checks.append(mk("C03", "oa3_determinant_dual_and_all_n_factor_degree", ok, oa3))
    # C04 CRM
    ok = (crm["targets_1_12"] == [4, 13, 46, 163, 582, 2076, 7415, 26483,
                                   94586, 337826, 1206594, 4309533] and
          crm["target_minimality_ok"] and
          crm["rmax_1_8"] == [3, 11, 45, 181, 724, 2896, 11585, 46341] and
          crm["rmax_boundary_ok"] and crm["box_N4_ok"] and
          crm["box_N16_ok"] and crm["box_theorem_bound_N16"] == 6 and
          crm["mixing_lemma_grid"]["invertible_matrices"] == 48 and
          crm["mixing_lemma_grid"]["pairs"] == 2304 and
          crm["mixing_lemma_grid"]["diag_condition_pairs"] == 32 and
          crm["mixing_lemma_grid"]["matching_weighted_perm_equivalence"] and
          crm["min_obstruction_exceptions_n24"] == [12] and
          crm["CALG_multiset"]["size"] == 2079 and
          crm["CALG_multiset"]["max_t_plus_u"] == 65 and
          crm["CALG_multiset"]["sum_inv_t"] == "4223/66" and
          crm["diagonal_excess"] == {"n4_triv": 70, "n6_pauli": 56,
                                     "n5_triv": 140})
    checks.append(mk("C04", "crm_box_bound_and_character_rowspace_cap", ok, crm))
    # C05 MF4
    sr = mf4["slice_rank_rows"]
    grouped = mf4["koszul_grouped_4party"]
    ok = (mf4["basis_det_ok"] and mf4["all_49_pair_laws_ok"] and
          mf4["mean7"]["fails_multiplicativity"] and
          mf4["geom7"]["fails_additivity_exact"] and
          mf4["two_two_mean"]["fails_multiplicativity"] and
          mf4["min7"]["fails_additivity"] and
          mf4["prod22"]["fails_normalization"] and
          mf4["slice_rank_witness"]["ok"] and
          sr["Y3"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True} and
          sr["U3"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True} and
          sr["T_sk"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True} and
          sr["S_prime"]["slice_rank_window"] == {"lower": 3, "upper": 3, "exact": True} and
          sr["W3"]["slice_rank_window"]["exact"] and
          sr["Td"]["slice_rank_window"]["exact"] and
          sr["M2"]["slice_rank_window"] == {"lower": 3, "upper": 4, "exact": False} and
          mf4["koszul_3party"]["M2"] == [4, 16, 16, 4] and
          mf4["koszul_3party"]["Delta4"] == [4, 12, 12, 4] and
          mf4["koszul_3party"]["T_sk"] == [3, 9, 3] and
          mf4["koszul_3party"]["S_prime"] == [3, 8, 3] and
          mf4["koszul_3party"]["Y3"] == [3, 6, 3] and
          mf4["ambient_ok"] and
          mf4["koszul_monotonicity_witness"]["non_monotone"] and
          mf4["koszul_monotonicity_witness"]["K1_2_3"] == 2 and
          mf4["koszul_monotonicity_witness"]["K1_S_dims3"] == 4 and
          mf4["koszul_axiom_failures"]["normalization_fail"] and
          mf4["koszul_axiom_failures"]["additivity_fail"] and
          mf4["koszul_axiom_failures"]["multiplicativity_fail"] and
          mf4["koszul_axiom_failures"]["phi_K_multiplicativity_not_refuted"] and
          grouped["T_trivial"]["K1"] == 12 and grouped["T_pauli"]["K1"] == 16 and
          grouped["OA_plus"]["K1"] == 16 and grouped["OA_minus"]["K1"] == 16 and
          grouped["OA_plus"]["K2"] == 24 and grouped["OA_minus"]["K2"] == 24)
    checks.append(mk("C05", "mf4_slice_rank_koszul_classification", ok, mf4))
    # C06 MMH
    cat = mmh["koszul_cap_catalogue"]
    ranks = mmh["rank_product_table"]
    rect = {tuple(x["dims"]): x for x in mmh["rectangular_rows"]}
    ok = (mmh["koszul_cap_closed_form_ok"] and
          [x["exact"] for x in mmh["koszul_cap_square_rows"]] ==
          ["6", "81/5", "30", "625/13", "70"] and
          cat["(2,2,2)"]["cap"] == "6" and
          cat["(3,3,4)"]["cap"] == "108/5" and
          cat["(3,4,4)"]["cap"] == "176/7" and
          cat["(4,4,4)"]["cap"] == "30" and
          mmh["m2_projection_search"]["ok"] and
          mmh["quadratic_asymptotic"]["identity_ok"] and
          mmh["quadratic_asymptotic"]["sandwich_ok"] and
          all(mmh["omega_brackets"].values()) and
          mmh["strassen_7_ok"] and mmh["strassen_49_M4_ok"] and
          rect[(2, 2, 5)]["exact"] and rect[(2, 2, 6)]["exact"] and
          rect[(2, 3, 5)]["exact"] and rect[(2, 3, 6)]["exact"] and
          rect[(2, 4, 5)]["exact"] and
          rect[(3, 3, 5)]["found"] and rect[(3, 3, 5)]["upper_floor"] == 7 and
          not rect[(3, 3, 5)]["exact"] and
          rect[(3, 4, 4)]["found"] and rect[(3, 4, 4)]["upper_floor"] == 8 and
          ranks["6"]["upper"] == 161 and ranks["8"]["upper"] == 336 and
          ranks["9"]["upper"] == 529 and ranks["16"]["upper"] == 2304 and
          ranks["64"]["upper"] == 110592 and ranks["81"]["upper"] == 279841)
    checks.append(mk("C06", "mmh_caps_subrank_rankproduct", ok, mmh))
    # C07 MMAS2
    cm = mmas2["chain_matched"]
    ok = (mmas2["kmz_formula"]["formats"] == 64 and
          mmas2["kmz_formula"]["min1_count"] == 37 and
          mmas2["kmz_formula"]["min1_ok"] and
          mmas2["kmz_formula"]["ceil_sq_ok"] and
          mmas2["strict_gap_ok"] and
          all(v["equal"] for v in mmas2["order16_gr_blindness"].values()) and
          cm["order16_all_three_matched"] is True and
          cm["order8_all_three_matched"] is False and
          cm["C4_plus_M2_flat"] is False and
          cm["C4_plus_M2_singleton_spec"] == {"1/12": 4, "1/6": 4} and
          mmas2["padding"]["profile_ok"] and
          all(v["value_at_4"] == 0 for v in
              mmas2["chain_difference_polynomials"].values()))
    checks.append(mk("C07", "mmas2_gr_qbar_chains_and_order8_refutation", ok, mmas2))
    # C08 CM3
    ec = cm3["eca_classification"]
    ok = (ec["q_min_distribution"] == {"1": 6, "2": 22, "3": 88, "4": 140} and
          ec["nondecreasing_count"] == 256 and ec["strict_count"] == 254 and
          ec["left_permutive_full"] == [30, 45, 75, 105, 120, 135, 150, 180, 210, 225] and
          ec["right_permutive_only_q3"] == [86, 89, 101, 106, 149, 154, 166, 169] and
          ec["q1_rules"] == [0, 51, 85, 170, 204, 255] and
          ec["extreme_permutive_formula_all_rules_ok"] and
          cm3["rule150_family"]["n_count"] == 38 and
          cm3["rule150_family"]["all_ok"] and
          cm3["frobenius"]["ok"] and
          cm3["ring_wrap_witness"]["ok"] and
          cm3["layout_conflict_witness"]["ok"] and
          cm3["nonlinear_pair"]["separation_10_vs_8_k2_3_4"] and
          cm3["partitioned_b2"]["perm_count"] == 24 and
          cm3["partitioned_b2"]["all_affine"])
    checks.append(mk("C08", "cm3_myhill_nerode_eca_and_family", ok, cm3))
    # C09 GC2
    coh = gc2["cohomology"]
    ok = (gc2["pt_formula_ok"] and
          gc2["direct_pt_ranks_small"] == {
              "C6_triv": 6, "S3_triv": 18, "Z2Z4_triv": 8,
              "Z2Z4_nontriv": 32, "D4_triv": 20, "D4_nontriv": 32,
              "Q8_triv": 20} and
          gc2["pt_separated_pairs"] == 17 and
          gc2["rank_windows_separated_pairs"] == 15 and
          [coh[k]["class_count_2pow"] for k in
           ("C6", "S3", "Z2xZ4", "D4", "Q8", "A4", "Z2xZ6", "Z4xZ4")] ==
          [1, 1, 2, 2, 1, 2, 2, 2] and
          coh["Z4xZ4"]["dim_H2_F2"] == 3 and coh["Z4xZ4"]["image_dim"] == 1 and
          all(v["identity_ok"] for v in gc2["det_identity_checks"].values()) and
          gc2["caps"]["large_pt_wi_512_not_rebuilt"] is True)
    checks.append(mk("C09", "gc2_pt_rank_and_determinant_identity", ok, gc2))
    # C10 residues
    sr = res["stale_residues"]
    ok = (res["majorization"]["flat_is_majorization_minimum"] and
          res["majorization"]["spectrum_majorizes_flat"] and
          not res["majorization"]["flat_majorizes_spectrum"] and
          res["ghz_balanced_rigidity"]["all_ok"] and
          res["target13_46_scan"]["unqualified_target13_46_open_claim_rows"] == [] and
          res["target13_46_scan"]["obstruction_11"]["ok"] and
          res["target13_46_scan"]["obstruction_45"]["ok"] and
          sr["algebraic_asymptotic_results_flag_true"] is True and
          sr["algebraic_asymptotic_sections_flags_active"] is True and
          sr["algebraic_asymptotic_notes_body_balanced_rigidity_argument"] is True and
          sr["mm_decouple_notes_body_Alt3_open"] is True and
          sr["mm_decouple_notes_appended_correction"] is True and
          sr["spx2_notes_body_kron_stale"] is True and
          sr["spx2_notes_appended_correction"] is True and
          sr["spx2_results_K1_W3xW3_12"] is True and
          sr["spx2_results_stale_text_6_not_4"] is True and
          res["spx2_kron_fix"]["K1_W3_tensor_W3"] == 12 and
          res["spx2_kron_fix"]["phi_K_W3_tensor_W3"] == "4" and
          "GZ25" in res["alt3"]["source"])
    checks.append(mk("C10", "majorization_alt3_target_supersession_residues", ok, res))
    # C11 claim consistency
    ok = (cons["status_mismatches"] == [] and
          cons["R18HET5_12_mentions_Alt3_open"] is True and
          cons["R18COHAUD_09_supersession_marker"] is True and
          cons["R18CN2E_08_supersession_marker"] is True and
          cons["R18CTN2_07_supersession_marker"] is True and
          cons["R18ALAS_13_non_gl_withdrawal"] is True)
    checks.append(mk("C11", "claim_status_and_supersession_consistency", ok, cons))
    # C12 verdict / discrepancy ledger shape
    vc = {}
    for v in sections.VERDICTS:
        vc[v["status"]] = vc.get(v["status"], 0) + 1
    dc = {}
    for d in sections.DISCREPANCIES:
        dc[d["severity"]] = dc.get(d["severity"], 0) + 1
    ok = (len(sections.VERDICTS) == 20 and vc.get("confirmed", 0) >= 10 and
          len(sections.DISCREPANCIES) == 14 and
          len(sections.RECOMMENDATIONS) >= 8 and
          len(sections.OPEN_LEDGER) >= 5 and
          len(sections.RESIDUAL_RISKS) >= 4)
    checks.append(mk("C12", "verdict_and_discrepancy_ledger", ok, {
        "verdict_count": len(sections.VERDICTS), "verdict_counts": vc,
        "discrepancy_count": len(sections.DISCREPANCIES),
        "discrepancy_severity_counts": dc,
        "recommendation_count": len(sections.RECOMMENDATIONS),
        "open_ledger_count": len(sections.OPEN_LEDGER),
        "residual_risk_count": len(sections.RESIDUAL_RISKS),
    }))
    # C13 primary sources
    ids = [s["id"] for s in sections.SOURCES]
    ok = all(k in ids for k in ("GZ25", "WZ25", "KMZ20", "CVZ17", "KLEINBERG16",
                                "LO15", "COMMITTED")) and \
        any("Lemma 2.5" in s["used"] for s in sections.SOURCES if s["id"] == "GZ25") and \
        any("Theorem 4.22" in s["used"] for s in sections.SOURCES if s["id"] == "WZ25")
    checks.append(mk("C13", "primary_sources_and_versions", ok, {
        "source_ids": ids,
        "startup": sections.STARTUP,
    }))
    # C14 serialization hygiene done by caller
    return checks


def main():
    prov = core.provenance_report()
    man = core.manifest_root_report()
    oa3 = core.oa3_audit()
    crm = core.crm_audit()
    mf4 = core.mf4_audit()
    mmh = core.mmh_audit()
    mmas2 = core.mmas2_audit()
    cm3 = core.cm3_audit()
    gc2 = core.gc2_audit()
    res = core.residues_audit()
    cons = core.claim_consistency_report(man)
    checks = build_checks(prov, man, oa3, crm, mf4, mmh, mmas2, cm3, gc2,
                          res, cons)
    results = {
        "lane": sections.LANE,
        "owner": sections.OWNER,
        "prefix": sections.PREFIX,
        "round": 18,
        "base_commit": sections.BASE_COMMIT,
        "command": "python3 -m experiments.round18_heterodox7.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox7.py",
        "definitions": sections.DEFINITIONS,
        "caps": sections.CAPS,
        "startup": sections.STARTUP,
        "sources": sections.SOURCES,
        "checks": checks,
        "provenance": prov,
        "manifest_audit": man,
        "claim_consistency": cons,
        "oa3_audit": oa3,
        "crm_audit": crm,
        "mf4_audit": mf4,
        "mmh_audit": mmh,
        "mmas2_audit": mmas2,
        "cm3_audit": cm3,
        "gc2_audit": gc2,
        "residue_audit": res,
        "verdict_ledger": sections.VERDICTS,
        "discrepancy_register": sections.DISCREPANCIES,
        "recommendations": sections.RECOMMENDATIONS,
        "open_ledger": sections.OPEN_LEDGER,
        "residual_risks": sections.RESIDUAL_RISKS,
        "manual_test_observations": sections.MANUAL_TEST_OBSERVATIONS,
    }
    # serialization hygiene: no float values and no Fraction( text
    def has_float(obj):
        if isinstance(obj, float):
            return True
        if isinstance(obj, dict):
            return any(has_float(v) for v in obj.values())
        if isinstance(obj, list):
            return any(has_float(v) for v in obj)
        return False
    text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    ser_ok = (not has_float(results)) and ("Fraction(" not in text)
    passed = sum(1 for c in checks if c["ok"])
    failed = [c["id"] for c in checks if not c["ok"]]
    results["checks"].append(mk("C14", "serialization_hygiene_no_float_no_fraction_text",
                                ser_ok, {"no_float_values": not has_float(results),
                                         "no_fraction_text": "Fraction(" not in text}))
    passed = sum(1 for c in results["checks"] if c["ok"])
    failed = [c["id"] for c in results["checks"] if not c["ok"]]
    results["summary"] = {
        "check_count": len(results["checks"]),
        "checks_passed": passed,
        "checks_failed": len(failed),
        "all_checks_passed": not failed,
        "failed_checks": failed,
        "verdict_counts": _counts(sections.VERDICTS, "status"),
        "discrepancy_severity_counts": _counts(sections.DISCREPANCIES, "severity"),
    }
    out_dir = os.path.join(HERE, "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "results.json")
    text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    # manifest
    owned = ["__init__.py", "core.py", "sections.py", "run_all.py",
             "notes.md", "claims.tsv"]
    manifest = {
        "lane": sections.LANE,
        "owner": sections.OWNER,
        "prefix": sections.PREFIX,
        "round": 18,
        "base_commit": sections.BASE_COMMIT,
        "command": "python3 -m experiments.round18_heterodox7.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox7.py",
        "results_file": "data/results.json",
        "results_sha256": sha256(out_path),
        "results_bytes": os.path.getsize(out_path),
        "check_count": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "failed_checks": results["summary"]["failed_checks"],
        "claim_count": _claim_count(),
        "owned_source_sha256": {
            "experiments/round18_heterodox7/" + f: sha256(os.path.join(HERE, f))
            for f in owned if os.path.exists(os.path.join(HERE, f))
        },
        "test_sha256": sha256(os.path.join(ROOT, "tests",
                                          "test_round18_heterodox7.py")),
        "caps": sections.CAPS,
        "runtime_seconds_rounded_note": "not recorded (no wall clock in results)",
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, sort_keys=True, indent=2)
        f.write("\n")
    print("checks: %d/%d passed; failed: %s" %
          (results["summary"]["checks_passed"], results["summary"]["check_count"],
           results["summary"]["failed_checks"]))
    print("results_sha256:", manifest["results_sha256"])
    print("results_bytes:", manifest["results_bytes"])
    print("verdicts:", results["summary"]["verdict_counts"])
    print("discrepancies:", results["summary"]["discrepancy_severity_counts"])
    return 0 if results["summary"]["all_checks_passed"] else 1


def _counts(items, key):
    out = {}
    for it in items:
        v = it.get(key)
        out[v] = out.get(v, 0) + 1
    return out


def _claim_count():
    p = os.path.join(HERE, "claims.tsv")
    if not os.path.exists(p):
        return 0
    return max(0, sum(1 for _ in open(p, encoding="utf-8")) - 1)


if __name__ == "__main__":
    sys.exit(main())
