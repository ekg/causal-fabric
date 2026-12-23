"""Assemble Round-18 lane `round18_q2_proof` results and deterministic checks."""

from __future__ import annotations

from . import core


def definitions():
    return {
        "field": (
            "The theorem is over C (the argument uses only rank/dimension "
            "identities valid over C). All exact certificates are over Q with "
            "integer entries; the lower-bound box is over Q. No float, RNG, "
            "clock or sibling import is used."
        ),
        "group": (
            "G = F_2^2 = {0,1,2,3} with bit encoding "
            "(a_1,a_2) = ((a>>1)&1, a&1) and addition a+b = a XOR b."
        ),
        "tensor_pauli": (
            "T_pauli = sum_{a,b in G} omega(a,b) |a,b,a+b,a+b>, "
            "omega(a,b)=(-1)^{a_1 b_2}."
        ),
        "tensor_trivial": (
            "T_trivial = sum_{a,b in G} |a,b,a+b,a+b> (same support, all "
            "coefficients +1)."
        ),
        "restriction": (
            "For 4-party tensors S,T, S <= T iff S = (A_0 tensor A_1 tensor "
            "A_2 tensor A_3) T for linear maps A_i."
        ),
        "unit_tensor": (
            "<r>_4 = sum_{j=1}^r e_j tensor e_j tensor e_j tensor e_j."
        ),
        "subrank": (
            "Q(T) = max{r in N : <r>_4 <= T}; Q~(T) = "
            "lim_n Q(T^{tensor n})^{1/n} (CVZ arXiv:1709.07851v3 Sec. 1.1)."
        ),
        "slices_S_c": (
            "S_c = sum_{a+b=c} omega(a,b) e_a tensor e_b, viewed as a 4x4 "
            "matrix in the basis e_a; T_pauli = sum_c S_c tensor (e_c tensor e_c)."
        ),
        "slice_space_L": (
            "L = span{S_c : c in G} subset M_4(C), of dimension 4."
        ),
        "compressed_slices": (
            "x_c = (A_0 tensor A_1)(S_c) = A_0 S_c A_1^T in C^3 tensor C^3."
        ),
        "remaining_leg_product_vectors": (
            "w_c = A_2 e_c tensor A_3 e_c in C^3 tensor C^3 (four product "
            "vectors on the remaining two legs)."
        ),
        "diagonal_space": (
            "D_3 = span{delta_1,delta_2,delta_3} with "
            "delta_p = e_p tensor e_p in C^3 tensor C^3."
        ),
        "wedderburn_map": (
            "phi(e_0)=I_2, phi(e_1)=diag(1,-1), phi(e_2)=[[0,1],[1,0]], "
            "phi(e_3)=[[0,1],[-1,0]], a unital Q-algebra isomorphism "
            "C^omega[G] -> M_2(Q)."
        ),
        "slice_space_normal_form": (
            "{U (X tensor I_2) V : X in M_2(C)} for rank-3 matrices U in "
            "C^{3x4}, V in C^{4x3}; certified by "
            "Q0^T S_c Q1s = 2 (X_c tensor I_2)."
        ),
    }


def parameters():
    return {
        "caps": {
            "slice_space_matrices": 4,
            "wedderburn_product_pairs_checked": 16,
            "cocycle_triples_checked": 64,
            "label_patterns_enumerated_case_A": 256,
            "orthogonality_F2_assignments_enumerated_case_B": 729,
            "exact_finite_check_note": (
                "Bounded finite checks certify finite identities/dimensions "
                "only; the nonexistence of a rank-3 restriction is a symbolic "
                "proof over C in notes.md, not a finite search promoted to a "
                "theorem."
            ),
        },
        "exact_arithmetic": (
            "Python integers and fractions.Fraction internally; all stored "
            "certificates are integers, strings, booleans, lists or dicts; no "
            "floats, no RNG, no clock, no sibling imports."
        ),
        "field": (
            "Theorem over C (rank/dimension argument valid over C); exact "
            "certificates over Q; finite F_2 check is a sanity check of a "
            "field-independent 2x2 orthogonality core only."
        ),
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
    }


def theorem_section():
    return {
        "id": "Q(T_pauli)=2",
        "statement": (
            "For T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2} "
            "|a,b,a+b,a+b> over C, Q(T_pauli) = 2."
        ),
        "upper_bound": {
            "proved": True,
            "result": "Q(T_pauli) <= 2 (<3>_4 <= T_pauli is impossible)",
            "method": (
                "Suppose <3>_4 <= T_pauli with rank-3 local maps A_0,...,A_3. "
                "Decompose T_pauli = sum_c S_c tensor delta_c, set "
                "x_c=A_0 S_c A_1^T and w_c=A_2 e_c tensor A_3 e_c. The tensor "
                "equation sum_c x_c tensor w_c = sum_p delta_p tensor delta_p "
                "gives D_3 subseteq span{w_c}, so dim span{w_c} is 3 or 4. "
                "Case 3 is eliminated by matching a singleton diagonal label "
                "and the rank bound rank(A_0 S_c A_1^T) >= 2. Case 4 forces "
                "x_c in D_3 for all c and, via the slice-space normal form "
                "Q0^T S_c Q1s = 2(X_c tensor I_2), yields rank-3 U,V with "
                "U(X tensor I_2)V diagonal for all X; the core obstruction "
                "lemma forbids this."
            ),
        },
        "lower_bound": {
            "proved": True,
            "result": "Q(T_pauli) >= 2 via the certified box <2>_4 <= T_pauli",
            "method": (
                "Coordinate box A={0,1}, B={0,2}, C=D={0,3} restricts "
                "T_pauli to <2>_4 exactly with coefficients +1."
            ),
        },
        "verdict": "proved",
        "exact_value": 2,
        "proof_repaired_from_proposed_sketch": True,
    }


def open_ledger_section():
    return {
        "open_problems": [
            "Exact Q~(T_pauli) and Q~(T_trivial) inside the committed "
            "interval [9/2^{4/3},4] (equivalently [2^{2H_2(1/3)},4]) remain "
            "open, and equality of the two values is open.",
            "Exact Q(T_trivial)=2 and the prior interval Q(T_pauli) in [2,3] "
            "are committed sibling results cited as data; this lane only "
            "improves Q(T_pauli) to exact 2 and does not re-prove Q(T_trivial).",
            "Extension of this slice-space compression proof to other tensors "
            "(for example OA_+, OA_- or other twisted cocycles) is not "
            "claimed; only T_pauli in the committed convention is proved.",
            "The exact proposed Case-B kernel/normalization block argument is "
            "not accepted as written; a replacement orthogonality lemma is "
            "used. Any future audit should re-check the repair independently.",
            "No asymptotic improvement, no spectral separator and no "
            "general non-monomial classification is obtained in this lane.",
        ],
        "residual_risks": [
            "The proof depends on the party/basis/bit conventions "
            "(a_1,a_2)=((a>>1)&1,a&1) and omega(a,b)=(-1)^{a_1 b_2}; a "
            "different cocycle representative or party order requires a "
            "re-check (the committed conventions are fixed and tested here).",
            "The slice-space normal-form step uses a left-right equivalence "
            "with integer matrices Q0,Q1s of determinants 4 and -4; this is "
            "char-0 algebra and is not claimed in characteristic 2 (where the "
            "finite F_2 sanity check is not the proof).",
            "The significant upgrade from committed [2,3] to exact 2 should "
            "be independently audited before a manuscript claim; coordinator "
            "claims/manifest rebuild is outside this lane.",
            "No finite computation proves a C-statement; finite certificates "
            "only verify the algebraic identities/dimensions used by the "
            "written proof. No tensor-power or asymptotic search is run here.",
            "One external fetch (toc.cs.uchicago.edu PDF) failed DNS; a web "
            "search summary about Q(M_2) was internally inconsistent and was "
            "not used. Only CVZ definitions are relied upon, and they were "
            "fetched from arXiv v3 with recorded ids/hashes.",
        ],
    }


def _build_unchecked_results():
    structural = core.structural_report()
    wedderburn = core.wedderburn_report()
    slice_space = core.slice_space_report()
    case_A = core.case_A_report()
    case_B = core.case_B_report()
    box = core.box_lower_bound_report()
    comparison = core.comparison_report()
    audit = core.proposed_case_B_audit_report()
    sources = core.sources_report()
    startup = core.startup_report()

    theorem = theorem_section()
    theorem["certified_lower_bound_box"] = box["box"]
    theorem["upper_bound"]["finite_certificates"] = {
        "slice_space_normal_form_identity": slice_space[
            "identity_Q0T_S_c_Q1scaled_equals_2_Xc_tensor_I2"
        ],
        "core_obstruction_F2_sanity_exceptions": case_B["orthogonality_lemma"][
            "F2_sanity_check"
        ]["exceptions"],
        "case_A_example_min_compression_rank": case_A[
            "example_min_compression_rank"
        ],
    }

    return {
        "lane": "round18_q2_proof",
        "owner": "round18-q2-proof",
        "round": 18,
        "prefix": "R18Q2P-",
        "command": "python3 -m experiments.round18_q2_proof.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_q2_proof.py",
        "startup_web_search": startup,
        "definitions": definitions(),
        "parameters": parameters(),
        "structural": structural,
        "wedderburn": wedderburn,
        "slice_space": slice_space,
        "case_A": case_A,
        "case_B": case_B,
        "box_lower_bound": box,
        "theorem": theorem,
        "proposed_case_B_audit": audit,
        "comparison": comparison,
        "sources": sources,
        "open_ledger": open_ledger_section(),
    }


def _check(name, ok, summary):
    return {"name": name, "ok": bool(ok), "summary": summary}


def build_checks(results):
    checks = []

    st = results["startup_web_search"]
    params = results["parameters"]
    checks.append(_check(
        "startup_and_exact_contract",
        bool(st["searches"])
        and bool(st["fetches"])
        and params["no_floating_point"]
        and params["no_randomness"]
        and params["no_sibling_imports"]
        and st["web_search_enabled_observed"],
        "web_search/fetch ids recorded; exact-arithmetic/no-float/no-RNG/no-sibling flags set.",
    ))

    s = results["structural"]
    checks.append(_check(
        "structural_support_coefficients_and_ranks",
        s["support_size_pauli"] == 16
        and s["pauli_coefficient_counts"] == {"1": 12, "-1": 4}
        and s["same_support_pauli_trivial"]
        and s["pauli_singleton_flattening_ranks_masks_1_2_4_8"] == [4, 4, 4, 4]
        and s["unit3_singleton_flattening_ranks_masks_1_2_4_8"] == [3, 3, 3, 3]
        and s["rank3_map_lemma"]["hypothesis_verified"],
        "T_pauli support 16 with 12/4 signs; singleton flattening ranks 4 vs <3>_4 rank 3.",
    ))

    w = results["wedderburn"]
    ss = results["slice_space"]
    checks.append(_check(
        "wedderburn_and_pauli_slices",
        w["all_16_basis_products_verified"]
        and w["X_linear_independence_rank"] == 4
        and w["cocycle_violations"] == 0
        and w["cocycle_triples_checked"] == 64
        and w["coordinate_matrix_det"] == 4
        and w["identity_S_c_equals_L_c_P"]
        and ss["all_slices_invertible"]
        and ss["slice_span_dimension"] == 4,
        "phi: C^omega[G] -> M_2(Q) verified on all 16 products; S_c invertible and span dim 4.",
    ))

    checks.append(_check(
        "slice_space_normal_form_M2_tensor_I2",
        ss["Q0_det"] == 4
        and ss["Q1_scaled_det"] == -4
        and ss["identity_Q0T_S_c_Q1scaled_equals_2_Xc_tensor_I2"]
        and ss["M2_tensor_I2_span_dimension"] == 4
        and ss["combined_span_rank_Xc_tensor_I2_and_M2I2"] == 4
        and ss["span_equals_M2_tensor_I2"]
        and ss["normal_form_lemma"]["finite_identity_certificate"],
        "Explicit integer Q0,Q1s with Q0^T S_c Q1s = 2(X_c tensor I_2); span equals M_2 tensor I_2.",
    ))

    cA = results["case_A"]
    checks.append(_check(
        "case_A_elimination",
        cA["valid_label_patterns_with_all_three_labels"] == 60
        and cA["patterns_with_at_least_one_zero_w"] == 24
        and cA["patterns_with_all_four_nonzero_w"] == 36
        and cA["every_valid_pattern_has_a_singleton_label"]
        and cA["example_min_compression_rank"] >= 2
        and cA["sylvester_rank_bound"]["example_ranks_all_at_least_2"],
        "All 60 surjective label patterns have a singleton label; invertible slice compression rank >= 2.",
    ))

    cB = results["case_B"]
    f2 = cB["orthogonality_lemma"]["F2_sanity_check"]
    cex = cB["literal_rank_one_spanning_counterexample"]
    nil = cB["nilpotent_rank_one_normalization_caveat"]
    checks.append(_check(
        "case_B_elimination_and_counterexample",
        f2["assignments_enumerated"] == 729
        and f2["assignments_with_offdiag_orthogonality"] == 3
        and f2["assignments_with_all_cross_orthogonality"] == 3
        and f2["exceptions"] == 0
        and cex["all_rank_one"]
        and cex["all_annihilate_top_left_coefficient"]
        and cex["span_dimension"] == 3
        and cex["span_equals_top_left_zero_subspace"]
        and nil["both_rank_one"]
        and nil["E00_trace"] == 1
        and nil["E01_trace"] == 0,
        "2x2 orthogonality lemma verified (F_2 sanity 3/3, 0 exceptions); rank-one spanning counterexample and nilpotent caveat certified.",
    ))

    box = results["box_lower_bound"]
    checks.append(_check(
        "box_lower_bound_unit_2",
        box["inside_support_terms_a_b_c_d_coeff"]
        == [[0, 0, 0, 0, 1], [1, 2, 3, 3, 1]]
        and box["matching"]
        and box["can_be_rescaled_to_unit_2"]
        and box["restricted_equals_unit_tensor_2"],
        "Coordinate box A={0,1},B={0,2},C=D={0,3} restricts T_pauli to <2>_4 exactly.",
    ))

    th = results["theorem"]
    comp = results["comparison"]
    checks.append(_check(
        "theorem_Q_T_pauli_equals_2",
        th["verdict"] == "proved"
        and th["exact_value"] == 2
        and th["upper_bound"]["proved"]
        and th["lower_bound"]["proved"]
        and comp["new_Q_T_pauli"] == 2
        and comp["strict_improvement_over_committed_interval"]
        and comp["compatible_with_committed_interval"]
        and comp["exact_cube_certificate_qtilde_above_3"]["strict_inequality"],
        "Upper bound 2 + certified lower bound 2 give Q(T_pauli)=2; strict improvement over committed [2,3].",
    ))

    audit = results["proposed_case_B_audit"]
    checks.append(_check(
        "proposed_case_B_audit",
        len(audit["valid_parts"]) >= 3
        and len(audit["gaps_and_caveats"]) >= 2
        and audit["verdict_on_sketch"]
        and cex["all_rank_one"]
        and nil["both_rank_one"],
        "Proposed Case-B sketch audited: valid reduction parts recorded, normalization and rank-one spanning gaps recorded, repair stated.",
    ))

    src = results["sources"]
    prim = src["primary"][0]
    ol = results["open_ledger"]
    checks.append(_check(
        "sources_and_open_ledger",
        prim["key"] == "CVZ1709"
        and prim["arxiv"] == "arXiv:1709.07851v3"
        and bool(prim["response_ids"])
        and "Section 1.1" in prim["used"]
        and len(prim["pdf_text_sha256"]) == 64
        and src["failed_fetches"][0]["status"] == "failed_dns"
        and len(ol["open_problems"]) >= 5
        and len(ol["residual_risks"]) >= 5,
        "CVZ v3 definitions with URL/version/theorem section/response ids/hash recorded; open ledger and risks nonempty.",
    ))

    return checks


def build_results():
    results = _build_unchecked_results()
    checks = build_checks(results)
    results["checks"] = checks
    results["summary"] = {
        "check_count": len(checks),
        "all_checks_passed": all(c["ok"] for c in checks),
        "failed_checks": [c["name"] for c in checks if not c["ok"]],
        "verdict": "proved",
        "result": "Q(T_pauli) = 2",
        "claim_count": 11,
    }
    return results
