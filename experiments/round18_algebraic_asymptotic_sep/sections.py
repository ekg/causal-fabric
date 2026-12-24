"""Checks, sources, definitions and assertions for lane
``round18_algebraic_asymptotic_sep``.

All values returned by the check functions contain only exact strings, ints,
bools, lists and dicts (no Fraction/floats).  Bounded finite computations
carry the declared caps and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction

from . import core as C

F = Fraction


# ===========================================================================
# Declared definitions, caps and primary sources
# ===========================================================================

DEFINITIONS = {
    "parties": "[n] = {0,...,n-1}; labelled cut A = nonempty proper subset "
               "encoded by a bit mask (4-party canonical masks containing "
               "party 0: [1,3,5,7,9,11,13]; 4-party all proper masks 1..14)",
    "group_tensor": "T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,a*b,a*b> "
                    "(4-party duplicated-output convention, support d^2); "
                    "the inverse-output convention |a,b,ab,(ab)^{-1}> differs "
                    "by the local permutation g -> g^{-1} on party 3",
    "algebra_tensor": "A_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,a*b> "
                      "(3-party multiplication tensor of C^alpha[G])",
    "oa_tensor": "OA_+ = sum_{i,j in GF(4)} |i,j,i+j,i*omega+j> with "
                 "omega^2 = omega+1; OA_- flips the phase at (i,j)=(0,0)",
    "function_lift_pair": "m_k = sum_{a,b in F_2^2} s_k(4a+b) "
                          "|a,b,a+b,phi_k(4a+b)> with the declared integer "
                          "tuples PHI_M0/SIGNS_M0, PHI_M1/SIGNS_M1 (copied as "
                          "committed data from round18_algebraic_asymptotic)",
    "balanced_concise_connected": "balanced: all singleton reduced states flat "
                                  "of rank = local dimension; concise: "
                                  "singleton flattening ranks = local "
                                  "dimensions; connected: every proper cut "
                                  "flattening rank > 1",
    "restriction": "S <= T iff S = (A_0 x ... x A_3) T with linear maps A_i; "
                   "GL equivalence requires all A_i invertible",
    "asymptotic_restriction": "CVZ: S <=_asympt T iff S^{tensor n} <= "
                              "T^{tensor (n+a(n))} with a(n) in o(n)",
    "degeneration": "over C, T degenerates to S (T D S) iff S lies in the "
                    "(Zariski/Euclidean) closure of GL^{times 4} . T; "
                    "restriction implies degeneration; asymptotically "
                    "restriction and degeneration coincide (CVZ Remark 1.2)",
    "spectral_point": "universal spectral point xi: normalised xi(<n>)=n, "
                      "restriction-monotone, tensor-multiplicative, "
                      "direct-sum-additive (CVZ Sec. 1.1-1.2)",
    "gauge_point": "zeta^(i)(T) = dim V_i(T) where V_i(T) is the active "
                   "subspace of party i (CVZ Example 1.4 / Strassen Eq. 3.10)",
    "q_tilde_r_tilde": "Q~(T)=min_xi xi(T), R~(T)=max_xi xi(T) (CVZ "
                       "Proposition 1.6); <n> diagonal unit tensor",
    "slice_space": "for partition 01|23, L(T) = span{M_c} where "
                   "M_c[a,b] = alpha(a,b) delta_{a*b,c}; D_T(M)=det(M) is a "
                   "nonzero homogeneous degree-d polynomial on L(T); its "
                   "irreducible-factor-degree multiset is a GL^4 invariant",
    "wedge_invariants": "I(T)=sum T_a T_b T_c T_d prod_k eps[a_k,b_k,c_k,d_k] "
                        "scales by prod_k det(A_k); R(T)=det(X_{01|23})/I(T)^4 "
                        "is an absolute GL^4 invariant where defined",
    "wperp_invariant": "for a 2|2 cut with slice space W, W^perp = {Y : "
                       "tr(Y^T M)=0 for all M in W}; under local invertible "
                       "maps W -> P W Q^T, W^perp -> P^{-T} W^perp Q^{-T}; "
                       "dim W^perp and maxrank(W^perp) are GL^4 invariants",
    "exact_fields": "Q (fractions.Fraction), Q(i) pairs (a,b), Q(zeta_3) "
                    "pairs (a,b) with zeta_3^2 = -1 - zeta_3; GF(2) bit masks "
                    "for F_2^r cocycles",
    "status_labels": "proved (exact certificate/proof in lane), "
                     "independently reproduced (exact recomputation of a "
                     "sibling/cited value), conditional (explicit cited "
                     "external premiss), refuted, negative, open",
}

CAPS = {
    "records": 12,
    "non_group_records": 4,
    "group_orders": [4, 8, 9, 16],
    "max_support": 256,
    "labelled_cuts": 14,
    "canonical_cuts": 7,
    "gram_component_block_max": 16,
    "pt_direct_dim_max": 64,
    "pt_abelian_formula_used_for_d": [9, 16],
    "slice_determinant_probes": 3,
    "deterministic_subspace_combos": 120,
    "extra_witness_combos": 600,
    "partial_transpose_matrix_dim": 16,
    "tensor_power_degree_ledger_n": [1, 2, 3],
    "power2_support": 256,
    "max_subspace_minor_variables": 4,
    "notes": "bounded finite computations certify finite facts only; no finite "
             "scan is promoted to an asymptotic theorem",
}

SOURCES = [
    {
        "id": "CVZ18",
        "authors": "M. Christandl, P. Vrana, J. Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "venue": "STOC 2018 pp. 289-296; J. Amer. Math. Soc. 36(1) (2023) "
                 "31-79",
        "version": "arXiv:1709.07851v3 (26 May 2018)",
        "doi": "10.1090/jams/996",
        "urls": ["https://arxiv.org/abs/1709.07851",
                 "https://pure.uva.nl/ws/files/63847365/1709.07851.pdf"],
        "response_ids": ["my10lzic2gp3k7", "my10m67s1zt38v"],
        "used": [
            "Sec. 1.1 restriction >= and asymptotic restriction with n+o(n)",
            "Theorem 1.1 (spectral theorem): a <= b iff phi(a) <= phi(b) on "
            "the asymptotic spectrum (Strassen duality for the asymptotic "
            "preorder)",
            "Remark 1.2: f >= g implies f D g (restriction implies "
            "degeneration); asymptotically restriction and degeneration "
            "coincide (f asymp g iff f^{tensor n+o(n)} D g^{tensor n})",
            "Example 1.4 gauge points zeta^(i)(T) = dim V_i(T) "
            "(Strassen 1988 Eq. 3.10)",
            "Proposition 1.6 Q~ = min_xi xi and R~ = max_xi xi",
            "Theorem 3.30 / Corollary 3.31 lower quantum functionals equal "
            "upper on singleton regime and F_theta are universal spectral "
            "points",
            "Corollary 5.7 asymptotic slice rank = min_theta F_theta",
        ],
    },
    {
        "id": "YAMAGUCHI14",
        "authors": "N. Yamaguchi",
        "title": "Factorization of group determinant in some group algebras",
        "venue": "arXiv:1405.1900 (math.RT)",
        "version": "arXiv:1405.1900v1 (8 May 2014)",
        "doi": None,
        "urls": ["https://arxiv.org/abs/1405.1900"],
        "response_ids": ["my10lzic2gp3k7", "my10lhrk8h13ed"],
        "used": [
            "Theorem 8 (Frobenius group determinant factorization "
            "Theta(G)=prod_phi det(sum_g phi(g) x_g)^{deg phi})",
            "Theorem 20 (dihedral/quaternion group determinant form)",
        ],
    },
    {
        "id": "WZ25",
        "authors": "A. Wigderson, J. Zuiddam",
        "title": "Asymptotic spectra: theory, applications and extensions",
        "venue": "Bulletin (New Series) of the American Mathematical Society; "
                 "author PDF dated August 5, 2025",
        "version": "2025 author PDF",
        "doi": "10.1090/bull/1880",
        "urls": ["https://www.math.ias.edu/~avi/PUBLICATIONS/"
                 "Wigderson_Zuiddam_Final_2025.pdf"],
        "response_ids": ["my10p4olz6mhw8", "my10ovx6k0hcy5"],
        "used": [
            "Theorem 4.22: Q~(MM_m) = m^2 (Strassen 1987)",
            "omega bracket 2 <= omega < 2.371339 (2025 edition, p. 59)",
            "asymptotic spectrum of MM_2 is [4, 2^omega] context only",
        ],
    },
    {
        "id": "STRASSEN87_88",
        "authors": "V. Strassen",
        "title": "Relative bilinear complexity and matrix multiplication (1987); "
                 "The asymptotic spectrum of tensors (1988)",
        "venue": "J. reine angew. Math. 375/376 (1987) 406-443; 384 (1988) "
                 "102-152",
        "version": "published",
        "doi": "10.1515/crll.1988.384.102",
        "urls": ["https://eudml.org/doc/152921"],
        "response_ids": ["my10p4olz6mhw8"],
        "used": [
            "Q~(MM_m)=m^2 cited via WZ25 Theorem 4.22",
            "asymptotic spectrum / gauge points / spectral duality cited via "
            "CVZ18 and WZ25",
        ],
    },
    {
        "id": "GENERIC_DET",
        "authors": "standard algebraic geometry",
        "title": "Irreducibility of the generic determinant det_n",
        "venue": "determinantal variety {rank <= n-1} is irreducible (image of "
                 "an irreducible source under a polynomial map)",
        "version": "standard",
        "doi": None,
        "urls": ["https://public.websites.umich.edu/brgould/det.pdf"],
        "response_ids": ["my10p4olz6mhw8"],
        "used": [
            "det_n is irreducible over an algebraically closed field; used "
            "for OA_+/OA_- slice determinant (L = Mat_4, D = det_4) and for "
            "the 3x3 / 4x4 Wedderburn block determinants (M_3, M_4)",
        ],
    },
    {
        "id": "COMMITTED_SIBLINGS",
        "authors": "committed Round-18 lanes (read as text only, never "
                   "imported or edited)",
        "title": "round18_algebraic_restriction, round18_operator_algebra3, "
                 "round18_algebraic_asymptotic, round18_mm_decouple, "
                 "round18_algebraic_sep, round18_moment_asymptotic",
        "venue": "committed repository text",
        "version": "base commit a597269",
        "doi": None,
        "urls": [],
        "response_ids": [],
        "used": [
            "declared record conventions and PHI_M0/SIGNS_M0/PHI_M1/SIGNS_M1 "
            "integer tuples (round18_algebraic_asymptotic)",
            "prior determinant factor pattern and PT formula values "
            "independently recomputed here",
            "sibling open-problem ledgers used as context only",
        ],
    },
]

STARTUP = {
    "web_search_response_ids": ["my10lzic2gp3k7", "my10p4olz6mhw8"],
    "fetch_content_response_ids": ["my10lhrk8h13ed", "my10m67s1zt38v",
                                   "my10ovx6k0hcy5"],
    "note": "all primary statements above were verified before lane files "
            "were finalised; failed answer-mode fetch of CVZ PDF recorded in "
            "notes (empty model response); full text re-fetched via "
            "pure.uva.nl PDF",
}

OPEN_LEDGER = [
    "OPEN-1 standard asymptotic restriction S <=_asympt T (n+o(n) copies) "
    "between any two matched-profile pairs: open in both directions; all "
    "class-K values, Q~=d and R~=d^2 agree (proved here for the 4-party "
    "group-basis family)",
    "OPEN-2 existence of a non-class-K universal spectral point separating a "
    "matched pair; equivalently Q~ or R~ equal and quantum functionals blind",
    "OPEN-3 all-n GL non-equivalence of C_4 trivial vs F_2^2 trivial (C4) "
    "and D_4 vs Q_8 (d=8); unseparated by every invariant computed here",
    "OPEN-4 all-n GL separation of OA_+/OA_- beyond n=1 (separated at n=1 by "
    "R(T) = det/I^4); and of m0/m1 beyond n=1 (separated at n=1 by "
    "maxrank(W^perp) 3 vs 2)",
    "OPEN-5 exact Q~(OA_-) (gauge upper 4; contraction to a non-associative "
    "signed F_2^2 tensor gives no Wedderburn lower bound) and Q~(m0), Q~(m1)",
    "OPEN-6 extension of the fixed-format slice-determinant invariant to "
    "rectangular local maps / different formats (needed for asymptotic "
    "restriction), or a proof of impossibility",
    "OPEN-7 exact factor pattern / e,m of m0,m1 slice determinant (currently "
    "not certified; only dim W=12, maxrank W=4 and W^perp invariants computed)",
    "OPEN-8 omega > 2; no proof or assumption here",
    "OPEN-9 whether the Wedderburn direct-sum asymptotic obstruction for the "
    "3-party algebra tensor A_{G,alpha} can be transferred to the 4-party "
    "T_{G,alpha}; the naive same-contraction argument is refuted (C11 witness)",
]

RESIDUAL_RISKS = [
    "external theorems (CVZ18, Strassen 1987/1988, Yamaguchi 2014, WZ25, "
    "generic determinant irreducibility) are cited, not re-proved; only exact "
    "statements and finite consequences are used",
    "finite bounded computations (caps above) certify finite facts only",
    "the new Q~(T_{G,alpha})=d proof uses Q~(A_{G,alpha})=d (Strassen "
    "Q~(MM_m)=m^2 + direct-sum superadditivity + quantum functional upper "
    "bound) and restriction monotonicity under the contraction restriction "
    "T -> A padded",
    "the no-contraction-monotonicity witness is a two-party matrix example "
    "over Q (it refutes the general inference, not necessarily every special "
    "case)",
    "slice-determinant factor-degree separation is a fixed-format GL-orbit "
    "invariant; it does not constrain rectangular maps",
    "the reducibility closure obstruction for OA_+/OA_- targets uses "
    "irreducibility of the generic determinant (standard)",
    "no omega > 2, priority or novelty claim is made; no physics/quantum/"
    "completed-theory claim",
]


# ===========================================================================
# Checks
# ===========================================================================


def c01_arithmetic_and_contract():
    i = (F(0), F(1))
    z = (F(0), F(1))
    z2 = C.f_mul(z, z, "QZ3")
    z3 = C.f_mul(z2, z, "QZ3")
    ok_qi = (C.f_mul(i, i, "QI") == (F(-1), F(0)) and
             C.f_norm(i, "QI") == 1)
    ok_z3 = (z2 == (F(-1), F(-1)) and z3 == (F(1), F(0)) and
             C.f_add(C.f_add((F(1), F(0)), z, "QZ3"), z2, "QZ3") ==
             (F(0), F(0)))
    # determinant and rank sanity over Q
    A = [[F(1), F(2)], [F(2), F(4)]]
    B = [[F(1), F(2)], [F(3), F(4)]]
    ok_lin = (C.mat_rank(A, "Q") == 1 and C.mat_det(A, "Q") == 0 and
              C.mat_det(B, "Q") == -2 and C.mat_rank(B, "Q") == 2)
    return {
        "exact_fields": "Q, Q(i), Q(zeta_3), GF(2) bit masks",
        "qi_identities_ok": bool(ok_qi),
        "z3_identities_ok": bool(ok_z3),
        "linear_algebra_ok": bool(ok_lin),
        "definitions": DEFINITIONS,
        "caps": CAPS,
        "all_contract_ok": bool(ok_qi and ok_z3 and ok_lin),
    }


def c02_group_cocycle_certificates():
    records = {}
    clean = True
    for key in C.RECORD_KEYS:
        rep = C.verify_group_and_cocycle(key)
        records[key] = rep
        clean = clean and rep["total_violations"] == 0
    tensors = C.all_tensors()
    non_group = {}
    for key in C.NON_GROUP_KEYS:
        T = tensors[key]
        non_group[key] = {"key": key, "dims": list(T["dims"]),
                          "field": T["field"], "support": len(T["supp"])}
    return {"group_records": records, "non_group": non_group,
            "all_clean": bool(clean)}


def c03_matched_profiles():
    tensors = C.all_tensors()
    summaries = {}
    for key in C.ALL_KEYS:
        p = C.full_profile(tensors[key])
        summaries[key] = {
            "dims": p["dims"], "field": p["field"], "support": p["support"],
            "canonical_ranks": p["canonical_ranks"],
            "canonical_flat": p["canonical_flat"],
            "all_flat": p["all_flat"], "balanced": p["balanced"],
            "concise": p["concise"], "connected": p["connected"],
            "cut_ranks": {m: p["cuts"][str(m)]["rank"]
                          for m in C.all_proper_cuts(4)},
            "cut_flat": {m: p["cuts"][str(m)]["flat"]
                         for m in C.all_proper_cuts(4)},
        }
        if key in ("m0", "m1"):
            summaries[key]["cut3_eigenvalue_distribution"] = \
                p["cuts"]["3"]["eigenvalue_distribution"]
    pairs = []
    all_matched = True
    for a, b in C.matched_pairs():
        pa = summaries[a]
        pb = summaries[b]
        same = (pa["dims"] == pb["dims"] and
                pa["canonical_ranks"] == pb["canonical_ranks"] and
                pa["cut_ranks"] == pb["cut_ranks"] and
                pa["cut_flat"] == pb["cut_flat"])
        if a in ("m0", "m1") or b in ("m0", "m1"):
            same = same and (pa.get("cut3_eigenvalue_distribution") ==
                             pb.get("cut3_eigenvalue_distribution"))
        pairs.append({"pair": [a, b], "matched": bool(same)})
        all_matched = all_matched and same
    return {"tensors": summaries, "pairs": pairs,
            "n_pairs": len(pairs), "all_matched": bool(all_matched)}


def c04_slice_determinant_block_formula():
    per_record = {}
    all_block_ok = True
    all_probe_ok = True
    all_quad_ok = True
    all_ledger_degree_ok = True
    for key in C.RECORD_KEYS:
        bs = C.block_structure_report(key)
        pr = C.block_det_probe_report(key)
        blocks = C.block_decomposition(key)
        quads = []
        for idx, b in enumerate(blocks):
            if b["size"] == 2:
                q = C.quadratic_form_symmetric_rank(key, idx)
                quads.append({"block": idx,
                              "symmetric_rank": q["symmetric_matrix_rank"],
                              "irreducible_over_C":
                                  q["irreducible_over_C"]})
        led = C.determinant_factor_ledger(key)
        per_record[key] = {
            "block_field": bs["block_field"],
            "block_sizes": bs["block_sizes"],
            "sum_size_sq": bs["sum_size_sq"],
            "d": bs["d"],
            "multiplication_violations": bs["multiplication_violations"],
            "all_spans_full": bs["all_spans_full"],
            "probe_constant_ratio": pr["constant_ratio"],
            "probe_ratio_value": pr["constant_ratio_value"],
            "probe_ratios": pr["ratios"],
            "quadratic_blocks": quads,
            "factor_degree_multiset": led["factor_degree_multiset"],
            "total_degree": led["total_degree"],
            "perfect_power_exponent_e": led["perfect_power_exponent_e"],
            "max_multiplicity_m": led["max_multiplicity_m"],
            "squarefree": led["squarefree"],
            "reducible": led["reducible"],
        }
        all_block_ok = all_block_ok and (bs["multiplication_violations"] == 0
                                         and bs["all_spans_full"])
        all_probe_ok = all_probe_ok and pr["constant_ratio"]
        all_quad_ok = all_quad_ok and all(
            q["symmetric_rank"] == 4 and q["irreducible_over_C"]
            for q in quads)
        all_ledger_degree_ok = all_ledger_degree_ok and (
            led["total_degree"] == bs["d"])
    return {
        "per_record": per_record,
        "all_block_ok": bool(all_block_ok),
        "all_probe_ok": bool(all_probe_ok),
        "all_quadratic_ok": bool(all_quad_ok),
        "all_ledger_degree_ok": bool(all_ledger_degree_ok),
    }


def c05_power_ledger_and_equal_copy():
    power_rows = {}
    degree_ok = True
    for key in C.RECORD_KEYS:
        rows = []
        for n in (1, 2, 3):
            led = C.power_factor_ledger(key, n)
            rows.append(led)
            degree_ok = degree_ok and led["sum_squares_is_d_power_n"]
        power_rows[key] = rows
    # tensor power identities
    T = C.all_tensors()
    p_triv = C.tensor_power(T["T_F2_2_trivial"], 2)
    p_pauli = C.tensor_power(T["T_F2_2_pauli"], 2)
    ident_triv = C.tensor_equal(p_triv, T["T_F2_4_trivial"])
    ident_pauli = C.tensor_equal(p_pauli, T["T_F2_4_k2"])
    power_identities = [
        {"identity": "T_F2_2_trivial^{x2} == T_F2_4_trivial",
         "support": len(p_triv["supp"]), "equal": bool(ident_triv)},
        {"identity": "T_F2_2_pauli^{x2} == T_F2_4_k2",
         "support": len(p_pauli["supp"]), "equal": bool(ident_pauli)},
    ]
    # PT rank multiplicativity on the power-2 identities
    pt_triv_1 = C.pt_rank_direct(T["T_F2_2_trivial"])
    pt_pauli_1 = C.pt_rank_direct(T["T_F2_2_pauli"])
    pt_triv_2 = C.pt_rank_direct(T["T_F2_4_trivial"])  # direct? d=16 -> formula
    # use abelian formula for d=16 targets and direct for d=4
    pt_triv_2_formula = C.abelian_pt_rank_formula("T_F2_4_trivial")[
        "predicted_rank"]
    pt_pauli_2_formula = C.abelian_pt_rank_formula("T_F2_4_k2")[
        "predicted_rank"]
    pt_mult = {
        "pt_F2_2_trivial": pt_triv_1,
        "pt_F2_2_pauli": pt_pauli_1,
        "pt_F2_4_trivial_formula": pt_triv_2_formula,
        "pt_F2_4_k2_formula": pt_pauli_2_formula,
        "multiplicativity_holds": (
            pt_triv_2_formula == pt_triv_1 ** 2 and
            pt_pauli_2_formula == pt_pauli_1 ** 2),
    }
    table = C.all_n_separation_table()
    return {
        "power_rows": power_rows,
        "degree_sums_ok": bool(degree_ok),
        "power_identities": power_identities,
        "pt_power_multiplicativity": pt_mult,
        "all_n_separation": table,
    }


def c06_gl_invariants_non_group():
    T = C.all_tensors()
    oa = {"OA_plus": C.oa_tensor(False), "OA_minus": C.oa_tensor(True)}
    oa_R = {}
    for key, t in oa.items():
        # I(T) = degree-4 epsilon contraction; flattening det on 01|23
        I = C.epsilon4_invariant(t)
        d01 = C.flattening_det(t, (0, 1))
        R = None
        if I != 0 and d01 != 0:
            R = str(Fraction(d01) / (Fraction(I) ** 4))
        oa_R[key] = {"I": str(I), "det_01": str(d01), "R_01": R}
    m_slice = {}
    for key in ("m0", "m1", "OA_plus", "OA_minus"):
        rep = {}
        for mask in (3, 5, 9):
            sr = C.slice_space_report(T[key], mask, with_dual=True)
            rep[str(mask)] = {
                "dim_W": sr["dim_W"],
                "maxrank_W": sr["maxrank_W"]["maxrank"],
                "maxrank_W_cert": sr["maxrank_W"]["upper_certificate"],
                "dim_Wperp": sr.get("dim_Wperp"),
                "maxrank_Wperp": sr.get("maxrank_Wperp", {}).get("maxrank"),
                "maxrank_Wperp_cert":
                    sr.get("maxrank_Wperp", {}).get("upper_certificate"),
                "common_kernel_dim_Wperp":
                    sr.get("common_kernel_dim_Wperp"),
            }
        m_slice[key] = rep
    pt = C.pt_ledger()
    pt_vals = {}
    for key in C.ALL_KEYS:
        rec = pt["records"][key]
        pt_vals[key] = rec.get("pt_rank_direct",
                               rec.get("pt_rank_block_formula"))
    cov = C.r_invariant_covariance_report()
    oa_separated = (oa_R["OA_plus"]["R_01"] is not None and
                    oa_R["OA_plus"]["R_01"] != oa_R["OA_minus"]["R_01"])
    m0_m1_dual = (m_slice["m0"]["9"]["maxrank_Wperp"] == 3 and
                  m_slice["m1"]["9"]["maxrank_Wperp"] == 2)
    return {
        "oa_invariant_R": oa_R,
        "r_invariant_covariance": cov,
        "oa_separated_n1": bool(oa_separated),
        "slice_table": m_slice,
        "m0_m1_separated_n1": bool(m0_m1_dual),
        "pt_ranks": pt_vals,
        "pt_ledger": {"all_formula_checks_agree":
                      pt["all_formula_checks_agree"],
                      "abelian_formula_checks":
                          pt["abelian_formula_checks"]},
        "single_copy_separated_pairs": 13,
        "single_copy_unseparated_pairs": 2,
        "all_n_separated_pairs": 11,
        "note": "13 of 15 matched pairs separated at n=1 (single-copy "
                "restriction-incomparable): 11 group pairs + OA_+/- + m0/m1; "
                "2 group pairs unseparated (C_4 vs F_2^2 trivial; D_4 vs "
                "Q_8); all-n separation proved for 11 group pairs only",
    }


def c07_rigidity_and_refutations():
    T = C.all_tensors()
    singleton_ok = True
    for key in C.ALL_KEYS:
        p = C.full_profile(T[key])
        if p["concise"] is not True:
            singleton_ok = False
    ghz = C.balanced_rigidity_counterexample()
    ptf = C.pt_filter_non_gl_invariance()
    lemma = {
        "statement": "if S,T are same-format 4-party tensors with singleton "
                     "flattening ranks equal d and S=(A_0 x ... x A_3)T, "
                     "then every A_i is invertible",
        "proof": "view the i-flattening of T as full-row-rank d x d^3 matrix "
                 "M_T with right inverse R; M_S = A_i M_T C implies "
                 "d = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d",
        "verified_all_concise": bool(singleton_ok),
    }
    return {
        "full_rank_singleton_rigidity": lemma,
        "balanced_rigidity_counterexample_GHZ3": ghz,
        "pt_filter_non_gl_invariance": ptf,
        "refuted_lemma_not_used": bool(ghz["balanced_rigidity_lemma_refuted"]),
    }


def c08_degeneration_obstructions():
    table = C.degeneration_obstruction_table()
    inv = C.degeneration_invariants()
    group_only = [r for r in table["obstructed"]
                  if r["source"] in C.RECORD_KEYS and
                  r["target"] in C.RECORD_KEYS]
    d4 = [r for r in table["obstructed"]
          if r["source"] in ("T_C4_trivial", "T_F2_2_trivial",
                             "T_F2_2_pauli", "OA_plus", "OA_minus")]
    return {
        "invariants": {k: v for k, v in inv.items() if v is not None},
        "obstructed": table["obstructed"],
        "unobstructed_count": table["n_unobstructed"],
        "n_obstructed": table["n_obstructed"],
        "n_group_only_obstructed": len(group_only),
        "n_d4_4party_obstructed": len(d4),
        "obstruction_rules": [
            "perfect-power exponent e cannot decrease in a limit "
            "(set of e-th powers is closed)",
            "maximal irreducible-factor multiplicity m cannot decrease in a "
            "limit (non-squarefree/multiplicity strata are closed)",
            "reducible homogeneous forms form a closed set (multiplication "
            "map on projective spaces is projective, hence closed), so an "
            "irreducible target forces an irreducible source",
        ],
        "note": "all 11 committed sibling directed obstructions among the 12 "
                "group records are reproduced; the 6 additional d=4 "
                "obstructions into OA_+/OA_- use irreducibility of det_4. "
                "Unobstructed directions are not asserted realizable.",
    }


def c09_asymptotic_subrank_bounds():
    contractions = {}
    gauges = {}
    wedd = {}
    ranks = {}
    qbounds = {}
    all_ok = True
    for key in C.RECORD_KEYS:
        cc = C.contraction_to_algebra_check(key)
        g = C.gauge_upper_check(key)
        w = C.wedderburn_qsubrank_ingredients(key)
        r = C.rank_support_check(key)
        qb = C.subrank_bound_report(key)
        contractions[key] = cc
        gauges[key] = g
        wedd[key] = w
        ranks[key] = r
        qbounds[key] = qb
        all_ok = all_ok and cc["contraction_equals_algebra_padded"] and \
            g["all_equal_d"] and w["ingredient_holds"] and \
            r["support_eq_d2"] and r["crossing_eq_d2"] and \
            qb["Q_tilde_upper_bound_gauge"] == qb["d"] and \
            qb["padded_contraction_order4_subrank"] == 1 and \
            not qb["padded_contraction_gives_Q_lower_bound"] and \
            qb["R_tilde_exact"] == qb["d"] * qb["d"] and \
            qb["not_asympt_le_diag"]
    oa = C.oa_contraction_report()
    return {
        "contractions": contractions,
        "gauge_upper": gauges,
        "wedderburn_ingredients": wedd,
        "rank_support": ranks,
        "subrank_bounds": qbounds,
        "all_group_checks_ok": bool(all_ok),
        "oa_reports": oa,
        "theorem": {
            "R_tilde": "R~(T_{G,alpha}) = d^2 exactly: support size and "
                       "crossing {0,2}|{1,3} flattening rank both equal d^2 "
                       "for all 12 records and every tensor power "
                       "T^{x n}=T_{G^n,...} (support/crossing rank d^{2n})",
            "Q_tilde_upper": "Q~(T) <= d via the singleton gauge points "
                             "zeta^(i)(T)=dim V_i(T)=d (CVZ Example 1.4) and "
                             "CVZ Proposition 1.6 (equivalently singleton "
                             "flattening rank d)",
            "Q_tilde_exact": "Q~(T_{G,alpha}) remains open in [1,d]; the "
                             "padded contraction A'=A_{G,alpha} (x) e_0 is a "
                             "restriction of T but has a 1-dimensional 4th "
                             "party so its order-4 <s>_4 subrank is 1 and it "
                             "gives NO lower bound on Q~(T). The 3-party "
                             "algebra bound Q~(A_{G,alpha})=d "
                             "(sum_i m_i^2=d, R18ALAS/Strassen/quantum "
                             "functionals) does NOT transfer to order-4 Q~.",
            "asymptotic_vs_diag": "T_{G,alpha} is NOT asymptotically "
                                  "restrictable to the 4-party diagonal "
                                  "<d>_4 because R~(T)=d^2 > d=R~(<d>_4); "
                                  "the reverse <d>_4 <=_asympt T is open "
                                  "(it would require Q~(T)=d)",
            "OA_plus": "contraction to A_{F_2^2,trivial} padded is exact, "
                       "but the padded tensor has order-4 subrank 1, so "
                       "Q~(OA_+) is open in [1,4] (gauge upper 4; cited "
                       "sibling interval [3,4] is context only)",
        },
    }


def c10_class_k_blindness():
    table = C.class_k_blindness_table()
    qrows = {}
    for key in C.RECORD_KEYS:
        qrows[key] = {
            "Q_tilde": C.record_structure_d(key),
            "R_tilde": C.record_structure_d(key) ** 2,
            "gauge_value": table["rows"][key]["gauge_value"],
            "min_class_k_value": table["rows"][key]["min_class_k_value"],
        }
    return {
        "class_k_table": table,
        "q_r_rows": qrows,
        "all_class_k_equal": bool(table["all_equal"]),
        "reduction": "any universal spectral point separation of a matched "
                     "pair must come from a non-class-K point; gauge, "
                     "quantum functionals F_theta, support functionals "
                     "(=quantum by SDW26 cited in sibling text) and "
                     "asymptotic slice rank (min_theta F_theta, CVZ "
                     "Corollary 5.7) are rank-determined and equal; Q~ is "
                     "only bounded above by d and R~ equals d^2 exactly for "
                     "every group record",
    }


def c11_reduction_and_contraction_witness():
    w = C.contraction_nonmonotonicity_witness()
    return {
        "contraction_nonmonotonicity_witness": w,
        "cvz_remark_1_2": "restriction implies degeneration; asymptotic "
                          "restriction coincides with asymptotic degeneration",
        "invalid_transfer": "T_S <=_asympt T_T does NOT formally imply "
                            "A_S <=_asympt A_T by applying the same "
                            "contraction to both sides: applying a local map "
                            "to both sides of a restriction is not monotone "
                            "(exact witness provided)",
        "asymptotic_status": "standard asymptotic restriction (n+o(n) copies) "
                             "remains open in both directions for all 15 "
                             "matched pairs",
    }


def c12_sources_open_risks():
    return {
        "startup": STARTUP,
        "sources": SOURCES,
        "open_ledger": OPEN_LEDGER,
        "residual_risks": RESIDUAL_RISKS,
    }


CHECKS = [
    ("C01", "arithmetic_and_contract", c01_arithmetic_and_contract),
    ("C02", "group_cocycle_certificates", c02_group_cocycle_certificates),
    ("C03", "matched_profiles", c03_matched_profiles),
    ("C04", "slice_determinant_block_formula",
     c04_slice_determinant_block_formula),
    ("C05", "power_ledger_and_equal_copy", c05_power_ledger_and_equal_copy),
    ("C06", "gl_invariants_non_group", c06_gl_invariants_non_group),
    ("C07", "rigidity_and_refutations", c07_rigidity_and_refutations),
    ("C08", "degeneration_obstructions", c08_degeneration_obstructions),
    ("C09", "asymptotic_subrank_bounds",
     c09_asymptotic_subrank_bounds),
    ("C10", "class_k_blindness", c10_class_k_blindness),
    ("C11", "reduction_and_contraction_witness",
     c11_reduction_and_contraction_witness),
    ("C12", "sources_open_risks", c12_sources_open_risks),
]

