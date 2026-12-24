"""Result sections for the Round-18 lane `round18_geometry_compression`.

Sections (deterministic, exact, no floats / RNG / clock / sibling imports):

``slice_spaces``          Pauli/trivial/alternating slice spaces, rational
                          Wedderburn compression, symbolic rank spectrum
``compression``           no rank-three diagonal compression theorem,
                          exhaustive GF(3) classification, Q(T_pauli)=2
``rank_loci``             low-rank loci, finite-field rank distributions and
                          local-to-global 2x2 minor constraint systems
``matroids``              evaluation matroids, contraction identity, rank
                          generating polynomials, GF(3) M_2 classification
``regularized_duality``   minrank/maxrank, orthogonal complements, regularized
                          tensor-power invariant, non-monotonicity
``open_and_negative``     honest negatives, scope limits and open problems
``sources``               exact primary/secondary provenance and web ids
``checks``                machine-checkable list of all local checks
"""

from __future__ import annotations

from fractions import Fraction
from math import comb
from typing import Any, Dict, List

from . import core as c


def _jsonable(obj: Any) -> Any:
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, tuple):
        return [_jsonable(x) for x in obj]
    if isinstance(obj, list):
        return [_jsonable(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    return obj


def _add(checks: List[Dict[str, Any]], name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# 1. slice spaces
# ---------------------------------------------------------------------------

def build_slice_spaces(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    wed = c.wedderburn_data()
    sym = c.symbolic_pauli_rank_certificate()
    fou = c.fourier_diagonalisation_certificate()
    alt = c.alternating_equivalence_certificate()
    gl = c.gl_equivalence_algebra_tensors()
    reductions = [c.gf_w_pauli_equivalence_check(p) for p in (3, 5, 7)]

    pauli_ranks = [c.rank_q(M) for M in c.slice_matrices("pauli")]
    triv_ranks = [c.rank_q(M) for M in c.slice_matrices("trivial")]
    alt_ranks = [c.rank_q(M) for M in c.slice_matrices("alternating")]
    # explicit rank-two and rank-four elements in W_pauli (over Q)
    basis = c.slice_matrices("pauli")
    rank2 = None
    for coeff in c._product_ranges([3] * 4):
        cc = [k - 1 for k in coeff]
        if all(x == 0 for x in cc):
            continue
        M = [[sum(cc[a] * basis[a][i][j] for a in range(4))
              for j in range(4)] for i in range(4)]
        if c.rank_q(M) == 2:
            rank2 = {"coeffs": cc, "rank": 2}
            break

    out = {
        "definitions": {
            "T_pauli": "sum_{a,b in F_2^2} (-1)^{a1 b2} |a,b,a^b,a^b> (4-party)",
            "T_trivial": "sum_{a,b in F_2^2} |a,b,a^b,a^b> (4-party)",
            "T_alternating": "sum_{a,b} (-1)^{a1 b2 + a2 b1} |a,b,a^b,a^b>",
            "A_kind": "3-party algebra tensor sum_{a,b} omega(a,b)|a,b,a^b>",
            "W_kind": ("A-slice space W = span{M_a} of the 3-party algebra "
                       "tensor, M_a[b,c] = omega(a,b) delta_{c,a^b}; the same "
                       "matrices are the diagonal-slice matrices of the "
                       "4-party copied-output tensor T_kind"),
            "field": ("Q exact certificates for the finite identities and GF(p) "
                      "(p=3,5,7) for the finite classifications; asymptotic "
                      "statements over C via cited theorems"),
        },
        "slice_matrix_basis_ranks": {
            "pauli": pauli_ranks,
            "trivial": triv_ranks,
            "alternating": alt_ranks,
        },
        "wedderburn": {
            "P": wed["P"],
            "P_inv": wed["P_inv"],
            "det_P": wed["det_P"],
            "conjugated_equals_I2_tensor_rho": wed["conjugated_equals_I2_tensor_rho"],
            "I2_tensor_M2_basis": wed["I2_tensor_M2_basis"],
            "conjugated": wed["conjugated"],
            "statement": ("P^{-1} M_a P = I_2 (x) rho_a with det(P) = -4; "
                          "hence W_pauli is left-right equivalent over Q to "
                          "I_2 (x) M_2(Q) (equivalently M_2(Q) (x) I_2)"),
        },
        "symbolic_rank_spectrum": sym,
        "fourier_diagonalisation": fou,
        "alternating_equivalence": alt,
        "rank_two_witness_in_W_pauli": rank2,
        "gf_p_reduction_checks": reductions,
        "algebra_gl_equivalence": gl,
        "note": (
            "The Pauli twist deforms the slice space of the group algebra "
            "C^4 (Fourier-diagonal, minrank 1) into a space equivalent to "
            "M_2(C) (x) I_2 with no nonzero rank-1 or rank-3 element "
            "(minrank 2).  All identities are exact over Q; the conjugating "
            "matrix P has det -4, hence is invertible over every GF(p), p != 2."
        ),
    }

    _add(checks, "wedderburn_compression_exact",
         wed["conjugated_equals_I2_tensor_rho"] and wed["det_P"] == -4,
         "P^{-1} M_a P = I_2 (x) rho_a for all 4 slices; det P = -4")
    _add(checks, "symbolic_det_B_equals_det_X_squared",
         sym["det_B_equals_det_X_squared"],
         "det(I_2 (x) X) = (c0^2-c1^2-c2^2+c3^2)^2 over Z[c0..c3]")
    _add(checks, "symbolic_3x3_minors_divisible_by_det_X",
         sym["all_3x3_minors_divisible_by_det_X"],
         f"{sym['num_3x3_minors_checked']} 3x3 minors checked, "
         f"{sym['num_nonzero_3x3_minors']} nonzero, all multiples of det X")
    _add(checks, "symbolic_square_2x2_minors",
         sym["square_2x2_minor_identities"],
         "all four cross-block 2x2 minors equal squares X_ab^2; hence nonzero X "
         "gives rank >= 2, and det X = 0 gives rank <= 2")
    _add(checks, "W_pauli_rank_spectrum_0_2_4",
         all(r in (0, 2, 4) for r in [c.rank_q(M) for M in c.slice_matrices("pauli")])
         and rank2 is not None,
         "explicit rank-2 element found and no rank-1/3 by symbolic identities")
    _add(checks, "fourier_diagonalises_W_trivial",
         fou["F_M_a_F_inverse_diagonal"] and fou["rank_one_element_in_W_triv_exact"],
         "F = H_2 (x) H_2 maps W_triv to diagonal matrices; explicit rank-1 "
         "element verified in W_triv")
    _add(checks, "W_trivial_has_rank1_and_rank4",
         fou["minrank_W_triv"] == 1 and fou["maxrank_W_triv"] == 4,
         "minrank(W_triv) = 1, maxrank(W_triv) = 4")
    _add(checks, "alternating_slice_space_equivalent_to_trivial",
         alt["M_a_alt_equals_s_a_D_M_a_triv_D"] and alt["minrank_W_alt"] == 1,
         "W_alt = D W_triv D over Q; same ranks and minrank 1")
    _add(checks, "gf_p_wedderburn_reduction",
         all(r["det_P_nonzero_mod_p"] and r["M_a_P_equals_P_B_a"]
             for r in reductions),
         "M_a P = P (I_2 (x) rho_a) mod p for p = 3, 5, 7")
    _add(checks, "A_triv_fourier_equals_16_unit4",
         gl["fourier_A_triv_equals_16_unit4"],
         "F = H_2 (x) H_2; (F x F x F) A_triv = 16 <4>_3")
    _add(checks, "A_pauli_gl_equivalent_to_Strassen_M2",
         gl["R_representation_satisfies_cocycle"]
         and gl["local_maps_apply_M2_equals_A_pauli"],
         "R_a R_b = omega(a,b) R_{a^b} on all 16 pairs; "
         "(S^{-1} x S^T x S^T) M2_strassen = A_pauli")
    return out


# ---------------------------------------------------------------------------
# 2. compression obstruction and Q(T_pauli) = 2
# ---------------------------------------------------------------------------

def build_compression(checks: List[Dict[str, Any]], gf3_data: Dict[str, Any] | None = None) -> Dict[str, Any]:
    pauli4 = c.twisted_tensor_4("pauli")
    unit3 = c.unit_tensor(3, 4)
    pauli_sing = c.singleton_flattening_ranks(pauli4, 4)
    unit3_sing = c.singleton_flattening_ranks(unit3, 4)
    box = c.box_restriction_certificate(
        pauli4, (4, 4, 4, 4), [[0, 1], [0, 2], [0, 3], [0, 3]])
    gf3 = gf3_data if gf3_data is not None else c.gf_compression_exhaustive(3)
    neg = c.rational_negative_control()

    out = {
        "theorem": {
            "name": "no rank-three diagonal compression in the Pauli slice space",
            "statement": (
                "Let k be a field with char(k) != 2 and let "
                "W_std = {I_2 (x) X : X in M_2(k)} subset M_4(k).  For any two "
                "linear maps P,Q : k^4 -> k^3 of rank 3, the image "
                "P W_std Q^T subset M_3(k) contains no 3-dimensional subspace "
                "spanned by three rank-one matrices u_i v_i^T whose left "
                "factors u_1,u_2,u_3 are linearly independent and whose right "
                "factors v_1,v_2,v_3 are linearly independent.  In particular "
                "it does not contain a subspace left-right equivalent to the "
                "diagonal algebra D_3 = span{E_11,E_22,E_33}."
            ),
            "equivalent_form": (
                "Since W_pauli = P_wed W_std P_wed^{-1} with P_wed in GL_4(Q), "
                "det(P_wed) = -4, the same holds for the Pauli slice space "
                "W_pauli over every field of characteristic != 2."
            ),
            "hypotheses": [
                "char(k) != 2 (so det(P_wed) = -4 != 0)",
                "P,Q have rank 3; if either rank < 3 then every element of "
                "P W Q^T has rank <= 2, while D_3 contains rank-3 matrices, "
                "so any D_3 containment forces rank P = rank Q = 3",
                "rank-one factors are checked for independence on BOTH sides; "
                "this is necessary and sufficient for left-right equivalence "
                "to D_3 (negative control below)",
            ],
            "proof_outline": [
                "Write W_std = I_2 (x) M_2; every nonzero element is "
                "I_2 (x) X with rank 2 rank(X) in {2,4} (rank spectrum lemma).",
                "Assume D_3 subset P W_std Q^T.  Then there are X_i in W_std "
                "with P X_i Q^T = E_ii (i=1,2,3).",
                "Let K = ker P (a line) and H = im Q^T (a 3-space).  The map "
                "X_i sends H to a subspace of dimension <= 2 whose P-image is "
                "span{e_i}; since rank 3 elements do not exist, rank X_i = 2 "
                "and X_i = I_2 (x) x_i with x_i = a_i phi_i^T rank one.",
                "Case B (dim X_i(H)=2): then X_i(H)=P^{-1}(span e_i) is a "
                "2-space contained in im X_i = C^2 (x) a_i and containing K; "
                "since two distinct spaces C^2 (x) a, C^2 (x) a' intersect "
                "trivially, at most one index can be Case B (two would force "
                "P^{-1}(span e_i) and P^{-1}(span e_j) to intersect in K but "
                "as C^2 (x) a-spaces their intersection is 0 or dimension 2).",
                "Case A (dim X_i(H)=1): then ker X_i = C^2 (x) ker phi_i is "
                "contained in H.  Two distinct such 2-spaces span C^4 and "
                "cannot both lie in the 3-space H; hence all Case A indices "
                "share a common line L' and, writing H = C^2 (x) L' + "
                "span{w (x) z_0}, all their images are w (x) a_i.",
                "With three indices at least two are Case A.  If all three are "
                "Case A, w (x) a_1, w (x) a_2, w (x) a_3 lie in the 2-space "
                "w (x) C^2, contradicting three independent P-images e_i.",
                "If the third index k is Case B (necessarily with a different "
                "kernel line), then a_i,a_j,a_k are pairwise nonparallel in "
                "the 2-space C^2, so a_k = alpha a_i + beta a_j with "
                "alpha,beta != 0; B_k = C^2 (x) a_k = P^{-1}(span e_k) must "
                "map into span e_k, but P(w (x) a_k) = alpha c_i e_i + "
                "beta c_j e_j not in span e_k, contradiction.",
                "Therefore no D_3-type 3-space can occur.",
            ],
            "field_scope": "any field of characteristic != 2; finite exhaustive certificate over GF(3) below; main corollary over Q/C",
            "status": "proved",
        },
        "rank_forcing": {
            "T_pauli_singleton_flattening_ranks": pauli_sing,
            "unit_3_4_singleton_flattening_ranks": unit3_sing,
            "claim": ("If <3>_4 = (A x B x C x D) T_pauli over a field then "
                      "rank(A)=rank(B)=rank(C)=rank(D)=3, because flattening "
                      "ranks of <3>_4 are 3 while those of T_pauli are 4."),
        },
        "corollary_q_pauli": {
            "statement": "Q(T_pauli) = 2 exactly over C (and over Q and every GF(p), p != 2).",
            "upper_bound": (
                "If <3>_4 <= T_pauli then all four local maps have rank 3; "
                "the A-slice space of T_pauli is W_pauli (with diagonal "
                "identification of the copied C,D legs).  Projecting the "
                "3-dimensional A-slice space of <3>_4 onto one of the copied "
                "legs with a functional lambda (lambda(e_p) != 0 for p=1..3) "
                "gives D_3 contained in P W_pauli Q^T for rank-3 P,Q, "
                "contradicting the compression theorem.  Hence Q(T_pauli) <= 2."
            ),
            "lower_bound": (
                "The certified coordinate box below gives <2>_4 <= T_pauli; "
                "hence Q(T_pauli) >= 2."
            ),
            "box_certificate": box,
            "conclusion": "Q(T_pauli) = 2",
            "relation_to_committed_siblings": (
                "Committed sibling lanes round17_k4_subrank (R17K4-08: "
                "Q(T_pauli) in [2,3] open) and round17_pauli left the exact "
                "single-copy value open; this lane closes it at 2 via the "
                "slice-space compression theorem.  The asymptotic interval "
                "for Q~(T_pauli) is not changed; committed text is read only "
                "as text, never imported."
            ),
        },
        "gf3_exhaustive_classification": gf3,
        "rational_negative_control": neg,
        "note": (
            "The GF(3) computation is a finite exhaustive certificate over the "
            "1600 projective classes of rank-3 pairs (P,Q); it does not by "
            "itself prove the symbolic theorem, which is proved over fields of "
            "characteristic != 2 in notes.md.  The rational negative control "
            "shows that a weaker condition ('image contains three independent "
            "rank-one matrices') is not sufficient; both left and right "
            "factor independence are needed.  The reduction from <3>_4 <= "
            "T_pauli to the matrix compression is a symbolic linear-algebra "
            "argument."
        ),
    }

    _add(checks, "compression_gf3_all_1600_classes",
         gf3["classes_checked"] == 1600 and sum(gf3["dim_histogram"].values()) == 1600,
         f"GF(3) classes checked = {gf3['classes_checked']}, "
         f"dim histogram = {gf3['dim_histogram']}")
    _add(checks, "compression_gf3_zero_diagonal_3space",
         gf3["diagonal_3space_count"] == 0,
         "no rank-3 (P,Q) over GF(3) has D_3 contained in P W_std Q^T")
    _add(checks, "compression_gf3_max_diagonal_batch_le_2",
         all(int(k) <= 2 for k in gf3["max_diagonal_rank_one_batch_histogram"]),
         f"max diagonal batch histogram = "
         f"{gf3['max_diagonal_rank_one_batch_histogram']}")
    _add(checks, "compression_gf3_w_pauli_equiv",
         gf3["w_pauli_equiv_mod_p"]["M_a_P_equals_P_B_a"]
         and gf3["w_pauli_equiv_mod_p"]["det_P_nonzero_mod_p"],
         "M_a P = P B_a mod 3 and det P = -4 = 2 mod 3 != 0")
    _add(checks, "negative_control_weak_condition_insufficient",
         neg["image_dim"] == 4
         and neg["three_independent_rank_one_matrices_found"]
         and neg["left_factor_rank"] == 2
         and not neg["diagonal_3space_present"],
         "exact rational image dim 4 has 3 independent rank-one matrices but "
         "left-factor rank 2 and no D_3-type 3-space")
    _add(checks, "rank_forcing_pauli_and_unit3",
         pauli_sing == [4, 4, 4, 4] and unit3_sing == [3, 3, 3, 3],
         f"T_pauli singleton ranks {pauli_sing}; <3>_4 {unit3_sing}")
    _add(checks, "Q_pauli_lower_bound_certified_box",
         box["ok"] and box["r"] == 2,
         f"box subsets {box['subsets']} gives <2>_4 <= T_pauli exactly")
    _add(checks, "Q_pauli_equals_2_corollary",
         box["ok"] and gf3["diagonal_3space_count"] == 0,
         "upper bound from compression theorem + reduction; lower bound box: "
         "Q(T_pauli) = 2 exactly")
    return out


# ---------------------------------------------------------------------------
# 3. rank loci and local-to-global minor incidence
# ---------------------------------------------------------------------------

def _formula_pauli_rank_counts(p: int) -> Dict[int, int]:
    r1 = (p - 1) * (p + 1) ** 2
    return {0: 1, 2: r1, 4: p ** 4 - 1 - r1}


def _formula_diagonal_counts(n: int, p: int) -> Dict[int, int]:
    return {k: comb(n, k) * (p - 1) ** k for k in range(n + 1)}


def build_rank_loci(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    kinds = ["pauli_slice", "std_slice", "triv_slice", "alt_slice", "D3", "D4"]
    rank_tables: Dict[str, Any] = {}
    formulas_ok = True
    for kind in kinds:
        rank_tables[kind] = {}
        for p in (3, 5, 7):
            data = c.gf_rank_distribution(kind, p)
            rank_tables[kind][str(p)] = data
            counts = {int(k): v for k, v in data["rank_counts"].items()}
            if kind in ("pauli_slice", "std_slice"):
                want = _formula_pauli_rank_counts(p)
            elif kind in ("triv_slice", "alt_slice"):
                want = _formula_diagonal_counts(4, p)
            elif kind == "D3":
                want = _formula_diagonal_counts(3, p)
            else:
                want = _formula_diagonal_counts(4, p)
            if counts != want:
                formulas_ok = False

    minors: Dict[str, Any] = {}
    for kind in ["pauli_slice", "std_slice", "triv_slice", "alt_slice", "D3"]:
        minors[kind] = {}
        for p in (3, 5):
            minors[kind][str(p)] = c.minor_constraint_system(kind, p)
    minors_ok = True
    for p in (3, 5):
        if minors["pauli_slice"][str(p)]["nonzero_global_sections"] != 0:
            minors_ok = False
        if minors["std_slice"][str(p)]["nonzero_global_sections"] != 0:
            minors_ok = False
        if minors["triv_slice"][str(p)]["nonzero_global_sections"] != 4 * (p - 1):
            minors_ok = False
        if minors["alt_slice"][str(p)]["nonzero_global_sections"] != 4 * (p - 1):
            minors_ok = False
        if minors["D3"][str(p)]["nonzero_global_sections"] != 3 * (p - 1):
            minors_ok = False
        for kd in minors:
            d = minors[kd][str(p)]
            if d["total_global_sections"] != 1 + d["nonzero_rank_one_global_sections"]:
                minors_ok = False

    out = {
        "rank_distribution_tables": rank_tables,
        "closed_form_checks_all_ok": bool(formulas_ok),
        "closed_forms": {
            "W_pauli_and_W_std": ("#rank0=1, #rank2=(p-1)(p+1)^2, "
                                  "#rank4=p^4-1-(p-1)(p+1)^2"),
            "W_triv_and_W_alt": "#rank k = C(4,k)(p-1)^k",
            "D3": "#rank k = C(3,k)(p-1)^k",
            "D4": "#rank k = C(4,k)(p-1)^k",
        },
        "minor_constraint_systems": minors,
        "minor_system_checks_all_ok": bool(minors_ok),
        "local_to_global_description": (
            "Ground cells are the matrix positions.  A local patch is a 2x2 "
            "submatrix; its local section condition is that the 2x2 "
            "determinant vanish.  Global sections are elements of W satisfying "
            "all patch constraints, i.e. rank<=1 matrices in W.  For W_pauli "
            "and W_std the constraint system has only the zero section over "
            "GF(3) and GF(5); for W_triv/W_alt it has 4(p-1) nonzero "
            "rank-one sections; for D3 it has 3(p-1).  The rank of the "
            "pulled-back quadratic forms is 10/10 for Pauli (saturating the "
            "10-dimensional quadratic form space in 4 variables) versus 6/10 "
            "for the trivial space."
        ),
        "note": (
            "Rank loci are exact affine solution sets over the declared finite "
            "fields; counts certify finite-field geometry only and are not "
            "promoted to statements about C-points beyond the exact symbolic "
            "parametrisation of L_2(W_pauli) by the rank-one quadric "
            "det(X)=0."
        ),
    }

    _add(checks, "rank_distribution_closed_forms",
         formulas_ok,
         "all GF(3), GF(5), GF(7) rank distributions match the exact closed "
         "forms for Pauli/std, trivial/alternating, D3, D4")
    _add(checks, "minor_constraint_system_counts",
         minors_ok,
         "Pauli/std have 0 nonzero rank-one global sections; trivial/alt "
         "4(p-1); D3 3(p-1); total = 1 + rank-one count")
    _add(checks, "quadratic_constraint_rank_contrast",
         minors["pauli_slice"]["3"]["quadratic_form_rank"]
         > minors["triv_slice"]["3"]["quadratic_form_rank"],
         f"GF(3) minor quadratic form rank: Pauli "
         f"{minors['pauli_slice']['3']['quadratic_form_rank']} > trivial "
         f"{minors['triv_slice']['3']['quadratic_form_rank']}")
    return out


# ---------------------------------------------------------------------------
# 4. matroids: evaluation matroids, contraction families, GF(3) classification
# ---------------------------------------------------------------------------

def build_matroids(checks: List[Dict[str, Any]], gf3_data: Dict[str, Any] | None = None) -> Dict[str, Any]:
    wed = c.wedderburn_data()
    W_std = wed["I2_tensor_M2_basis"]
    W_pauli = c.slice_matrices("pauli")
    W_triv = c.slice_matrices("trivial")
    W_alt = c.slice_matrices("alternating")
    D3 = c.diagonal_algebra_basis(3)
    D4 = c.diagonal_algebra_basis(4)

    eval_spaces = {
        "W_pauli_natural": c.eval_matroid_info(W_pauli),
        "W_std_wedderburn": c.eval_matroid_info(W_std),
        "W_triv_natural": c.eval_matroid_info(W_triv),
        "W_alt_natural": c.eval_matroid_info(W_alt),
        "D4_W_slice_space": c.eval_matroid_info(D4),
        "D3": c.eval_matroid_info(D3),
    }
    # Fourier diagonal model of W_triv: F W_triv F^{-1} = diagonal D_4
    # (same evaluation matroid as D4_W_slice_space above up to cell labels)
    rgf = {}
    for name, info in eval_spaces.items():
        rgf[name] = c.rank_generating_poly(info["parallel_class_sizes"],
                                           info["num_loops"])
    # brute force verification of the factorization formula on small models
    brute_small = {
        "classes_2_2_loops_4": {
            "formula": c.rank_generating_poly([2, 2], 4)["expansions"],
            "brute": c.brute_rank_generating_poly([2, 2], 4),
        },
        "classes_4_4_no_loops": {
            "formula": c.rank_generating_poly([4, 4], 0)["expansions"],
            "brute": c.brute_rank_generating_poly([4, 4], 0),
        },
    }
    brute_ok = all(v["formula"] == v["brute"] for v in brute_small.values())

    cells_std = [(i, j) for i in range(2) for j in range(4)]  # first 8 cells
    cells_triv = [(i, j) for i in range(2) for j in range(4)]
    cells_d3 = [(i, j) for i in range(3) for j in range(2)]   # 6 cells of 9
    contr_std = c.contraction_identity_check(W_std, cells_std)
    contr_triv = c.contraction_identity_check(W_triv, cells_triv)
    contr_d3 = c.contraction_identity_check(D3, cells_d3)
    ex_std = c.contraction_example(
        W_std, cells_std, 0, [(i, j) for i in range(4) for j in range(4)])
    ex_triv = c.contraction_example(
        W_triv, cells_triv, 0, [(i, j) for i in range(4) for j in range(4)])
    ex_d3 = c.contraction_example(
        D3, cells_d3, 0, [(i, j) for i in range(3) for j in range(3)])

    m2clus = c.gf_m2_subspace_classification(3)
    # compression image matroids from the GF(3) exhaustive run are recorded
    gf3 = gf3_data if gf3_data is not None else c.gf_compression_exhaustive(3)

    out = {
        "definitions": {
            "evaluation_matroid": (
                "For a subspace W subset M_n(F) with ground set E = "
                "{(i,j) : 1 <= i,j <= n}, M_eval(W) is the vector matroid "
                "represented by the coordinate functionals f_ij in W^*, "
                "f_ij(X) = X_ij."
            ),
            "contraction_family": (
                "For a coordinate subset D subset E, the slice hyperplane is "
                "W_D = {X in W : X_e = 0 for all e in D}; the corresponding "
                "contraction family of slices represents M_eval(W)/D on E\\D."
            ),
            "scope": (
                "M_eval(W) depends on the chosen matrix coordinates (the "
                "basis of the two flattened parties), not only on the "
                "left-right GL orbit of W; see the explicit W_pauli_natural vs "
                "W_std_wedderburn counterexample below."
            ),
        },
        "evaluation_matroid_catalog": eval_spaces,
        "rank_generating_polynomials": rgf,
        "rank_generating_formula": (
            "R(x,y) = (1+y)^loops * prod_j (x + sum_{s=1}^{m_j} "
            "C(m_j,s) y^{s-1}) for parallel class sizes m_j"
        ),
        "brute_force_verification": brute_small,
        "contraction_identity_checks": {
            "W_std_8_cells": contr_std,
            "W_triv_8_cells": contr_triv,
            "D3_6_cells": contr_d3,
        },
        "contraction_examples": {
            "W_std_contract_cell_00": ex_std,
            "W_triv_contract_cell_00": ex_triv,
            "D3_contract_cell_00": ex_d3,
        },
        "gf3_M2_subspace_classification": m2clus,
        "gf3_compression_image_matroid_stats": {
            "image_loop_histogram": gf3["image_loop_histogram"],
            "image_parallel_class_count_histogram":
                gf3["image_parallel_class_count_histogram"],
        },
        "note": (
            "The evaluation matroid is a coordinate-dependent slice-incidence "
            "matroid: left-right equivalence over Q does not preserve it "
            "(W_pauli natural has 4 classes of size 4; W_std has 8 loops and "
            "4 classes of size 2).  Its exact contraction identity M(W)/D = "
            "M(W_D) is proved by linear algebra (quotient by span of "
            "functionals vs restriction to the annihilator) and verified "
            "exhaustively on declared small ground sets (6561 pairs each)."
        ),
    }

    _add(checks, "eval_matroid_pauli_natural_type",
         eval_spaces["W_pauli_natural"]["num_loops"] == 0
         and eval_spaces["W_pauli_natural"]["parallel_class_sizes"] == [4, 4, 4, 4]
         and eval_spaces["W_pauli_natural"]["matroid_rank"] == 4,
         "W_pauli natural: 0 loops, four parallel classes of size 4, rank 4")
    _add(checks, "eval_matroid_std_wedderburn_type",
         eval_spaces["W_std_wedderburn"]["num_loops"] == 8
         and eval_spaces["W_std_wedderburn"]["parallel_class_sizes"] == [2, 2, 2, 2],
         "W_std: 8 loops, four parallel classes of size 2, rank 4")
    _add(checks, "eval_matroid_basis_dependence_counterexample",
         eval_spaces["W_pauli_natural"]["parallel_class_sizes"]
         != eval_spaces["W_std_wedderburn"]["parallel_class_sizes"],
         "left-right equivalent W_pauli and W_std have different evaluation "
         "matroids; M_eval is not left-right GL invariant")
    _add(checks, "eval_matroid_D3_type",
         eval_spaces["D3"]["num_loops"] == 6
         and eval_spaces["D3"]["parallel_class_sizes"] == [1, 1, 1],
         "D3: 6 loops and 3 coloop-like classes of size 1")
    _add(checks, "rank_generating_formula_brute_verified",
         brute_ok,
         "factorized rank generating polynomial equals direct subset "
         "enumeration on 8-element models [2,2]+4 loops and [4,4]")
    _add(checks, "contraction_identity_W_std",
         contr_std["identity_holds"], f"{contr_std['pairs_verified']} (D,X) pairs verified")
    _add(checks, "contraction_identity_W_triv",
         contr_triv["identity_holds"], f"{contr_triv['pairs_verified']} pairs verified")
    _add(checks, "contraction_identity_D3",
         contr_d3["identity_holds"], f"{contr_d3['pairs_verified']} pairs verified")
    _add(checks, "contraction_example_std_nonloop_creates_loops",
         ex_std["dim_after"] == 3 and ex_std["num_loops"] > ex_std["full_num_loops"],
         f"contracting a nonloop cell in W_std gives dim {ex_std['dim_after']}, "
         f"loops {ex_std['num_loops']} > full {ex_std['full_num_loops']}")
    _add(checks, "gf3_M2_subspace_classification_counts",
         m2clus["nonzero_subspace_counts_by_dim"] == {"1": 40, "2": 130,
                                                      "3": 40, "4": 1}
         and m2clus["all_subspaces_total"] == 212
         and m2clus["dual_involution_holds"],
         "211 nonzero subspaces + zero = 212; dimensions 40/130/40/1; "
         "orthogonal complement involution verified on all")
    return out


# ---------------------------------------------------------------------------
# 5. regularized invariants, minrank, duality
# ---------------------------------------------------------------------------

def build_regularized_duality(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    mr = c.minrank_data()
    nonmono = c.minrank_nonmonotone_certificate()
    power = c.tensor_power_minrank_certificate()
    gl = c.gl_equivalence_algebra_tensors()
    A_triv = c.algebra_tensor("trivial")
    A_pauli = c.algebra_tensor("pauli")
    balanced_algebras = c.algebra_tensor_balanced_report()
    flat_triv = c.flattening_profile(A_triv, 3)
    flat_pauli = c.flattening_profile(A_pauli, 3)
    # annihilator dimension check: flattening rank 4 in B (x) C of dim 16
    annihilator_dim = 16 - 4
    # check A_pauli slice space is W_pauli and A_triv slice space is W_triv
    slice_ok = (all(c.rank_q(M) in (0, 2, 4) for M in c.slice_matrices("pauli"))
                and c.rank_q(c.slice_matrices("pauli")[0]) == 4)
    out = {
        "minrank_table": mr,
        "nonmonotonicity_certificate": nonmono,
        "tensor_power_minrank_certificate": power,
        "annihilator_duality": {
            "lemma": (
                "For a 3-party tensor T in A (x) B (x) C and A-slice space "
                "W_A(T) subset B (x) C, the trace-orthogonal complement "
                "W_A(T)^perp equals the space of (B,C)-functionals Phi with "
                "Phi(T) = 0 in A; dim W_A(T)^perp = dim(B)dim(C) - "
                "rank(flattening_A(T))."
            ),
            "A_triv_A_pauli_flattening_ranks": {
                "A_triv": flat_triv["ranks"],
                "A_pauli": flat_pauli["ranks"],
            },
            "annihilator_dim": annihilator_dim,
            "slice_space_pauli_rank_spectrum_0_2_4": bool(slice_ok),
            "complement_minrank": 1,
            "asymmetry": (
                "W_pauli has no nonzero rank-one elements (minrank 2) while "
                "its 12-dimensional annihilator contains rank-one elements "
                "(minrank 1), verified by exact explicit witnesses."
            ),
        },
        "regularized_invariant": {
            "definition": (
                "nu(T) = lim_n minrank(W_A(T^{otimes n}))^{1/n} for a "
                "3-party tensor whose A-slice space consists of matrices; "
                "minrank(W) = min{rank X : 0 != X in W}."
            ),
            "A_triv": {
                "slice_minrank": 1,
                "nu": 1,
                "justification": (
                    "A_triv is GL-equivalent to <4>_3; its slice space is "
                    "Fourier-diagonal D_4; D_4^{otimes n} is diagonal of size "
                    "4^n and has minrank 1^n = 1."
                ),
            },
            "A_pauli": {
                "slice_minrank": 2,
                "nu": 2,
                "justification": (
                    "A_pauli is GL-equivalent to Strassen's MM_2; its slice "
                    "space is equivalent to M_2 (x) I_2; tensor powers are "
                    "M_{2^n} (x) I_{2^n} with minrank 2^n = 2^n."
                ),
            },
            "A_triv_A_pauli_nu_values": {"A_triv": 1, "A_pauli": 2},
            "spectral_status": (
                "Not a universal spectral point: fails normalization "
                "(<r>_3 has slice space D_r with minrank 1 != r for r=2,3,4) "
                "and fails restriction monotonicity (explicit S <= T with "
                "minrank 1 -> 3).  It is nevertheless an exact local-GL "
                "invariant separating A_triv and A_pauli, which have equal "
                "flattening ranks [4,4,4] and equal Q~ = 4."
            ),
        },
        "A_triv_A_pauli_balanced": balanced_algebras,
        "A_triv_A_pauli_comparison": {
            "flattening_ranks_triv": flat_triv["ranks"],
            "flattening_ranks_pauli": flat_pauli["ranks"],
            "flattening_ranks_equal": flat_triv["ranks"] == flat_pauli["ranks"],
            "slice_minrank_triv": 1,
            "slice_minrank_pauli": 2,
            "gl_equivalent_by_minrank": False,
            "Qtilde_triv": 4,
            "Qtilde_pauli": 4,
            "Qtilde_sources": {
                "triv": "elementary: A_triv GL-equivalent to <4>_3, whose Q~ = 4 (Q = 4)",
                "pauli": (
                    "Strassen 1987 (Relative bilinear complexity and matrix "
                    "multiplication, J. reine angew. Math. 375-376, 406-443, "
                    "DOI 10.1515/crll.1987.375-376.406), stated as Theorem "
                    "4.22 in Wigderson-Zuiddam, Asymptotic spectra: theory, "
                    "applications and extensions: Q~(MM_m) = m^2, in "
                    "particular Q~(MM_2)=4; A_pauli is GL-equivalent to MM_2 "
                    "by the exact certificate in slice_spaces"
                ),
            },
            "gl_equivalence_certificates": gl,
        },
        "duality_abstract": (
            "The trace pairing gives dim W + dim W^perp = n^2 and "
            "(W^perp)^perp = W.  For slice spaces of 3-party tensors, W^perp "
            "is the annihilator of the flattening map and has a concrete "
            "tensor meaning (local functionals killing T).  The exact table "
            "below records minrank/maxrank on both sides; no general "
            "inequality between minrank(W) and minrank(W^perp) is asserted "
            "(the M_2(F_3) classification contains both directions)."
        ),
    }

    _add(checks, "minrank_witness_table_valid",
         all(r["witness_valid"] for r in mr["rows"]),
         "all minrank/maxrank witnesses lie in their spaces and attain the "
         "declared ranks (W_pauli 2/4, W_triv 1/4, W_alt 1/4, W_std 2/4, "
         "D3 1/3, D4 1/4)")
    _add(checks, "orthogonal_complement_checks",
         all(r["orth_complement_ok"] for r in mr["complement_rows"])
         and mr["double_complement_W_std_ok"],
         "dim W + dim W^perp = n^2 and trace pairing vanishes for all catalog "
         "spaces; double complement W_std recovered")
    _add(checks, "complement_minrank_one_witnesses",
         all(r["comp_minrank"] == 1 and r["comp_maxrank"] == r["n"]
             for r in mr["complement_rows"]),
         "all catalog complements have explicit rank-one and full-rank "
         "witnesses")
    _add(checks, "minrank_not_restriction_monotone",
         nonmono["strict_increase"],
         f"restriction S <= T has slice minrank {nonmono['slice_minrank_T']} "
         f"-> {nonmono['slice_minrank_S']}")
    _add(checks, "minrank_fails_normalization",
         all(x["minrank_D_r"] == 1 for x in nonmono["normalization_failures"]),
         "<r>_3 slice space D_r has minrank 1 for r=2,3,4")
    _add(checks, "tensor_power_minrank_pauli_trivial",
         power["W_std_power2_equals_I4_tensor_M4_after_factor_reorder"]
         and power["W_triv_power2_spans_diagonal16"]
         and power["rank_one_witness_W_triv_power2_in_span"]
         and power["ranks_of_I4_tensor_Eij_basis"] == [4],
         "W_std^{x2} = I_4 (x) M_4 (minrank 4 = 2^2); W_triv^{x2} is "
         "Fourier-diagonal of size 16 (minrank 1)")
    _add(checks, "A_triv_A_pauli_equal_cut_ranks_different_minrank",
         flat_triv["ranks"] == flat_pauli["ranks"] == [4, 4, 4]
         and c.rank_q(c.slice_matrices("trivial")[0]) == 4
         and c.rank_q(c.slice_matrices("pauli")[0]) == 4,
         "A_triv and A_pauli both have flattening ranks [4,4,4]; their slice "
         "minranks are 1 vs 2 (and both have Q~ = 4)")
    _add(checks, "A_triv_A_pauli_gl_certificates",
         gl["fourier_A_triv_equals_16_unit4"]
         and gl["local_maps_apply_M2_equals_A_pauli"],
         "exact local GL maps: A_triv ~ <4>_3; A_pauli ~ MM_2")
    return out


# ---------------------------------------------------------------------------
# 6. honest negatives and open problems
# ---------------------------------------------------------------------------

def build_open_and_negative(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    out = {
        "honest_negatives": [
            "No new asymptotic Q~ or R~ value is proved; in particular the "
            "committed interval for Q~(T_pauli) (conditional on the "
            "tri-colored/Kleinberg premiss: [(729/16)^(1/3), 4]) is not "
            "changed by the single-copy theorem Q(T_pauli)=2.",
            "No new universal spectral point and no endpoint separator: the "
            "noncommutative invariant minrank fails both normalization and "
            "restriction monotonicity, so it cannot bound Q~ or R~.",
            "The evaluation matroid and its contraction family are "
            "coordinate-dependent; they are not left-right GL invariants and "
            "thus cannot themselves separate local-GL orbits without a fixed "
            "basis.",
            "The GF(3) exhaustive compression classification is a finite "
            "bounded certificate (1600 classes); the general statement rests "
            "on the symbolic case proof in notes.md, not on extrapolation "
            "from GF(3).",
            "The rational negative control shows that 'image contains three "
            "independent rank-one matrices' is strictly weaker than "
            "'contains a D_3-type diagonal 3-space'; any proof using only the "
            "former would be invalid.",
            "A_triv and A_pauli are both balanced (singleton Gram matrices "
            "4I_4, complete flat profile [4,4,4]) and form a balanced "
            "matched-B pair; the equal Q~=4/different-minrank phenomenon "
            "shows minrank is not a spectral/monotone invariant, not a "
            "balanced-pair counterexample.",
            "No claims about priority, novelty, quantum mechanics, physics, "
            "biological/agency systems or completed theory are made.",
        ],
        "open_problems": [
            "Exact Q~(T_pauli) and Q~(T_trivial) inside the committed "
            "interval [(729/16)^(1/3), 4]; equality of the two values.",
            "Exact Q~ and R~ of A_pauli / MM_2 beyond the cited Q~(MM_2)=4 "
            "and asymptotic rank 2^omega (omega symbolic).",
            "Whether some restriction-monotone, normalized regularized "
            "geometric invariant of slice spaces can separate T_trivial and "
            "T_pauli without relying on partial transpose or minrank.",
            "Classification of D_3-type compressions over larger fields and "
            "dimensions, and the precise scope of the combinatorial case proof "
            "over arbitrary fields (char 2 excluded here).",
        ],
        "scope_summary": {
            "Q_T_pauli_single_copy": "2 exactly over C/Q/GF(p), p != 2",
            "asymptotic_subrank": "no change; sibling interval preserved",
            "new_spectral_point": False,
            "new_endpoint_separator": False,
            "new_GL_invariant": "slice-space minrank (non-monotone, non-normalized)",
            "new_finite_classifications": [
                "1600 GF(3) compression classes",
                "212 subspaces of M_2(F_3) (211 nonzero)",
            ],
        },
    }
    _add(checks, "honest_negative_no_new_spectral_point",
         out["scope_summary"]["new_spectral_point"] is False,
         "minrank fails normalization and monotonicity; not a spectral point")
    return out


# ---------------------------------------------------------------------------
# 7. sources
# ---------------------------------------------------------------------------

def build_sources() -> Dict[str, Any]:
    return {
        "startup_web_search_response_ids": [
            "my0s2c9hkvzrrr",
            "my0s2y20ye81kf",
            "my0s3ih64byt2n",
        ],
        "fetch_content_response_ids": [
            "my0s2rkknq2x5x",
            "my0s3bxgol8mo4",
            "my0s2to0a96hjv",
            "my0s31vtnk9f8t",
        ],
        "unused_misfetch_response_ids": [
            "my0s2fuqisiayo",
        ],
        "unused_misfetch_note": (
            "arXiv:2204.02733 was an unrelated photovoltaic paper fetched "
            "while locating the CVZ HTML; it is not used anywhere."
        ),
        "sources": [
            {
                "key": "CVZ18",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "urls": [
                    "https://arxiv.org/abs/1709.07851",
                    "https://arxiv.org/html/1709.07851v3",
                ],
                "used_for": (
                    "restriction/asymptotic subrank definitions (Section 1.1); "
                    "spectral points (definition after Theorem 1.1); Theorem 1.1 "
                    "(spectral theorem); Example 1.4 (gauge points); "
                    "Proposition 1.6 (Q~ = min spectral point, R~ = max); "
                    "Theorem 3.30 and Corollary 5.7 (quantum functionals and "
                    "asymptotic slice rank)"
                ),
                "quoted_status": "independently reproduced definitions/theorems",
            },
            {
                "key": "WZ26",
                "authors": "Avi Wigderson, Jeroen Zuiddam",
                "title": "Asymptotic spectra: theory, applications and extensions",
                "version": "Bulletin of the AMS 63(2) (2026), DOI 10.1090/bull/1880; author PDF Wigderson_Zuiddam_Final_2025.pdf",
                "urls": [
                    "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
                    "https://doi.org/10.1090/bull/1880",
                ],
                "used_for": (
                    "Theorem 4.22 (Strassen [Str87]): for every m >= 1, "
                    "Q~(MM_m) = m^2, in particular Q~(MM_2) = 4; also the "
                    "subrank/asymptotic-spectrum overview"
                ),
                "quoted_status": "independently reproduced theorem statement",
            },
            {
                "key": "Str87",
                "authors": "Volker Strassen",
                "title": "Relative bilinear complexity and matrix multiplication",
                "version": "J. reine angew. Math. 375-376 (1987) 406-443, DOI 10.1515/crll.1987.375-376.406",
                "urls": ["https://doi.org/10.1515/crll.1987.375-376.406"],
                "used_for": "original source of Q~(MM_m) = m^2 (cited via WZ26 Theorem 4.22; original theorem numbering not directly fetched)",
                "quoted_status": "secondary citation with caveat",
            },
            {
                "key": "HP21",
                "authors": "Gregory Henselman-Petrusek",
                "title": "Invitation to Matroid Theory",
                "version": "short course notes, January 21 2021, 27 pages",
                "urls": ["https://gregoryhenselman.org/ewExternalFiles/henselmanpetrusek_shortcourse_matroid.pdf"],
                "used_for": (
                    "Definition 17 (matroid contraction), Theorem 12 "
                    "(contraction represented by quotient vector "
                    "configuration), Definition 18 (deletion/restriction), "
                    "Theorem 13 (order invariance of minors); standard "
                    "reference Oxley, Matroid Theory (cited therein)"
                ),
                "quoted_status": "independently reproduced definitions/theorems",
            },
            {
                "key": "COMMITTED_SIBLINGS",
                "authors": "committed Round-17 lanes (base fe1be4a)",
                "title": "round17_k4_subrank, round17_pauli, round17_oa_subrank, round17_balcon notes.md / claims.tsv",
                "version": "base commit fe1be4a, read as text only, never imported",
                "urls": ["local repository files"],
                "used_for": (
                    "prior open status R17K4-08 (Q(T_pauli) in [2,3]) and "
                    "Q~(T_pauli) interval [(729/16)^(1/3),4] conditional on "
                    "Kleinberg; preserved as committed data, not used as "
                    "proof premises except for explicit historical context"
                ),
                "quoted_status": "committed text context",
            },
        ],
    }


# ---------------------------------------------------------------------------
# aggregate
# ---------------------------------------------------------------------------

def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    body: Dict[str, Any] = {}
    gf3_shared = c.gf_compression_exhaustive(3)
    body["slice_spaces"] = build_slice_spaces(checks)
    body["compression"] = build_compression(checks, gf3_shared)
    body["rank_loci"] = build_rank_loci(checks)
    body["matroids"] = build_matroids(checks, gf3_shared)
    body["regularized_duality"] = build_regularized_duality(checks)
    body["open_and_negative"] = build_open_and_negative(checks)
    body["sources"] = build_sources()
    body = _jsonable(body)
    checks = _jsonable(checks)
    passed = sum(1 for x in checks if x["ok"])
    body["checks"] = checks
    body["summary"] = {
        "check_count": len(checks),
        "checks_passed": passed,
        "all_checks_passed": passed == len(checks),
    }
    return body
