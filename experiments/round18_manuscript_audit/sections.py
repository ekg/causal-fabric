"""Section assembly for Round-18 lane `round18_manuscript_audit`."""

from __future__ import annotations

from . import core

LANE = "round18_manuscript_audit"
OWNER = "round18-manuscript-audit"
PREFIX = "R18MANA-"
CLAIM_COUNT = 15

DEFINITIONS = {
    "audit_object": "post-rejection remediation and publication artifacts of "
                    "Round 18: manuscript_round18.md, report_round18.md, "
                    "GOAL_SPEC.md, STATUS.md, README.md, ASSUMPTIONS.md, "
                    "COUNTEREXAMPLES.md, REFINEMENT.md, claims.tsv and all 27 "
                    "round18_* lane manifests/results/claims/notes",
    "arithmetic": "python int and fractions.Fraction only; exact Gaussian "
                  "elimination over Q; finite-field subspace census over F_7 "
                  "for the non-commutative rank; no floats, no RNG, no clock",
    "read_only": "sibling lane files are read as committed text/JSON/TSV only; "
                 "no sibling module is imported and no sibling file is edited",
    "promotion_criterion": "a refuted/qualified result is 'promoted' if a "
                           "claim with status proved/independently reproduced, "
                           "a manifest statement or a manuscript theorem asserts "
                           "it unconditionally",
    "verdict_vocabulary": ["confirmed", "qualified", "refuted", "open"],
}


def build_results():
    startup = core.startup_provenance()
    pauli = core.pauli_proof_checks()
    patterns = core.case_A_label_patterns()
    m2 = core.m2_slice_block_checks()
    padding = core.padding_checks()
    thresholds = core.threshold_table(8)
    group_basis = core.group_basis_checks()
    catalogue = core.oa_and_catalogue_checks()
    opm = core.matched_pair_spectra_checks()
    ca = core.ca_checks()
    consistency = core.artifact_consistency()
    struct = core.manuscript_structure()
    docs = core.docs_open_problem_preservation()
    refuted = core.refuted_promotion_audit_wrapper()

    recomputed = {
        "pauli": pauli,
        "patterns": patterns,
        "m2_slice_block": m2,
        "padding": padding,
        "thresholds": thresholds,
        "group_basis": group_basis,
        "catalogue": catalogue,
        "operator_matroids": opm,
        "ca": ca,
    }
    ledger = core.verdict_ledger(recomputed, consistency, struct, refuted)
    discrepancies = core.discrepancy_register(recomputed, consistency, struct,
                                              refuted)
    recs = core.correction_recommendations(discrepancies)
    open_res = core.open_and_residual()

    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("sources_and_startup",
        len(startup["response_ids"]) >= 6 and startup["verified_count"] >= 7,
        f"{len(startup['response_ids'])} recorded response ids; "
        f"{startup['verified_count']} primary sources verified by search/fetch; "
        f"unverified: {startup['unverified']}")

    add("pauli_proof_certificates",
        pauli["identity_1_holds_for_all_c"] and pauli["box_size_two_matching"]
        and pauli["X_c_basis_of_M2"] and pauli["S_c_signed_permutation_invertible"]
        and pauli["T_pauli_sign_counts"] == {"plus": 12, "minus": 4}
        and pauli["naive_singular_span_counterexample"]["span_rank"] == 3
        and pauli["naive_singular_span_counterexample"]["sum_det"] == "-1",
        "slice normal-form identity (1) for all c, det Q0=4, det Q1s=-4, box "
        "terms (0,0,0,0),(1,2,3,3) with coefficient +1, 12/4 sign split, and the "
        "naive singular-span counterexample (ranks 1,1,1, span 3, det -1)")

    add("case_A_label_patterns",
        patterns["valid_patterns"] == 60 and patterns["all_have_singleton_label"],
        f"{patterns['valid_patterns']} valid label patterns "
        f"({patterns['nonzero_only_patterns']} nonzero-only, "
        f"{patterns['with_one_zero_slot']} with one zero slot), all with a "
        "singleton label, matching the manuscript's '60 valid patterns'")

    add("m2_slice_block_and_box",
        m2["slice_supports_match_manuscript"]
        and m2["block_identity_and_rank_doubling_on_grid"]
        and m2["nonzero_slice_ranks_on_grid"] == [0, 2, 4]
        and m2["no_rank_one_slice_element"] and m2["box_size_two_matching"]
        and m2["M2_tensor_M2_equals_M4"],
        "Lemma 3.1 supports/block identity/rank spectrum {0,2,4}/no rank-one "
        "element, Theorem 3.2 box {(0,0,0),(1,3,2)} and M_2 tensor M_2 = M_4")

    add("padding_profiles",
        padding["both_equal_4_4_4_1_4_4_4"],
        f"padded profiles both {padding['M_2']['profile']} with supports "
        f"{padding['M_2']['support']} vs {padding['Delta_4']['support']}")

    add("threshold_table",
        all(r["r_least_since_16n_r3_gt_729n"] for r in thresholds)
        and [r["target_r"] for r in thresholds]
        == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(r["bound_below_target"] for r in thresholds[:5])
        and not thresholds[5]["bound_below_target"]
        and all(r["class_K_above_target"] for r in thresholds[1:])
        and thresholds[0]["class_K_equals_target"],
        "targets (4,13,46,163,582,2076,7415,26483) exact; 2^{n-1}(2^n+1)-1 "
        "below target for n<=5, above at n=6 (2079 > 2076) and for n>=7; "
        "class-K 4^n equal at n=1 and strictly above for n>=2")

    add("group_basis_profile_pt",
        all(v["profile_expected_d_d_d2_d_d2_d_d"] and v["singleton_gram_equals_d_I"]
            for v in group_basis.values())
        and group_basis["F2_2_trivial"]["pt_rank"] == 4
        and group_basis["F2_2_pauli"]["pt_rank"] == 16
        and group_basis["F2_3_trivial"]["pt_rank"] == 8
        and group_basis["F2_3_k1"]["pt_rank"] == 32
        and group_basis["C_4_trivial"]["pt_rank"] == 4,
        "Theorem 5.1 profile [d,d,d^2,d,d^2,d,d] with flat singleton Gram d I_d "
        "and Theorem 5.3 PT ranks 4 (C_4 trivial), 4/16 (F_2^2), 8/32 (F_2^3)")

    cat_ok = (catalogue["OA_plus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
              and catalogue["OA_minus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
              and catalogue["OA_plus"]["pt_rank"] == 16
              and catalogue["OA_minus"]["pt_rank"] == 16
              and catalogue["OA_plus"]["generated_algebra_dim"] == 16
              and catalogue["T_trivial"]["generated_algebra_dim"] == 4
              and catalogue["T_pauli"]["generated_algebra_dim"] == 16
              and catalogue["T_pauli"]["word_span_dims_m1_to_m3"] == [4, 16, 16]
              and catalogue["K4"]["word_span_dims_m1_to_m3"] == [4, 16, 16]
              and catalogue["OA_plus"]["word_span_dims_m1_to_m3"] == [16, 16, 16]
              and catalogue["T_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
              and catalogue["T_pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4])
    add("oa_catalogue_corrected", cat_ok,
        "corrected GF(4) OA tensors: profile [4,16,16,4,16,4,4], PT rank 16, "
        "slice algebra Mat_4 (word spans [16,16,16]) vs T_trivial/T_pauli "
        "C^4/Mat_4 with word spans [4,4,4]/[4,16,16]; K4 [4,4,16,4,4,4,4]")

    add("operator_matroids_separation",
        opm["identical_Gram_charpolys_all_masks"]
        and opm["maxrank_T_sk"] == 2 and opm["maxrank_S_prime"] == 3
        and opm["S_prime_witness_det"] == "-2"
        and opm["ncrank_T_sk"] == 3 and opm["ncrank_S_prime"] == 3
        and opm["blowup_T_sk"]["found"] and opm["blowup_T_sk"]["rank"] == 6
        and opm["blowup_T_sk"]["rank_over_d"] == "3"
        and opm["maxrank_le_ncrank_lt_2maxrank"]
        and opm["row_col_witness"]["maxrank_product"] == 2,
        "T_sk/S' identical Gram charpolys ((L-2)^3, L^6(L-2)^3, L^26(L-6)); "
        "maxrank 2 vs 3 (witness det -2); ncrank 3 on both via F_7 shrink "
        "census; rank-6 d=2 blow-up element (3/2 ratio); W_row x W_col "
        "maxrank 1 -> 2 non-multiplicativity")

    add("ca_rule150_formulas",
        ca["all_formula_checks_pass"]
        and all(r["P_equals_Q_iff_n_eq_4"] for r in ca["rows"])
        and all(f["matches_4N_vs_N_squared"] for f in ca["rule150_power_family"])
        and ca["cube_certificate"]["nine_over_two_pow_four_thirds_gt_three"],
        "P_n Q_n = 1, support 2k+1 with the residue condition, rho(P_n)=1, "
        "rho(Q_n)=floor((n-1)/2), P_4=Q_4 only, on 11 declared n; N=2^m family "
        "W_R_min 4N vs N^2; (9/2^{4/3})^3 = 729/16 > 27")

    add("ca_reversible_counterexamples",
        ca["audit_counterexamples"]["N8_131_109"]["inverse"]
        and ca["audit_counterexamples"]["N8_131_109"]["rho"] == [1, 3]
        and ca["audit_counterexamples"]["N8_131_109"]["W_R_min"] == [32, 64]
        and ca["audit_counterexamples"]["N5_19_13"]["rho"] == [1, 2]
        and ca["audit_counterexamples"]["N5_19_13"]["W_R_min"] == [20, 30],
        "N=8 Rule-150 masks 131/109 inverse with rho 1 vs 3 and W_R_min 32 vs 64; "
        "N=5 masks 19/13 with rho 1 vs 2 and 20 vs 30 (the audit-refuted "
        "general reversible-linear no-separation counterexamples)")

    sc = consistency["status_doc_claims"]
    add("artifact_counts_consistency",
        consistency["lane_count_base"] == 27
        and not consistency["manifest_claim_count_mismatches"]
        and sc["total_claims_matches"] and sc["round18_claims_matches"]
        and sc["status_vector_matches"] and sc["test_files_match"]
        and sc["hash_arithmetic_source_plus_results"]
        and not consistency["report_ledger_check_count_mismatches"]
        and not consistency["manuscript_appendix_check_count_mismatches"]
        and consistency["goal_spec_certificate_count_mismatches"]
        == [{"lane": "wave2_audit", "goal": 12, "actual": 15}],
        "27 lanes, 4,397 claims / 387 Round-18 with status vector "
        "255/98/22/12, all 27 manifest claim_counts match their claims.tsv, "
        "282 test files, 147 source + 27 results = 174 hash entries; single "
        "documented mismatch: GOAL_SPEC lists wave2_audit as 12 claims vs 15")

    add("manifest_hash_verification",
        consistency["results_hash_ok"] == 27 and not consistency["results_hash_bad"]
        and len(consistency["source_hash_bad"]) == 5
        and all(b["key"] == "audited_target_sha256"
                for b in consistency["source_hash_bad"]),
        f"27/27 results_sha256 match; {consistency['source_hash_ok']} source-hash "
        "entries match; the only 5 mismatches are audit-lane "
        "audited_target_sha256 entries for post-audit remediated targets")

    st = struct
    add("manuscript_structure_and_bibliography",
        st["statement_count"] == 13
        and st["statements_without_any_proof_block"] == ["5.2", "5.3"]
        and not st["cited_ids_not_defined_in_body_nor_references"]
        and st["cited_arxiv_not_in_reference_list"] == ["arXiv:1809.08185v2"]
        and st["reference_entries"] == 21
        and st["unterminated_italic_tail"] is not None,
        "13 numbered statements; only Theorems 5.2/5.3 lack a proof block/QED; "
        "all internal cross-references resolve; CLVW20 (arXiv:1809.08185v2) is "
        "cited but missing from the 21 reference entries; unterminated italic "
        "block at the end of the References")

    rp = refuted
    add("refuted_claims_not_promoted",
        rp["coherent_construction"]["theorem2_open_in_claims"]
        and rp["coherent_construction"]["finite_bound_not_promoted_in_results"]
        and rp["coherent_construction"]["exploration_note_marked_nonevidence"]
        and rp["coherent_construction"]["no_proved_claim_mentions_Q_le_2pow2n_minus_1"]
        and rp["ca_bridge"]["refuted_claim_recorded"]
        and rp["ca_bridge"]["narrowed_to_permutation_shifts"]
        and rp["ca_bridge"]["rule150_counterexample_in_claims"]
        and rp["ca_spacetime"]["n4_identity_scope_in_claims"]
        and rp["ca_spacetime"]["identity_omega_zero_in_claims"]
        and rp["ca_spacetime"]["n_ge_5_separation_scope_in_claims"]
        and rp["geometry_monotones"]["claims_corrected_oa_profile_present"]
        and rp["operator_matroids"]["claims_oa_dim_w_16"],
        "no refuted target-lane result is promoted: coherent_construction "
        "Theorem 1 forward / Theorem 2 Q<=N/2 and the finite-witness "
        "obstruction stay OPEN/conjectural and the exploration note is marked "
        "non-evidence; ca_bridge records the refuted general reversible-linear "
        "claim and narrows to permutation shifts; ca_spacetime carries the "
        "n>=5/n=4/identity scope; GF(4) OA corrections are in claims/results")

    add("verdict_and_discrepancy_ledgers",
        ledger["total"] == 20 and sum(ledger["counts"].values()) == 20
        and ledger["counts"].get("confirmed", 0) >= 8
        and discrepancies["total"] == 17
        and len(recs) == 6,
        f"verdict ledger {ledger['counts']} over {ledger['total']} components; "
        f"discrepancy register {discrepancies['severity_counts']} over "
        f"{discrepancies['total']} entries; {len(recs)} correction "
        "recommendation groups")

    add("open_problems_preserved",
        docs["core_docs_preserve_open_frontier"]
        and docs["counterexamples_ledger_preserves_open"]
        and all(struct["open_problem_keywords_present"].values()),
        "GOAL_SPEC/STATUS/README/ASSUMPTIONS/REFINEMENT/report all retain "
        "omega>2, Q~ in [9/2^{4/3},4], R~(U_3)>3 and the open list; the "
        "manuscript section 8 retains all four open-problem groups")

    failed = [c["name"] for c in checks if not c["ok"]]
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 18,
        "prefix": PREFIX,
        "command": "python3 -m experiments.round18_manuscript_audit.run_all",
        "test_command": "python3 -m pytest tests/test_round18_manuscript_audit.py -q",
        "definitions": DEFINITIONS,
        "parameters": {
            "exact_arithmetic": "int, fractions.Fraction; F_7 subspace census for "
                                "ncrank; no floats/RNG/clock",
            "caps": {
                "slice_block_grid": "{-1,0,1}^4 = 81 coefficient tuples",
                "blowup_search_cap": 531441,
                "case_A_label_patterns_enumerated": 256,
                "ca_declared_n": list(core.CA_N_VALUES),
                "rule150_power_family_m": [3, 4, 5, 6, 7],
                "operator_space_grid": "{-1,0,1}^dim",
                "notes": "bounded exact checks certify finite facts only; the "
                         "symbolic proof steps of the manuscript are audited "
                         "structurally and by the recorded lane audits",
            },
            "read_only_paths": [
                "manuscript_round18.md", "report_round18.md", "GOAL_SPEC.md",
                "STATUS.md", "README.md", "ASSUMPTIONS.md", "COUNTEREXAMPLES.md",
                "REFINEMENT.md", "claims.tsv", "experiments/round18_*/**",
                "tests/test_*.py",
            ],
        },
        "startup": startup,
        "checks": checks,
        "data": {
            "pauli": pauli,
            "case_A_label_patterns": patterns,
            "m2_slice_block": m2,
            "padding": padding,
            "threshold_table": thresholds,
            "group_basis": group_basis,
            "catalogue": catalogue,
            "operator_matroids": opm,
            "ca": ca,
            "artifact_consistency": consistency,
            "manuscript_structure": struct,
            "docs_open_problems": docs,
            "refuted_promotion": refuted,
        },
        "verdict_ledger": ledger,
        "discrepancy_register": discrepancies,
        "correction_recommendations": recs,
        "open_and_residual": open_res,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": not failed,
            "claim_count": CLAIM_COUNT,
        },
    }
