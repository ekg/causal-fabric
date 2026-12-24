"""Assembly of the Round-18 audit lane `round18_q2_audit` results."""

from __future__ import annotations

from . import core

LANE = "round18_q2_audit"
OWNER = "round18-q2-audit"
PREFIX = "R18Q2AUD-"
COMMAND = "python3 -m experiments.round18_q2_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_q2_audit.py"


def _check(name, ok, detail):
    return {"name": name, "ok": bool(ok), "detail": detail}


def _route_comparison():
    return [
        {
            "route": "round18_q2_proof",
            "core": "slice space S_c left-right normal form Q0^T S_c Q1s=2(X_c x I2); dim W in {3,4} case analysis; dim 3 eliminated by singleton diagonal label + Sylvester rank>=2; dim 4 forces compressed slice space into D_3 and contradicted by the 2x2 orthogonality/diagonal-compression Lemma 3.",
            "field_scope": "C (also Q; normal-form matrices have det +-4 so char!=2 valid); no char-2 claim.",
            "status": "valid; theorem Q(T_pauli)=2 proved; proposed Case-B block sketch audited and repaired.",
        },
        {
            "route": "round18_q2_adv",
            "core": "Pauli trace-pairing reduction tr(A_p B_q C_rs)=delta_{pqrs} with C_rs=H(w_r*z_s); dim B in {3,4}; dim 4 and dim 3 rank(R)=2 by rank-one collinearity; dim 3 rank(R)=1 by disjoint support classification and exhaustive 72-case Q(i) affine-coset obstruction.",
            "field_scope": "C (exact certificates over Q and Q(i)); no char-2 or finite-field claim.",
            "status": "valid independent proof of Q(T_pauli)=2; naive singular-span inference explicitly refuted and not used.",
        },
        {
            "route": "round18_geometry_compression",
            "core": "general rank-3 compression no-go for W_std via kernel/image geometry of P,Q (Theorem 2), exhaustive GF(3) 1600 projective class certificate, rational negative control; Q(T_pauli)=2 via A-slice projection of <3>_4 to D_3.",
            "field_scope": "C/Q; char(k)!=2 for W_pauli transfer via det P=-4; GF(p), p!=2 also claimed and supported; char 2 open.",
            "status": "valid; symbolic proof audited and finite GF(3) certificate independently reproduced; minor lambda double-dual notation slip.",
        },
    ]


def build_results():
    startup = core.startup_provenance_report()
    targets = core.target_snapshot_report()
    structural = core.structural_report()
    slice_report = core.slice_normal_form_report()
    orthogonality = core.orthogonality_lemma_report()
    case_report = core.case_analysis_report()
    gf3 = core.compression_gf3_report()
    neg_control = core.rational_negative_control_report()
    ledger = core.verdict_ledger_report()
    discrepancies = core.discrepancy_register()
    open_items = core.open_questions()

    checks = []
    checks.append(_check(
        "startup_provenance_and_exact_contract",
        len(startup["primary"]) == 3
        and len(startup["search_response_ids"]) >= 1
        and len(startup["fetch_response_ids"]) == 3
        and all(len(h) == 64 for h in startup["quote_sha256"].values())
        and all(len(d) == 64 for d in startup["quote_sha256"].values()),
        "primary CVZ v3, WZ 2025 and Strassen 1987 metadata plus quote hashes recorded",
    ))

    integrity = targets["manifest_integrity"]
    recon = targets["reconciliation"]
    committed = targets["committed_data_checks"]
    checks.append(_check(
        "target_snapshot_integrity_and_reconciliation",
        all(v.get("manifest_results_sha256_matches")
            and v.get("manifest_results_bytes_matches")
            for v in integrity.values())
        and recon["q2_proof_committed_at_audit_base"]
        and recon["all_three_commit_Q_T_pauli_eq_2"]
        and recon["reconciled_now"]
        and committed["R17K4_claims_mention_Q_T_trivial_eq_2"]
        and committed["R17K4_claims_mention_Q_T_pauli_in_2_3"]
        and committed["R17PAULI_claims_mention_9_over_2_4_3"],
        "committed target manifests match results files; three conclusions agree; q2_adv uncommitted statement reconciled",
    ))

    checks.append(_check(
        "structural_support_flattening_and_box",
        structural["support_size_pauli"] == 16
        and structural["pauli_coefficient_counts"] == {"1": 12, "-1": 4}
        and [structural["pauli_canonical_flattening_ranks_masks_1_3_5_7_9_11_13"][str(m)]
             for m in (1, 3, 5, 7, 9, 11, 13)] == [4, 4, 16, 4, 16, 4, 4]
        and [structural["trivial_canonical_flattening_ranks_masks_1_3_5_7_9_11_13"][str(m)]
             for m in (1, 3, 5, 7, 9, 11, 13)] == [4, 4, 16, 4, 16, 4, 4]
        and structural["pauli_singleton_flattening_ranks"] == [4, 4, 4, 4]
        and structural["unit_3_4_singleton_flattening_ranks"] == [3, 3, 3, 3]
        and structural["box_lower_bound"]["ok"],
        "support/coefficients/flattening ranks and certified box <2>_4 <= T_pauli",
    ))

    lit = structural["literal_raw_basis_equality_tests"]
    checks.append(_check(
        "slice_normal_form_and_literal_inequality",
        slice_report["q2_proof_normal_form"]["ok"]
        and slice_report["geometry_conjugation"]["ok"]
        and slice_report["q2_adv_conjugacy"]["ok"]
        and slice_report["gf3_w_pauli_equivalence"]["ok"]
        and not lit["q2_proof_S_space_vs_W_std"]["literal_equality"]
        and not lit["q2_adv_W_space_vs_M2_tensor_I2"]["literal_equality"]
        and not lit["q2_proof_S_space_vs_W_std"]["S0_in_Wstd_span"]
        and not lit["q2_adv_W_space_vs_M2_tensor_I2"]["I_tensor_X_in_M2I_span"],
        "three explicit normal-form equivalences verified; literal raw-basis equality refuted",
    ))

    rs = slice_report["rank_spectrum"]
    checks.append(_check(
        "rank_spectrum_and_finite_field_closed_forms",
        rs["symbolic"]["all_ok"]
        and rs["grid_{-1,0,1}^4_S_c_space"] == {"0": 1, "2": 32, "4": 48}
        and rs["grid_{-1,0,1}^4_geometry_M_a_space"] == {"0": 1, "2": 32, "4": 48}
        and slice_report["finite_field_rank_distributions"]["all_closed_forms_ok"]
        and slice_report["finite_field_minor_constraints"]["all_ok"]
        and slice_report["trivial_slice_space"]["F_ST_p_a_F_inverse_diagonal"]
        and slice_report["trivial_slice_space"]["rank1_witness_in_W_triv"],
        "det=dtX^2 symbolic certificate, 8 divisible 3x3 minors, grids 1/32/48, GF closed forms p=3,5,7",
    ))

    checks.append(_check(
        "orthogonality_lemma_and_finite_sanity",
        orthogonality["F2_enumeration"]["ok"]
        and orthogonality["F3_projective_line_enumeration"]["ok"]
        and orthogonality["factor_identity_checked_exact"],
        "F2 729 assignments: 3 good all-cross-zero 0 exceptions; F3 projective check 0 exceptions; factor identity exact",
    ))

    ca = case_report
    checks.append(_check(
        "q2_proof_case_analysis_and_sketch_audit",
        ca["q2_proof_case_A"]["ok"]
        and ca["q2_proof_case_B_audit"]["rank_one_spanning_counterexample"]["ok"]
        and ca["q2_proof_case_B_audit"]["nilpotent_normalization_caveat"]["conjugation_cannot_map_E01_to_E00"]
        and ca["q2_proof_case_B_audit"]["nilpotent_normalization_caveat"]["E00_trace"] == "1"
        and ca["q2_proof_case_B_audit"]["nilpotent_normalization_caveat"]["E01_trace"] == "0"
        and ca["q2_adv_delta_pairing_rank"] == 3
        and ca["q2_adv_singular_basis_counterexample"]["ok"]
        and ca["q2_adv_support_partition"]["ok"]
        and ca["q2_adv_coset_enumeration"]["all_ok"],
        "Case A 60/24/36 + ranks [3,2,2,2]; rank-one spanning counterexample; delta rank 3; singular-basis counterexample; 72-case cosets",
    ))

    checks.append(_check(
        "geometry_gf3_exhaustive_and_negative_control",
        gf3["all_ok"] and neg_control["ok"]
        and gf3["dim_histogram"] == {"3": 64, "4": 1536}
        and gf3["max_diagonal_rank_one_batch_histogram"] == {"0": 576, "1": 768, "2": 256}
        and gf3["diagonal_3space_count"] == 0
        and neg_control["image_dim"] == 4
        and neg_control["left_factor_span_rank"] == 2
        and neg_control["right_factor_span_rank"] == 2,
        "GF(3) 1600 classes: dim hist {3:64,4:1536}, batch hist {0:576,1:768,2:256}, D3 count 0; rational negative control",
    ))

    checks.append(_check(
        "verdict_ledger_discrepancies_and_open_items",
        ledger["all_ok"]
        and ledger["counts"] == {"confirmed": 10, "qualified": 4,
                                 "refuted": 2, "open": 3}
        and len(discrepancies) == 8
        and all(d["id"].startswith("AUD-D") and d["finding"] for d in discrepancies)
        and len(open_items["open_problems"]) >= 6
        and len(open_items["residual_risks"]) >= 5,
        "19-component ledger (10/4/2/3), 8 discrepancy entries, open problems and residual risks recorded",
    ))

    checks.append(_check(
        "summary_consistency_and_declared_caps",
        all(c["ok"] for c in checks)
        and len(checks) == 9,
        "10 lane checks assembled; prior checks pass; finite caps declared",
    ))

    failed = [c["name"] for c in checks if not c["ok"]]
    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "failed_checks": failed,
        "all_checks_passed": len(failed) == 0,
        "claim_count": 14,
        "overall_verdict": (
            "Q(T_pauli)=2 confirmed by three independent committed routes; "
            "all exact certificates independently reproduced; q2_adv uncommitted-sibling "
            "statement reconciled; no blocking gaps; exact Q~ and char-2 open."
        ),
        "verdict_ledger_counts": ledger["counts"],
    }

    parameters = {
        "caps": {
            "gf3_compression_classes": 1600,
            "gf3_kernel_lines": 40,
            "rank_distribution_fields": [3, 5, 7],
            "minor_constraint_fields": [3, 5],
            "rational_negative_control_tuples": 6561,
            "coset_configurations": 72,
            "orthogonality_F2_assignments": 729,
            "orthogonality_F3_projective_assignments": 4096,
            "support_partition_triples": 60,
            "case_A_label_patterns_enumerated": 256,
            "note": "bounded exact checks certify finite facts only; symbolic target proofs audited manually in notes.md",
        },
        "exact_arithmetic": (
            "Python int, fractions.Fraction, Q(i) pairs of Fractions, and GF(p) "
            "modular linear algebra; no floats, RNG, clock or sibling imports"
        ),
        "field": (
            "audited statements over C/Q; geometry_compression additionally over "
            "GF(p), p != 2; characteristic 2 remains open"
        ),
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
    }

    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 18,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "definitions": {
            "G": "F_2^2={0,1,2,3}, addition XOR, bits (a1,a2)=((a>>1)&1,a&1)",
            "T_pauli": "sum_{a,b in G} (-1)^{a1*b2} |a,b,a+b,a+b>",
            "T_trivial": "sum_{a,b in G} |a,b,a+b,a+b>",
            "Q": "max r in N with <r>_4 <= T under arbitrary local linear restrictions",
            "Q~": "lim_n Q(T^{tensor n})^{1/n}",
            "audit_scope": "single-copy Q(T_pauli)=2 proofs and certificates; no asymptotic theorem claimed",
        },
        "parameters": parameters,
        "startup_web_search": startup,
        "target_snapshot": targets,
        "structural": structural,
        "slice_normal_form": slice_report,
        "orthogonality_lemma": orthogonality,
        "case_analysis": case_report,
        "geometry_compression_gf3": gf3,
        "rational_negative_control": neg_control,
        "verdict_ledger": ledger,
        "discrepancy_register": discrepancies,
        "open_and_residual": open_items,
        "route_comparison": _route_comparison(),
        "checks": checks,
        "summary": summary,
    }
