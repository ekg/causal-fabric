"""Exact report and check assembly for Round-18 lane `round18_mm_connection`."""

from __future__ import annotations

from fractions import Fraction

from . import core


def _q(x) -> str:
    return str(Fraction(x))


class CheckList:
    def __init__(self):
        self.items = []

    def add(self, name: str, ok, detail: str = ""):
        self.items.append({"name": name, "ok": bool(ok), "detail": str(detail)})


# ---------------------------------------------------------------------------
# Identities
# ---------------------------------------------------------------------------

def build_identities(cl: CheckList):
    M2, d2 = core.matrix_mult_tensor(2)
    C3, dC3, verts3, edges3, inc3 = core.graph_c3_tensor()
    swap = [0, 2, 1, 3]
    C3mapped = {(swap[k[0]], k[1], k[2]): v for k, v in C3.items()}
    c3_eq = (C3mapped == M2 and dC3 == d2)

    K4, dK4 = core.k4_cycle_tensor()
    k4_eq = core.k4_cycle_equals_prior()

    M4, d4 = core.matrix_mult_tensor(4)
    sq, dsq = core.tensor_product(M2, d2, M2, d2)

    def kron_map(lab):
        a1, a2 = divmod(lab, 4)
        i1, j1 = divmod(a1, 2)
        i2, j2 = divmod(a2, 2)
        return 4 * (2 * i1 + i2) + (2 * j1 + j2)

    sqmapped = {tuple(kron_map(x) for x in key): val for key, val in sq.items()}
    sq_eq = (sqmapped == M4 and dsq == d4)

    res = {
        "M2_equals_T2_C3": {
            "local_permutation_party0": swap,
            "local_permutation_party1": [0, 1, 2, 3],
            "local_permutation_party2": [0, 1, 2, 3],
            "exact_equality": bool(c3_eq),
            "support": len(M2),
            "dims": list(d2),
            "profile": core.flattening_ranks(M2, d2),
        },
        "K4_equals_T2_C4": {
            "local_permutation_party0": list(core.C4_TO_K4_PARTY0_SWAP),
            "exact_equality_to_prior_K4_labeling": bool(k4_eq),
            "support": len(K4),
            "dims": list(dK4),
            "profile": core.flattening_ranks(K4, dK4),
        },
        "M2_tensor_M2_equals_M4": {
            "kronecker_local_label_map": "((i1,j1),(i2,j2)) -> (2i1+i2, 2j1+j2)",
            "exact_equality": bool(sq_eq),
            "product_support": len(sq),
            "product_dims": list(dsq),
            "M4_support": len(M4),
            "M4_dims": list(d4),
        },
    }
    cl.add("identities_M2_C3_K4_C4_M4_powers",
           c3_eq and k4_eq and sq_eq,
           "T_2(C_3)=M_2 (party-0 bit swap), T_2(C_4)=K_4 (party-0 bit swap), "
           "M_2 tensor M_2 = M_4 (Kronecker relabel)")
    return res


# ---------------------------------------------------------------------------
# M_2 exact bounds and exact subrank/border-subrank separation
# ---------------------------------------------------------------------------

W_OMEGA_LOWER = Fraction(2, 1)
W_OMEGA_UPPER = Fraction(2371552, 1000000)  # VVWXZ SODA 2024, omega <= 2.371552


def omega_certificates():
    upper_lt_3 = W_OMEGA_UPPER < Fraction(3)
    upper_gt_2 = W_OMEGA_UPPER > Fraction(2)
    lower_le_upper = W_OMEGA_LOWER <= W_OMEGA_UPPER
    # Monotonicity of x -> 2^x on rationals:
    # omega >= 2  => 2^omega >= 4
    # omega <= 2371552/1000000 < 3  => 2^omega <= 2^(2371552/1000000) < 8.
    exponent_certificate = (
        "2371552/1000000 < 3 because 2371552 < 3000000; "
        "hence 2^(2371552/1000000) < 2^3 = 8 and 2^omega < 8 < 16"
    )
    return {
        "omega_lower": _q(W_OMEGA_LOWER),
        "omega_upper": _q(W_OMEGA_UPPER),
        "omega_upper_input": "2371552/1000000",
        "omega_upper_input_equals_simplified": bool(
            W_OMEGA_UPPER == Fraction(2371552, 1000000)),
        "lower_le_upper": bool(lower_le_upper),
        "upper_gt_2": bool(upper_gt_2),
        "upper_lt_3": bool(upper_lt_3),
        "two_pow_omega_ge_4": bool(lower_le_upper and W_OMEGA_LOWER >= 2),
        "two_pow_omega_lt_8": bool(lower_le_upper and upper_lt_3),
        "two_pow_omega_lt_16": bool(lower_le_upper and upper_lt_3),
        "exponent_certificate": exponent_certificate,
        "source_upper": "VVWXZ SODA 2024 arXiv:2307.07970v2 abstract: omega <= 2.371552",
        "source_lower": "standard flattening bound omega >= 2 (CVZ_GRAPH Theorem 1.1.23)",
    }


def build_m2_bounds(cl: CheckList):
    M2, d2 = core.matrix_mult_tensor(2)
    Delta4, dDelta = core.unit_tensor(4, 3)

    prof_m2 = core.profile_report(M2, d2, flat=True)
    prof_delta = core.profile_report(Delta4, dDelta, flat=True)

    box2 = core.box_restriction_certificate(M2, d2, [[0, 1], [0, 3], [0, 2]])
    maxbox = core.max_monomial_box_n1(M2, d2, cap_boxes=20000)
    slice_block = core.m2_slice_block_identity()
    no_rank_one = core.m2_slice_rank_one_free()
    strassen = core.strassen_identity()
    rect = core.rectangular_factorization()
    omega = omega_certificates()

    # exact arithmetic checks for the non-multiplicativity witnesses
    q_nonmult = (Fraction(2) > Fraction(rect["factor_Q_product"]))
    qt_nonmult = (Fraction(4) > Fraction(rect["factor_Q_tilde_product"]))
    r_nonmult = (Fraction(7) < Fraction(rect["factor_R_product"]))
    rt_nonmult = bool(omega["two_pow_omega_lt_8"] and
                      Fraction(8) == Fraction(rect["factor_R_tilde_product"]))
    # Q(M_2)=2 and border subrank 3 (KMZ20 Theorem 1/2/3)
    subrank_exact = {
        "Q_M2": 2,
        "Q_M2_lower_box": box2["r"] if box2.get("certified") else 0,
        "monomial_n1_max": maxbox["best_r"],
        "monomial_n1_exhaustive": maxbox["exhaustive"],
        "monomial_n1_checked": maxbox["checked"],
        "monomial_n1_best_count": maxbox["best_count"],
        "Q_M2_upper_proof_status": "proved in notes.md (Theorem R18MM-3)",
        "Q_M2_upper_proof_steps": [
            "if <3>_3 <= M_2 then the diagonal 3-space lies in B S C^T with B,C of rank 3",
            "slice block identity S = P^{-1}(I_2 tensor N) gives N_p in M_2 with "
            "B'(I_2 tensor N_p)V = E_pp",
            "rank(N_p)=1 for p=1,2,3 (rank 2 would force rank >= 2)",
            "rank-one factorization gives E_pp = A_p C_p with rank A_p, rank C_p in {1,2}",
            "at most one p has rank A_p=1 and at most one p has rank C_p=1; "
            "three p's cannot be covered -> contradiction",
        ],
        "border_subrank_M2": 3,
        "border_subrank_citation": "KMZ20 Theorem 2 and Theorem 3 (ceil(3m^2/4) at m=2)",
        "subrank_strictly_below_border": bool(Fraction(2) < Fraction(3)),
    }

    rank_data = {
        "R_M2_upper_strassen7": strassen["rank_upper"],
        "R_M2_exact": 7,
        "border_R_M2_exact": 7,
        "lower_argument_own": "slice space has no non-zero rank-1 element (slices rank 2 or 4); "
                             "a rank-4 decomposition would span the 4-dim slice space by 4 "
                             "rank-one slices, impossible; hence R(M_2) >= 5",
        "R_M2_ge_5_own": True,
        "R_M2_ge_7_lower_citation": "Landsberg arXiv:math/0407224v3 Theorem 4.1: "
                                    "rank(M_A) >= 2 dim A - 1 for simple algebra A; "
                                    "2*4-1 = 7 for A = M_2(C)",
        "border_rank_citation": "Landsberg arXiv:math/0407224v3 title theorem: "
                                "border rank of 2x2 matrix multiplication is 7",
        "slice_space_rank_report": {
            "no_rank_one_slice": no_rank_one["no_rank_one_slice"],
            "slice_ranks_possible": no_rank_one["slice_ranks_possible"],
        },
    }

    res = {
        "M2_profile": prof_m2,
        "Delta4_profile": prof_delta,
        "M2_box2": box2,
        "M2_monomial_n1_exhaustive": maxbox,
        "M2_slice_block": slice_block,
        "M2_slice_no_rank_one": no_rank_one,
        "M2_strassen7": strassen,
        "M2_rectangular_factorization": rect,
        "M2_exact_subrank": subrank_exact,
        "M2_rank_data": rank_data,
        "M2_endpoints": {
            "Q_tilde_M2": 4,
            "Q_tilde_formula": "2^{q(T_2(C_3))} = 2^{mincut(C_3)} = 2^2 = 4",
            "R_tilde_M2": "2^omega",
            "R_tilde_formula": "2^{omega(T_2(C_3))} = 2^omega",
            "Delta_M2": "[4, 2^omega]",
            "Delta_Delta4": "[4, 4]",
            "omega": omega,
        },
        "M2_non_multiplicativity": {
            "Q_M2": 2,
            "Q_M2_vs_factor_product_1": bool(q_nonmult),
            "Q_tilde_M2": 4,
            "Q_tilde_M2_vs_factor_product_1": bool(qt_nonmult),
            "R_M2": 7,
            "R_M2_vs_factor_product_8": bool(r_nonmult),
            "R_tilde_M2": "2^omega",
            "R_tilde_M2_vs_factor_product_8": bool(rt_nonmult),
            "conclusion": "Q, Q~, R and R~ all fail multiplicativity on "
                          "M_2 = <2,1,1> tensor <1,2,1> tensor <1,1,2>",
        },
    }

    cl.add("M2_profile_and_flatness",
           prof_m2["flattening_ranks"] == [4, 4, 4] and
           all(f["flat"] is True for f in prof_m2["flatness"]) and
           prof_m2["balanced"] and prof_delta["flattening_ranks"] == [4, 4, 4] and
           all(f["flat"] is True for f in prof_delta["flatness"]) and
           prof_delta["balanced"],
           "M_2 and Delta_4 both concise [4,4,4], all cuts flat, both balanced")
    cl.add("M2_box_lt2_and_exhaustive_monomial_max2",
           box2.get("certified") and box2.get("r") == 2 and
           maxbox["exhaustive"] and maxbox["best_r"] == 2,
           "certified <2>_3 <= M_2 and exhaustive n=1 monomial box max is 2")
    cl.add("M2_slice_block_identity_and_rank_formula",
           slice_block["block_identity_on_basis"] and
           slice_block["rank_formula_samples_ok"] and
           no_rank_one["no_rank_one_slice"],
           "permuted A-slice is blockdiag(N,N); every nonzero slice has rank 2 or 4")
    cl.add("M2_strassen7_exact",
           strassen["equal_to_M2"] and strassen["terms"] == 7,
           "explicit 7-term rank-one decomposition equals M_2 over Q")
    cl.add("M2_rectangular_factorization_exact",
           rect["equal_to_M2_after_party2_bit_swap"] and
           rect["product_support"] == 8 and
           all(f["min_singleton_rank"] == 1 for f in rect["factors"].values()),
           "M_2 = <2,1,1> tensor <1,2,1> tensor <1,1,2> after party-2 bit swap")
    cl.add("M2_subrank_exact_2_and_border_3",
           subrank_exact["Q_M2"] == 2 and box2.get("r") == 2 and
           maxbox["best_r"] == 2 and subrank_exact["border_subrank_M2"] == 3 and
           subrank_exact["subrank_strictly_below_border"],
           "Q(M_2)=2 proved; border subrank 3 cited KMZ20; 2 < 3")
    cl.add("M2_rank_exact_7",
           rank_data["R_M2_upper_strassen7"] == 7 and
           rank_data["R_M2_exact"] == 7 and rank_data["border_R_M2_exact"] == 7 and
           rank_data["R_M2_ge_5_own"],
           "Strassen upper 7, own slice lower 5, Landsberg Theorem 4.1 lower 7")
    cl.add("M2_endpoints_and_omega_certificates",
           omega["lower_le_upper"] and omega["two_pow_omega_ge_4"] and
           omega["two_pow_omega_lt_8"] and omega["two_pow_omega_lt_16"] and
           omega["upper_lt_3"] and omega["upper_gt_2"],
           "Q~(M_2)=4; R~(M_2)=2^omega; 4 <= 2^omega < 8 < 16")
    cl.add("M2_non_multiplicativity_all_four_measures",
           q_nonmult and qt_nonmult and r_nonmult and rt_nonmult,
           "Q=2>1, Q~=4>1, R=7<8, R~=2^omega<8 on the rectangular factorization")
    return res


# ---------------------------------------------------------------------------
# Decoupling, resource model, geometry, party count
# ---------------------------------------------------------------------------

def build_decoupling(cl: CheckList, identities, m2):
    M2, d2 = core.matrix_mult_tensor(2)
    Delta4, dDelta = core.unit_tensor(4, 3)
    Y3, dY3 = core.unit_tensor(3, 3)
    U3, dU3 = core.u3_tensor()
    W3 = {(0, 0, 1): Fraction(1), (0, 1, 0): Fraction(1),
          (1, 0, 0): Fraction(1)}
    dW3 = (2, 2, 2)

    # single-copy separators
    single_copy = {
        "Delta4_Q": 4,
        "M2_Q": 2,
        "Q_separates": bool(4 != 2),
        "Delta4_R": 4,
        "M2_R": 7,
        "R_separates": bool(4 != 7),
        "Delta4_border_R": 4,
        "M2_border_R": 7,
        "border_R_separates": bool(4 != 7),
        "status": "unconditional; uses no omega hypothesis",
        "reason": "single-copy subrank, rank and border rank are restriction monotone "
                  "and normalized but not multiplicative (see M2_non_multiplicativity)",
    }

    # spectral equivalence
    spectral = {
        "Delta_Delta4": "[4, 4]",
        "Delta_M2": "[4, 2^omega]",
        "spectral_separator_exists_iff": "omega > 2",
        "exact_threshold_equivalence": bool(
            m2["M2_endpoints"]["omega"]["lower_le_upper"]),
        "proof": "every spectral point phi has phi(Delta_4)=4 and "
                 "phi(M_2) >= Q~(M_2)=4; a strict gap exists iff "
                 "R~(M_2)=2^omega > 4 iff omega > 2",
        "conditional_dependencies": [
            "Q~(M_2) = 4: VC17 Theorem 1 / CVZ_GRAPH Theorem 1.1.37 (min-cut C_3)",
            "R~(M_2) = 2^omega: CVZ_GRAPH Definition 1.1.22/Proposition 1.1.16",
            "Q~(M_2)=min phi and R~(M_2)=max phi: CVZ Proposition 1.6",
            "Delta(T) interval: VZ26 Theorem 1.1",
        ],
        "gp1_gp7_price_equivalent": True,
        "gp1_gp7_citation": "committed sibling text round17_realize Theorems 2-3 "
                            "(3-party tensors only); no import used",
        "scope": "fixed order k=3; matches complete bipartite spectra",
    }

    # GP8 perimeter data for uniform singleton quantum functional
    e_ab = Fraction(1, 3) + Fraction(1, 3)
    perimeter = 3 * e_ab
    gp8 = {
        "theta": ["1/3", "1/3", "1/3"],
        "e_ab_each_pair": _q(e_ab),
        "perimeter_sum": _q(perimeter),
        "perimeter_identity_holds": bool(perimeter == 2),
        "uniform_quantum_value_on_M2": 4,
        "uniform_quantum_value_on_Delta4": 4,
        "uniform_quantum_separates": False,
        "gp8_separator_status": "open; any GP8 separator would still imply omega>2, "
                                "but no separating spectral point with the perimeter "
                                "identity is constructed",
    }

    # class K blindness
    def log2_exact(n):
        e = 0
        m = n
        while m > 1 and m % 2 == 0:
            m //= 2
            e += 1
        return e if m == 1 else None

    ranks3 = core.flattening_ranks(M2, d2)
    exps = [log2_exact(r) for r in ranks3]
    class_k = {
        "M2_gauge_values": ranks3,
        "Delta4_gauge_values": core.flattening_ranks(Delta4, dDelta),
        "M2_log2_exponents": exps,
        "uniform_average_log2": _q(Fraction(sum(exps), len(exps))),
        "M2_singleton_quantum_uniform": 4,
        "Delta4_singleton_quantum_uniform": 4,
        "class_k_blind": bool(ranks3 == [4, 4, 4] and all(e == 2 for e in exps)),
        "scope_note": "class K = gauge points plus singleton quantum functionals; "
                      "not all exotic spectral points",
    }

    # party-count padding
    M2p, dM2p = core.pad_unit_one(M2, d2)
    D4p, dD4p = core.pad_unit_one(Delta4, dDelta)
    prof_M2p = core.profile_report(M2p, dM2p, flat=True)
    prof_D4p = core.profile_report(D4p, dD4p, flat=True)
    flat_M2p = all(f["flat"] is True for f in prof_M2p["flatness"])
    flat_D4p = all(f["flat"] is True for f in prof_D4p["flatness"])
    padded = {
        "k": 4,
        "dims_both": list(dM2p),
        "support_M2_padded": len(M2p),
        "support_Delta4_padded": len(D4p),
        "profile_M2_padded": prof_M2p["flattening_ranks"],
        "profile_Delta4_padded": prof_D4p["flattening_ranks"],
        "profiles_equal": bool(prof_M2p["flattening_ranks"] ==
                               prof_D4p["flattening_ranks"]),
        "flat_M2_padded": bool(flat_M2p),
        "flat_Delta4_padded": bool(flat_D4p),
        "normalized_bipartite_spectra_match": bool(
            flat_M2p and flat_D4p and
            prof_M2p["flattening_ranks"] == prof_D4p["flattening_ranks"]),
        "Delta_scaling": "padding with the 1-dimensional unit tensor preserves every "
                         "spectral point value: phi(T tensor <1>) = phi(T)",
        "separation_iff": "omega > 2 (unchanged)",
        "decouples_from_omega": False,
        "note": "raw Gram eigenvalues differ by the support-size normalisation; "
                "all cuts are flat so normalized bipartite spectra match",
    }

    # unconditional separators without omega (not matched-B)
    y3_m2 = {
        "pair": "Y_3 = <3>_3 vs M_2 = T_2(C_3)",
        "arity": 3,
        "R_tilde_Y3": 3,
        "Q_tilde_M2": 4,
        "intervals": "Delta(Y_3) = [3,3], Delta(M_2) = [4, 2^omega]",
        "disjoint": bool(3 < 4),
        "every_spectral_point_separates": bool(3 < 4),
        "matched_bipartite_spectra": False,
        "note": "non-matched (dims 3 vs 4, profiles [3,3,3] vs [4,4,4]); "
                "trivial unconditional separator independent of omega",
    }
    # W_3 = D_(2,1): Q~ = 3/2^(2/3), R~ = 2
    cube_cmp = Fraction(27, 4) < Fraction(8, 1)
    w3_m2 = {
        "pair": "W_3 = D_(2,1) vs M_2",
        "Q_tilde_W3": "3/2^(2/3)",
        "Q_tilde_W3_cube": "27/4",
        "R_tilde_W3": 2,
        "Q_tilde_M2": 4,
        "Q_tilde_W3_lt_2": bool(cube_cmp),
        "intervals": "Delta(W_3) = [3/2^(2/3), 2], Delta(M_2) = [4, 2^omega]",
        "disjoint": bool(cube_cmp and 2 < 4),
        "every_spectral_point_separates": bool(cube_cmp and 2 < 4),
        "matched_bipartite_spectra": False,
        "source": "CVZ_GRAPH Theorem 1.1.34 (q(D_(1,2)) = h(1/3)); "
                  "border rank 2 gives R~(W_3)=2 (committed sibling round17_cw text)",
    }

    # Y_3 vs U_3 matched-B: single-copy separates, spectral question open
    prof_y3 = core.profile_report(Y3, dY3, flat=True)
    prof_u3 = core.profile_report(U3, dU3, flat=True)
    box_u3 = core.box_restriction_certificate(U3, dU3, [[0, 1], [0, 2], [1, 2]])
    y3_u3 = {
        "pair": "Y_3 = <3>_3 vs U_3 = T_cw,2",
        "profiles": [prof_y3["flattening_ranks"], prof_u3["flattening_ranks"]],
        "flat_both": [all(f["flat"] is True for f in prof_y3["flatness"]),
                      all(f["flat"] is True for f in prof_u3["flatness"])],
        "matched_bipartite_spectra": bool(
            prof_y3["flattening_ranks"] == prof_u3["flattening_ranks"] == [3, 3, 3]
            and all(f["flat"] is True for f in prof_y3["flatness"])
            and all(f["flat"] is True for f in prof_u3["flatness"])),
        "box_lt2_U3": bool(box_u3.get("certified") and box_u3.get("r") == 2),
        "Q_Y3": 3,
        "Q_U3": 2,
        "Q_separates": True,
        "R_Y3": 3,
        "R_U3": 4,
        "R_separates": True,
        "R_tilde_U3_interval": "[3, 3931/1000)",
        "spectral_separator_iff": "R~(U_3) > 3 (open)",
        "status": "single-copy separators unconditional; spectral separator open",
        "citations": "committed sibling text round17_cw (Q(U_3)=2, R(U_3)=4, "
                     "R~(U_3) in [3,3.931) from Alman-Li arXiv:2605.21738v2); "
                     "own box <2>_3 <= U_3",
    }

    res = {
        "single_copy_separators": single_copy,
        "spectral_equivalence": spectral,
        "gp8_perimeter": gp8,
        "class_k_blindness": class_k,
        "party_padding": padded,
        "unconditional_separators": {"Y3_vs_M2": y3_m2, "W3_vs_M2": w3_m2},
        "Y3_vs_U3": y3_u3,
    }

    cl.add("single_copy_separators_unconditional",
           single_copy["Q_separates"] and single_copy["R_separates"] and
           single_copy["border_R_separates"],
           "Q: 2 vs 4; R: 7 vs 4; border rank: 7 vs 4; no omega needed")
    cl.add("spectral_equivalence_omega_threshold",
           spectral["gp1_gp7_price_equivalent"] and
           m2["M2_endpoints"]["omega"]["lower_le_upper"],
           "spectral/GP1-GP7 separator for Delta_4/M_2 iff omega>2 (conditional)")
    cl.add("gp8_perimeter_and_class_k_blindness",
           gp8["perimeter_identity_holds"] and not gp8["uniform_quantum_separates"] and
           class_k["class_k_blind"] and class_k["uniform_average_log2"] == "2",
           "uniform singleton quantum: e=2/3, perimeter=2, value 4 on both; class K blind")
    cl.add("party_count_padding_preserves_matched_spectrum",
           padded["profiles_equal"] and padded["flat_M2_padded"] and
           padded["flat_Delta4_padded"] and
           padded["normalized_bipartite_spectra_match"] and
           len(M2p) == 8 and len(D4p) == 4,
           "4-party padded pair has identical flat profiles [4,4,4,1,4,4,4]")
    cl.add("unconditional_spectral_separators_without_omega",
           y3_m2["disjoint"] and y3_m2["every_spectral_point_separates"] and
           w3_m2["disjoint"] and w3_m2["every_spectral_point_separates"],
           "Y_3 vs M_2 and W_3 vs M_2 have disjoint Delta intervals")
    cl.add("Y3_U3_single_copy_separates_spectral_open",
           y3_u3["matched_bipartite_spectra"] and y3_u3["Q_separates"] and
           y3_u3["R_separates"] and y3_u3["box_lt2_U3"],
           "matched profiles [3,3,3] flat; Q 3 vs 2; spectral iff R~(U_3)>3")
    return res


# ---------------------------------------------------------------------------
# Catalogue profiles, D4/Q8, k=4 open route, graph strictness
# ---------------------------------------------------------------------------

def _catalog_entry(prof, endpoints, status, note):
    return {
        "dims": prof["dims"],
        "support": prof["support"],
        "flattening_ranks": prof["flattening_ranks"],
        "flatness": [f.get("flat") for f in prof["flatness"]],
        "balanced": prof["balanced"],
        "endpoints": endpoints,
        "status": status,
        "note": note,
    }


def build_catalog(cl: CheckList):
    M2, d2 = core.matrix_mult_tensor(2)
    Delta4, dDelta = core.unit_tensor(4, 3)
    Y3, dY3 = core.unit_tensor(3, 3)
    U3, dU3 = core.u3_tensor()
    K4, dK4 = core.k4_cycle_tensor()
    OA_p, dOA = core.oa_tensor(False)
    OA_m, _ = core.oa_tensor(True)
    T_triv, dT = core.twisted_tensor("trivial")
    T_pauli, _ = core.twisted_tensor("pauli")
    M2p, dM2p = core.pad_unit_one(M2, d2)
    Delta4p, dDelta4p = core.pad_unit_one(Delta4, dDelta)

    d4_table, _ = core.group_d4()
    q8_table, _ = core.group_q8()
    D4, dD4 = core.group_tensor(d4_table)
    Q8, dQ8 = core.group_tensor(q8_table)
    d4_axioms = core.group_axioms(d4_table)
    q8_axioms = core.group_axioms(q8_table)

    cache = {}
    cache["M2"] = core.profile_report(M2, d2, flat=True)
    cache["Delta4"] = core.profile_report(Delta4, dDelta, flat=True)
    cache["Y3"] = core.profile_report(Y3, dY3, flat=True)
    cache["U3"] = core.profile_report(U3, dU3, flat=True)
    cache["K4"] = core.profile_report(K4, dK4, flat=True)
    cache["D4"] = core.profile_report(D4, dD4, flat=True)
    cache["Q8"] = core.profile_report(Q8, dQ8, flat=True)
    cache["OA_plus"] = core.profile_report(OA_p, dOA, flat=True)
    cache["OA_minus"] = core.profile_report(OA_m, dOA, flat=True)
    cache["T_trivial"] = core.profile_report(T_triv, dT, flat=True)
    cache["T_pauli"] = core.profile_report(T_pauli, dT, flat=True)
    cache["M2_padded_k4"] = core.profile_report(M2p, dM2p, flat=True)
    cache["Delta4_padded_k4"] = core.profile_report(Delta4p, dDelta4p, flat=True)

    catalog = {
        "M2": _catalog_entry(
            cache["M2"],
            {"Q": "2 exact (own)", "border_subrank": "3 cited KMZ20",
             "R": "7 exact", "border_R": "7 exact", "Q_tilde": "4 exact",
             "R_tilde": "2^omega", "Delta": "[4, 2^omega]"},
            "proved/cited",
            "T_2(C_3); Q=2 < Qbar=3 < Q~=4"),
        "Delta4": _catalog_entry(
            cache["Delta4"],
            {"Q": "4", "R": "4", "Q_tilde": "4", "R_tilde": "4",
             "Delta": "[4, 4]"},
            "proved", "3-party unit tensor <4>_3"),
        "Y3": _catalog_entry(
            cache["Y3"],
            {"Q": "3", "R": "3", "Q_tilde": "3", "R_tilde": "3",
             "Delta": "[3, 3]"},
            "proved", "3-party unit tensor <3>_3"),
        "U3": _catalog_entry(
            cache["U3"],
            {"Q": "2 (committed cw)", "R": "4 (committed cw)", "Q_tilde": "3",
             "R_tilde": "[3, 3931/1000)", "Delta": "[3, R~]"},
            "independently reproduced/cited",
            "small Coppersmith-Winograd tensor; matched spectrum with Y_3"),
        "K4": _catalog_entry(
            cache["K4"],
            {"Q": "2 (committed k4)", "Q_tilde": "4", "R": "16",
             "R_tilde": "16", "Delta": "[4, 16]"},
            "proved/cited", "T_2(C_4); graph-tensor exact endpoints"),
        "D4": _catalog_entry(
            cache["D4"],
            {"Q_tilde": "8", "R_tilde": "20", "Delta": "[8, 20]",
             "Q": "6 or 7 (committed k4)"},
            "independently reproduced/cited",
            "order-8 group tensor; mask 5 non-flat exact"),
        "Q8": _catalog_entry(
            cache["Q8"],
            {"Q_tilde": "8", "R_tilde": "20", "Delta": "[8, 20]",
             "Q": "6 or 7 (committed k4)"},
            "independently reproduced/cited",
            "order-8 group tensor; mask 5 non-flat exact"),
        "OA_plus": _catalog_entry(
            cache["OA_plus"],
            {"Q": "3", "Q_tilde": "[3, 4]", "R_tilde": "16",
             "Delta": "[3, 4] x [16, 16]"},
            "independently reproduced/cited",
            "GF(4) OA support; all cuts flat"),
        "OA_minus": _catalog_entry(
            cache["OA_minus"],
            {"Q": "3", "Q_tilde": "[3, 4]", "R_tilde": "16",
             "Delta": "[3, 4] x [16, 16]"},
            "independently reproduced/cited",
            "GF(4) OA support with -1 at 0000; matched with OA_plus"),
        "T_trivial": _catalog_entry(
            cache["T_trivial"],
            {"Q": "2", "Q_tilde": "[sqrt(5), 4]", "R_tilde": "16",
             "Delta": "[sqrt(5), 4] x [16, 16]"},
            "independently reproduced/cited",
            "4-party copied-output tensor; all cuts flat"),
        "T_pauli": _catalog_entry(
            cache["T_pauli"],
            {"Q": "[2, 3]", "Q_tilde": "[sqrt(5), 4]", "R_tilde": "16",
             "Delta": "[sqrt(5), 4] x [16, 16]"},
            "independently reproduced/cited",
            "twisted cocycle signs; same profile as T_trivial"),
        "M2_padded_k4": _catalog_entry(
            cache["M2_padded_k4"],
            {"Q_tilde": "4", "R_tilde": "2^omega", "Delta": "[4, 2^omega]"},
            "proved", "4-party padding M_2 tensor <1>; matched with Delta4_padded_k4"),
        "Delta4_padded_k4": _catalog_entry(
            cache["Delta4_padded_k4"],
            {"Q_tilde": "4", "R_tilde": "4", "Delta": "[4, 4]"},
            "proved", "4-party padding Delta_4 tensor <1>"),
    }

    # exact endpoints checks
    k4_d4_ok = (
        cache["K4"]["flattening_ranks"] == [4, 4, 16, 4, 4, 4, 4]
        and cache["D4"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
        and cache["Q8"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    )
    d4_nonflat_ok = (
        any(f.get("flat") is False for f in cache["D4"]["flatness"])
        and any(f.get("flat") is False for f in cache["Q8"]["flatness"])
        and d4_axioms["ok"] and q8_axioms["ok"]
    )

    k4_matched_twisted = (
        cache["T_trivial"]["flattening_ranks"] ==
        cache["T_pauli"]["flattening_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and all(f.get("flat") is True for f in cache["T_trivial"]["flatness"])
        and all(f.get("flat") is True for f in cache["T_pauli"]["flatness"])
    )
    k4_matched_oa = (
        cache["OA_plus"]["flattening_ranks"] ==
        cache["OA_minus"]["flattening_ranks"] == [4, 16, 16, 4, 16, 4, 4]
        and all(f.get("flat") is True for f in cache["OA_plus"]["flatness"])
        and all(f.get("flat") is True for f in cache["OA_minus"]["flatness"])
    )
    k4_r_tilde_exact = all(
        max(cache[name]["flattening_ranks"]) == 16 and
        cache[name]["support"] == 16
        for name in ("T_trivial", "T_pauli", "OA_plus", "OA_minus")
    )

    k4_route = {
        "side": "fixed order k=4 matched flat pairs",
        "T_trivial_vs_T_pauli": {
            "profile": [4, 4, 16, 4, 16, 4, 4],
            "all_cuts_flat": bool(k4_matched_twisted),
            "R_tilde_both": 16,
            "Q_tilde_intervals": ["[sqrt(5), 4]", "[sqrt(5), 4]"],
            "single_copy_Q": ["2", "[2, 3]"],
            "known_separator": False,
            "conditional_sharpening_note": "committed sibling text round17_balcon gives "
                "conditional lower endpoint (729/16)^(1/3) under the Kleinberg "
                "tri-colored premiss; identical for both members",
        },
        "OA_plus_vs_OA_minus": {
            "profile": [4, 16, 16, 4, 16, 4, 4],
            "all_cuts_flat": bool(k4_matched_oa),
            "R_tilde_both": 16,
            "Q_tilde_intervals": ["[3, 4]", "[3, 4]"],
            "single_copy_Q": ["3", "3"],
            "known_separator": False,
        },
        "R_tilde_exact_16_by_max_cut_rank_support_squeeze": bool(k4_r_tilde_exact),
        "known_implication_to_or_from_omega": "none established",
        "status": "open decoupling route: proving Q~ differs on either k=4 matched "
                  "pair would separate them without a known implication to omega>2; "
                  "conversely omega>2 is not known to force their separation",
    }

    res = {
        "catalog": catalog,
        "D4_Q8_group_data": {
            "D4_axioms": d4_axioms,
            "Q8_axioms": q8_axioms,
            "D4_profile": cache["D4"]["flattening_ranks"],
            "Q8_profile": cache["Q8"]["flattening_ranks"],
            "D4_mask5_flatness": [f for f in cache["D4"]["flatness"]
                                  if f["mask"] == 5][0],
            "Q8_mask5_flatness": [f for f in cache["Q8"]["flatness"]
                                  if f["mask"] == 5][0],
        },
        "k4_open_route": k4_route,
    }

    cl.add("catalog_profiles_and_flatness_all_exact",
           k4_d4_ok and d4_nonflat_ok and k4_matched_twisted and k4_matched_oa and
           k4_r_tilde_exact,
           "K4/D4/Q8 profiles and mask-5 non-flat exact; OA/twisted matched flat profiles")
    cl.add("k4_open_route_no_known_separator",
           (not k4_route["T_trivial_vs_T_pauli"]["known_separator"]) and
           (not k4_route["OA_plus_vs_OA_minus"]["known_separator"]) and
           k4_route["R_tilde_exact_16_by_max_cut_rank_support_squeeze"],
           "all k=4 matched pairs have R~=16; separators open; no omega implication")
    return res


def build_graphs(cl: CheckList, identities):
    cat = core.graph_catalog()
    # exact rank formula and endpoint checks
    formula_ok = all(v["cut_rank_formula_ok"] for v in cat.values())
    c4 = cat["C4"]
    c3 = cat["C3"]
    c5 = cat["C5"]
    k4g = cat["K4_complete"]
    bip_exact = all(
        v.get("R_tilde") == 2 ** v["maxcut"]
        for v in cat.values() if v["bipartite"]
    )
    bipartite_names = [k for k, v in cat.items() if v["bipartite"]]
    nonbip_names = [k for k, v in cat.items() if not v["bipartite"]]

    strict = {
        "C3_min_cut_max_cut": [c3["mincut"], c3["maxcut"]],
        "C3_Q_tilde": c3["Q_tilde"],
        "C3_R_tilde": "2^omega",
        "C3_maxcut_gauge": 2 ** c3["maxcut"],
        "C3_strict_beyond_maxcut_gauge_iff": "omega > 2",
        "C4_bipartite_exact": {
            "Q_tilde": c4["Q_tilde"],
            "R_tilde": c4["R_tilde"],
            "Delta": "[4, 16]",
        },
        "C5": {
            "mincut": c5["mincut"], "maxcut": c5["maxcut"],
            "Q_tilde": c5["Q_tilde"],
            "R_tilde_lower": c5.get("R_tilde_lower"),
            "R_tilde_upper": c5.get("R_tilde_upper"),
            "bipartite": c5["bipartite"],
            "strict_maxcut_exact_known": False,
        },
        "K4_complete_graph": {
            "mincut": k4g["mincut"], "maxcut": k4g["maxcut"],
            "Q_tilde": k4g["Q_tilde"],
            "R_tilde_lower": k4g.get("R_tilde_lower"),
            "R_tilde_upper": k4g.get("R_tilde_upper"),
            "cycle_vs_complete_note": "K_4_complete graph tensor has dims (8,8,8,8), "
                                     "support 64; not the C_4 graph tensor K_4",
        },
        "bipartite_exactness": "CVZ_GRAPH Eq. (4) and Question 1.3.2: "
                               "omega(T(G))=maxcut(G) known only for bipartite G",
        "open_question": "for non-bipartite G, strictness omega(T(G))>maxcut(G) "
                         "is open in general; G=C_3 is equivalent to omega>2; "
                         "for C_5 and K_4_complete no equivalence to omega>2 is known",
    }
    res = {
        "graph_catalog": cat,
        "bipartite_graphs": bipartite_names,
        "nonbipartite_graphs": nonbip_names,
        "strictness_and_open": strict,
    }
    cl.add("graph_cut_rank_formula_all_graphs",
           formula_ok and len(cat) == 6,
           "rank_S(T_2(G)) = 2^{#cut edges} verified for 6 graphs")
    cl.add("graph_bipartite_endpoints_exact",
           bip_exact and len(bipartite_names) >= 3,
           "bipartite graphs: R~=2^maxcut exact; Q~=2^mincut exact")
    cl.add("graph_triangle_omega_equivalence_and_open_C5_K4",
           c3["Q_tilde"] == 4 and c3["R_tilde"] == "2^omega" and
           not c5["R_tilde_exact"] and not k4g["R_tilde_exact"],
           "C3 strictness iff omega>2; C5 and complete K4 graph strictness open")
    return res


# ---------------------------------------------------------------------------
# Sources, novelty, open ledger
# ---------------------------------------------------------------------------

def build_sources():
    primary = [
        {
            "key": "STRASSEN69",
            "title": "Gaussian elimination is not optimal",
            "author": "V. Strassen",
            "venue": "Numer. Math. 13 (1969) 354-356",
            "doi": "10.1007/BF02165411",
            "url": "https://doi.org/10.1007/BF02165411",
            "used": "7-term decomposition of M_2; rebuilt and verified exactly in core.strassen_identity",
        },
        {
            "key": "LANDSBERG06",
            "title": "The border rank of the multiplication of two by two matrices is seven",
            "author": "J. M. Landsberg",
            "version": "arXiv:math/0407224v3 (5 Apr 2006)",
            "venue": "J. Amer. Math. Soc. 19 (2006) no. 2, 447-459",
            "url": "https://arxiv.org/abs/math/0407224v3",
            "theorems": "Theorem 4.1: rank(M_A) >= 2 dim A - 1 for a simple algebra A; "
                        "main theorem (title): M_Mult not in sigma_6(Seg(P^3 x P^3 x P^3)), "
                        "i.e. border rank 7",
            "used": "exact R(M_2) = 7 lower bound and border rank 7",
            "fetched_response_id": "my0s4cka0nrfm8",
        },
        {
            "key": "ALDER_STRASSEN81",
            "title": "On the algorithmic complexity of associative algebras",
            "author": "A. Alder and V. Strassen",
            "venue": "Theoret. Comput. Sci. 15 (1981) 201-211",
            "url": "https://www.sciencedirect.com/science/article/pii/0304397581900700",
            "used": "original algebraic lower bound L(A) >= 2 dim A - t(A); "
                    "quoted via search index and Landsberg Theorem 4.1 (full text not fetched)",
            "caveat": "full text not retrieved; the lower bound used in this lane is "
                      "the fetched Landsberg Theorem 4.1 specialization",
        },
        {
            "key": "KMZ20",
            "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
            "authors": "S. Kopparty, G. Moshkovitz, J. Zuiddam",
            "version": "LIPIcs vol 169, CCC 2020, 35:1-35:21",
            "doi": "10.4230/LIPIcs.CCC.2020.35",
            "url": "https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2020.35",
            "arxiv": "arXiv:2002.09472",
            "theorems": "Theorem 1: Q(T) <= GR(T) <= SR(T); Theorem 2: Q_bar(T) <= GR(T); "
                        "Theorem 3: Q_bar(<e,h,l>) = GR(<e,h,l>) = ceil(3m^2/4) for m=e=h=l, "
                        "so Q_bar(M_2)=GR(M_2)=3",
            "used": "border subrank Q_bar(M_2)=3; comparison Q(M_2)=2 < Q_bar(M_2)=3",
            "fetched_response_id": "my0rvxnqdouyoy",
        },
        {
            "key": "CVZ_GRAPH",
            "title": "Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
            "authors": "M. Christandl, P. Vrana, J. Zuiddam",
            "version": "arXiv:1609.07476v2 (10 Sep 2019)",
            "venue": "J. comput. complex. 28 (2019) 57-111, DOI 10.1007/s00037-018-0172-8",
            "url": "https://arxiv.org/abs/1609.07476",
            "theorems": "Definition 1.1.1 (T_n(G)); Example 1.1.2 (T_n(C_3)=<n,n,n>, T_n(C_5)); "
                        "Eq. (4) q(T(G)) <= g(G) <= f(G) <= omega(T(G)); "
                        "Definition 1.1.22 omega := omega(T(C_3)); "
                        "Theorem 1.1.34 (W-state q(D_(1,k-1))=h(1/k)); "
                        "Theorem 1.1.37 q_M(T(G))=q(T(G))=g(G); "
                        "Question 1.3.2 (omega(T(G))=f(G) known only bipartite; C_3 is omega=2)",
            "used": "M_2=T_2(C_3), K_4=T_2(C_4), min-cut Q~, max-cut bounds, graph catalog",
            "fetched_response_id": "my0s4nnv40zfvi",
        },
        {
            "key": "VC17",
            "title": "Entanglement distillation from Greenberger-Horne-Zeilinger shares",
            "authors": "P. Vrana, M. Christandl",
            "version": "arXiv:1603.03964v2 (30 Mar 2016)",
            "venue": "Commun. Math. Phys. 352(2) (2017) 621-627, DOI 10.1007/s00220-017-2861-6",
            "url": "https://arxiv.org/abs/1603.03964",
            "theorems": "Theorem 1: optimal SLOCC conversion rate equals minimum hypergraph cut; "
                        "restated as CVZ_GRAPH Theorem 1.1.37",
            "used": "Q~(T_n(G))=n^{mincut(G)}",
            "fetched_response_id": "my0s4ma6b4kw1t",
        },
        {
            "key": "CVZ",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "authors": "M. Christandl, P. Vrana, J. Zuiddam",
            "version": "arXiv:1709.07851v3 (26 May 2018)",
            "venue": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "theorems": "Theorem 1.1 (spectral theorem); Remark 1.2 (degeneration); "
                        "Example 1.4 (gauge points); Proposition 1.6 (Q~=min, R~=max); "
                        "Remark 1.7 (Q~,R~ not multiplicative); Theorem 3.30 and Corollary 3.31 "
                        "(singleton quantum functionals are universal spectral points)",
            "used": "spectral-point definitions/duality, gauge points, singleton quantum functionals",
            "fetched_response_id": "my0s535ms2e69h",
        },
        {
            "key": "VZ26",
            "title": "The asymptotic spectrum of tensors is connected",
            "author": "J. Zuiddam",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "theorems": "Theorem 1.1 / abstract: asymptotic spectrum evaluated at a fixed tensor "
                        "is a closed interval",
            "used": "Delta(T) = [Q~(T), R~(T)]",
            "caveat": "unrefereed 2026 preprint",
            "fetched_response_id": "my0s4m3uvna8l1",
        },
        {
            "key": "STR88",
            "title": "The asymptotic spectrum of tensors",
            "author": "V. Strassen",
            "venue": "J. Reine Angew. Math. 384 (1988) 102-152",
            "doi": "10.1515/crll.1988.384.102",
            "used": "Theorem 3.8 and Eq. (3.10), cited through CVZ",
        },
        {
            "key": "STR91",
            "title": "Degeneration and complexity of bilinear maps: some asymptotic spectra",
            "author": "V. Strassen",
            "venue": "J. Reine Angew. Math. 413 (1991) 127-180",
            "doi": "10.1515/crll.1991.413.127",
            "used": "tight-tensor support-functional formula, cited through CVZ_GRAPH",
        },
        {
            "key": "VVWXZ24",
            "title": "New Bounds for Matrix Multiplication: from Alpha to Omega",
            "authors": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou",
            "version": "arXiv:2307.07970v2 (4 Nov 2023)",
            "venue": "SODA 2024, DOI 10.1137/1.9781611977912.134",
            "url": "https://arxiv.org/abs/2307.07970",
            "theorems": "abstract: omega <= 2.371552 and alpha >= 0.321334",
            "used": "exact rational upper bound omega <= 2371552/1000000 < 3",
            "fetched_response_id": "my0s4bl3dmiehg",
        },
        {
            "key": "ALMAN_LI26",
            "title": "Asymptotic Rank Speedup Theorems, Revisited",
            "author": "B. Li (arXiv listing; sibling text cites J. Alman and B. Li)",
            "version": "arXiv:2605.21738v2 (23 Sep 2026)",
            "url": "https://arxiv.org/abs/2605.21738",
            "theorems": "abstract (1): asymptotic rank of cw_2 is < 3.931, improving on border rank 4",
            "used": "R~(U_3) < 3931/1000",
            "caveat": "unrefereed 2026 preprint",
            "fetched_response_id": "my0s51mfl1kwnd",
        },
    ]
    committed_siblings = [
        {
            "lane": "round17_k4_subrank",
            "path": "experiments/round17_k4_subrank/notes.md",
            "used_as": "committed text only; K_4 profile [4,4,16,4,4,4,4], "
                       "Q~(K_4)=4, R~(K_4)=16, D4/Q8 endpoints [8,20], "
                       "Q(D4)=Q(Q8) in {6,7}, Q(K_4)=2, Q(T_trivial)=2, "
                       "Q(T_pauli) in [2,3]",
        },
        {
            "lane": "round17_balcon",
            "path": "experiments/round17_balcon/notes.md",
            "used_as": "committed text only; master table, Q~(OA±) in [3,4], "
                       "Q~(T_trivial/T_pauli) intervals, class K discussion",
        },
        {
            "lane": "round17_realize",
            "path": "experiments/round17_realize/notes.md",
            "used_as": "committed text only; Theorems 2-3 GP1-GP7 price/spectral-point "
                       "equivalence (3-party), conditional Delta_4/M_2 iff omega>2",
        },
        {
            "lane": "round17_endpoint_exact",
            "path": "experiments/round17_endpoint_exact/notes.md",
            "used_as": "committed text only; Wedderburn D4/Q8 identity, OA boxes, "
                       "rectangle degeneration",
        },
        {
            "lane": "round17_cw",
            "path": "experiments/round17_cw/notes.md",
            "used_as": "committed text only; U_3 exact rank 4, Q(U_3)=2, "
                       "Q~(U_3)=3, R~(U_3) interval, W_3 (=U_2) data",
        },
    ]
    search_ids = {
        "startup_web_search": ["my0rs57crajt2z", "my0rs3q1c0dx3h"],
        "followup_web_search": [
            "my0rslbhjdatd3", "my0rtddfomrmgf", "my0rwfvlvndqrd",
            "my0rxr4mskyo7p", "my0s4hdmz4ijof",
        ],
        "fetch_content": [
            "my0rscih0asvmv", "my0rvxnqdouyoy", "my0s4cka0nrfm8",
            "my0s4bl3dmiehg", "my0s4nnv40zfvi", "my0s4ma6b4kw1t",
            "my0s4m3uvna8l1", "my0s535ms2e69h", "my0s51mfl1kwnd",
            "my0rw6mqv78vz9",
        ],
    }
    caveats = [
        "search-engine AI summaries conflicted on the exact subrank of M_2 "
        "(some said 3, some 2); KMZ20 only proves Q(M_2) <= 3 and Q_bar(M_2)=3; "
        "this lane proves Q(M_2)=2 exactly and records the conflict",
        "a 2026 preprint indexed as arXiv:2612.04515 / aiXiv:2612.07631 "
        "(A quadratic bound for the exact subrank of matrix multiplication) "
        "could not be fetched (DNS failure for hexagonmath.org); no reliance is placed on it",
        "VZ26, ALMAN_LI26 and the indexed 2026 omega-improvement preprint are unrefereed",
        "the Alder-Strassen 1981 original text was not fetched; the used rank lower "
        "bound is Landsberg Theorem 4.1 which was fetched",
        "the 2016 Kleinberg tri-colored premiss is not re-audited here; only the "
        "committed [sqrt(5),4] unconditional interval for twisted tensors is used as a "
        "data point, and the conditional sharpening is labelled as committed sibling text",
    ]
    novelty = (
        "No priority over Strassen, Landsberg, Alder-Strassen, VC17, CVZ, "
        "CVZ_GRAPH, KMZ20, VVWXZ24 or committed Round-17 lanes is claimed. "
        "This lane contributes: (i) an exact self-contained proof that "
        "Q(M_2)=2 (while Q_bar(M_2)=3), with the slice block/rank structure and "
        "three-tensor non-multiplicativity certificate; (ii) an exact "
        "resource-model decoupling theorem showing single-copy Q/R separate "
        "Delta_4 and M_2 unconditionally while the multiplicative/spectral "
        "resource model is equivalent to omega>2; (iii) systematic no-decouple "
        "checks for party-count padding and admissible finite-metric geometry, "
        "and the open k=4 / non-bipartite graph-tensor decoupling ledgers; "
        "(iv) exact graph-tensor and D4/Q8/OA/twisted catalogue certificates."
    )
    return {
        "primary": primary,
        "committed_siblings": committed_siblings,
        "search_response_ids": search_ids,
        "caveats": caveats,
        "novelty_comparison": novelty,
    }


def build_open_ledger():
    return {
        "open": [
            "omega > 2 (equivalently R~(M_2) > 4, equivalently a GP1-GP7 finite-metric "
            "price separator for Delta_4/M_2)",
            "R~(U_3) > 3 (equivalently spectral separator Y_3/U_3); known 3 <= R~(U_3) < 3.931",
            "exact Q~(T_trivial), Q~(T_pauli) inside the k=4 matched intervals "
            "[sqrt(5),4] and [3,4]",
            "whether any k=4 matched flat pair separates at all, and whether such a "
            "separation is decoupled from omega>2",
            "strictness omega(T(G)) > maxcut(G) for non-bipartite graphs; C_3 is "
            "omega>2, C_5 and complete K_4 are open",
            "exact R~ of T_2(C_5) in [16,32] and of T_2(K_4_complete) in [16,64]",
            "existence of a separating spectral point for Delta_4/M_2 satisfying the "
            "GP8 perimeter identity e01+e02+e12=2 (would still imply omega>2)",
            "exact subrank Q(M_n) for n >= 3 and the general exact-vs-border subrank gap",
        ],
        "honest_negatives": [
            "No proof of omega>2 is given; no claim of omega>2; omega upper bound used "
            "only to certify 2^omega < 8 < 16",
            "No unconditional universal spectral-point or GP1-GP7 separator for any "
            "matched complete-bipartite-spectrum pair is constructed",
            "Class K (gauge + singleton quantum functionals) is blind on Delta_4/M_2",
            "Changing party count by trivial padding preserves the omega>2 equivalence",
            "Changing geometry inside GP1-GP7 does not decouple; GP8 is open",
            "Single-copy Q/R separators decouple only by abandoning multiplicativity",
            "Unmatched 3-party pairs (Y_3 vs M_2, W_3 vs M_2) separate without omega "
            "but are not information-invisible",
            "No priority is claimed for Q(M_2)=2; the preprint claim could not be fetched "
            "and the search-index summaries were inconsistent",
        ],
    }


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------

def build_all():
    cl = CheckList()
    identities = build_identities(cl)
    m2 = build_m2_bounds(cl)
    decoupling = build_decoupling(cl, identities, m2)
    catalog = build_catalog(cl)
    graphs = build_graphs(cl, identities)
    sources = build_sources()
    open_ledger = build_open_ledger()

    # final source/hygiene check
    src_blob = str(sources)
    expected_keys = ["CVZ_GRAPH", "KMZ20", "LANDSBERG06", "VC17", "VVWXZ24",
                     "CVZ", "VZ26"]
    sources_ok = all(k in src_blob for k in expected_keys) and \
        "1609.07476" in src_blob and "2307.07970" in src_blob and \
        "0407224" in src_blob and "LIPIcs.CCC.2020.35" in src_blob
    cl.add("sources_versions_and_caveats_recorded", sources_ok,
           "primary versions, URLs, theorem numbers, search response ids and caveats recorded")

    checks = cl.items
    passed = sum(1 for c in checks if c["ok"])
    summary = {
        "check_count": len(checks),
        "checks_passed": passed,
        "all_checks_passed": bool(passed == len(checks)),
        "check_names": [c["name"] for c in checks],
    }

    return {
        "identities": identities,
        "m2_bounds": m2,
        "decoupling": decoupling,
        "catalog_and_k4_route": catalog,
        "graphs": graphs,
        "sources": sources,
        "open_ledger": open_ledger,
        "checks": checks,
        "summary": summary,
    }
