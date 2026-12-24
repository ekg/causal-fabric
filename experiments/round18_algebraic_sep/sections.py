"""Deterministic sections for the Round-18 lane ``round18_algebraic_sep``."""

from __future__ import annotations

from fractions import Fraction

from . import core


STARTUP_WEB_SEARCH = {
    "note": (
        "web_search and fetch_content were executed before any lane file was edited; "
        "response ids recorded below.  Some publisher fetches failed (403/429) and are "
        "recorded honestly; metadata was taken from Crossref and primary arXiv/PDFs."
    ),
    "web_search": [
        {"response_id": "my0rp6gik3u0t9", "provider": "openai",
         "query": "twisted group algebra 2-cocycle projective representation Schur multiplier finite group definition theorem"},
        {"response_id": "my0rp9qqzffjfu", "provider": "openai",
         "query": "Strassen asymptotic spectrum tensors restriction preorder subrank group algebra multiplication tensor rank Alder Strassen"},
        {"response_id": "my0rp30z88s8y3", "provider": "openai",
         "query": "isospectral multipartite tensors identical reduced density spectra non-LU partial transpose invariant"},
        {"response_id": "my0rpprgiacio9", "provider": "openai",
         "query": "twisted group algebra finite abelian group alternating bicharacter decomposition matrix algebra projective representation theorem"},
        {"response_id": "my0rpm1yjfxpcu", "provider": "openai",
         "query": "Alder Strassen lower bound tensor rank associative algebra 2 dim A - t(A) theorem 1981"},
        {"response_id": "my0rpt728xt2x4", "provider": "openai",
         "query": "Strassen degeneration restriction tensors asymptotic rank border rank group algebra multiplication tensor"},
        {"response_id": "my0rqgoyhlsi4l", "provider": "openai",
         "query": "arXiv projective representations finite abelian group twisted group algebra structure theorem alternating bicharacter"},
        {"response_id": "my0rqaynudg2h6", "provider": "openai",
         "query": "\"Alder\" \"Strassen\" \"On the algorithmic complexity of associative algebras\" Theoretical Computer Science 15 1981 201-211"},
        {"response_id": "my0rqurs72vzyl", "provider": "openai",
         "query": "Karpilovsky projective representations finite groups twisted group algebra Schur multiplier H^2(G,C*) order 8 groups"},
        {"response_id": "my0rxkoltwzdx9", "provider": "openai",
         "query": "tensor rank twisted group algebra projective representation multiplication tensor complexity"},
        {"response_id": "my0rxgliwg2b82", "provider": "openai",
         "query": "isospectral tensors bipartite spectra asymptotic restriction group algebra counterexample"},
    ],
    "fetch_content": [
        {"response_id": "my0rpvpm7ofn59", "url": "https://arxiv.org/abs/1709.07851"},
        {"response_id": "my0rpvm5wpeggk", "url": "https://arxiv.org/abs/1605.08416"},
        {"response_id": "my0rq6o8ddapbj", "url": "https://arxiv.org/pdf/1605.08416"},
        {"response_id": "my0rq7oka6kxhx", "url": "https://arxiv.org/pdf/1709.07851v3"},
        {"response_id": "my0rqjnshezg4e", "url": "https://arxiv.org/pdf/1704.07170"},
        {"response_id": "my0rx88tpumqf0", "url": "https://api.crossref.org/works/10.1016/0304-3975(81)90070-0"},
        {"response_id": "my0rx885jh4ow1", "url": "https://api.crossref.org/works/10.1007/BF02165411"},
        {"response_id": "my0s18btru8hhh", "url": "https://api.crossref.org/works/10.1515/crll.1988.384.102"},
        {"response_id": "my0s18blzqxq9l", "url": "https://arxiv.org/abs/2611.34664"},
        {"response_id": "my0s187c9x1o04", "url": "https://arxiv.org/abs/2604.18283"},
        {"response_id": "fetch_failed_403", "url": "https://www.sciencedirect.com/science/article/pii/0304397581900700"},
        {"response_id": "fetch_failed_429", "url": "https://api.crossref.org/works/10.1016/0024-3795(71)90009-7"},
    ],
}


def build_sources() -> dict:
    return {
        "primary": [
            {
                "key": "ALDER_STRASSEN_1981",
                "authors": "A. Alder, V. Strassen",
                "title": "On the algorithmic complexity of associative algebras",
                "venue": "Theoretical Computer Science 15(2) (1981) 201-211",
                "doi": "10.1016/0304-3975(81)90070-0",
                "url": "https://doi.org/10.1016/0304-3975(81)90070-0",
                "provenance": "Crossref metadata response my0rx88tpumqf0; publisher page fetch returned HTTP 403; theorem statement also in search response my0rpm1yjfxpcu.",
                "used": (
                    "Theorem: R(A) >= 2 dim(A) - t(A) for a finite-dimensional associative "
                    "algebra A (tensor rank / bilinear complexity lower bound, t(A) maximal "
                    "two-sided ideals).  Cited for the internal algebra multiplication tensors; "
                    "no exact rank beyond this lower bound is claimed without an upper bound."
                ),
            },
            {
                "key": "STRASSEN_1969",
                "authors": "Volker Strassen",
                "title": "Gaussian elimination is not optimal",
                "venue": "Numerische Mathematik 13 (1969) 354-356",
                "doi": "10.1007/BF02165411",
                "url": "https://doi.org/10.1007/BF02165411",
                "provenance": "Crossref metadata response my0rx885jh4ow1; cited also via CVZ/round17 committed lanes.",
                "used": "Rank decomposition R(M_2) <= 7 (explicit 7-term algorithm for 2x2 matrix multiplication).",
            },
            {
                "key": "WINOGRAD_1971",
                "authors": "S. Winograd",
                "title": "On multiplication of 2 x 2 matrices",
                "venue": "Linear Algebra and its Applications 4 (1971) 381-388",
                "doi": "10.1016/0024-3795(71)90009-7",
                "url": "https://doi.org/10.1016/0024-3795(71)90009-7",
                "provenance": "DOI and metadata appear in the Crossref reference list of Alder-Strassen (response my0rx88tpumqf0) and committed round17_isospectral notes; direct Crossref fetch was rate-limited (HTTP 429).",
                "used": "Lower bound R(M_2) >= 7; together with Strassen 1969 gives R(M_2) = 7 exactly.",
            },
            {
                "key": "STRASSEN_1988",
                "authors": "Volker Strassen",
                "title": "The asymptotic spectrum of tensors",
                "venue": "Journal fuer die reine und angewandte Mathematik 384 (1988) 102-152",
                "doi": "10.1515/crll.1988.384.102",
                "url": "https://doi.org/10.1515/crll.1988.384.102",
                "provenance": "Crossref metadata response my0s18btru8hhh; constructions used via CVZ and committed sibling data.",
                "used": (
                    "Asymptotic spectrum framework; gauge/support spectral points; M_2 asymptotic "
                    "rank R~(M_2)=2^omega (with Strassen 1969 upper and asymptotic sum inequality) "
                    "and asymptotic subrank Q~(M_2)=4 as cited in committed round17_balcon data."
                ),
            },
            {
                "key": "GORDIENKO_SCHNABEL_2018",
                "authors": "Alexey Gordienko, Ofir Schnabel",
                "title": "On weak equivalences of gradings",
                "version": "arXiv:1704.07170v2 (11 May 2018)",
                "url": "https://arxiv.org/abs/1704.07170",
                "provenance": "Full PDF fetch response my0rqjnshezg4e, Section 2.1 p. 4.",
                "used": (
                    "Standard definitions of normalised 2-cocycle, twisted group algebra "
                    "F^sigma G with basis u_g u_h = sigma(g,h) u_{gh}, H^2(G,F^times), "
                    "alternating bicharacter beta(g,h)=sigma(g,h)sigma(h,g)^{-1} on finite "
                    "abelian G, and the semisimple Artin-Wedderburn decomposition over an "
                    "algebraically closed field when char F does not divide |G|.  Their "
                    "graded-isomorphism/criterion results are not used; the small Wedderburn "
                    "decompositions here are verified directly by explicit matrix/character "
                    "certificates."
                ),
            },
            {
                "key": "CVZ_2018",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "provenance": "Abstract fetch response my0rpvpm7ofn59; full PDF response my0rq7oka6kxhx.",
                "used": (
                    "Section 1.1 restriction preorder, subrank Q, asymptotic subrank Q~ and "
                    "asymptotic rank R~; Section 1.2 Theorem 1.1 (spectral theorem), Example 1.4 "
                    "(gauge points), Proposition 1.6 (Q~=min, R~=max over spectral points), "
                    "Remark 1.7 (Q~,R~ are not universal spectral points); Section 3 "
                    "Theorem 3.30/Corollary 3.31 (singleton quantum functionals are universal "
                    "spectral points); Section 5 Corollary 5.7 (asymptotic slice rank over C). "
                    "Used as the definitional/asymptotic-spectrum frame; no new theorem of CVZ "
                    "is claimed as newly proved."
                ),
            },
            {
                "key": "KLEINBERG_2016",
                "authors": "Robert Kleinberg",
                "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
                "version": "arXiv:1605.08416v1 (26 May 2016)",
                "url": "https://arxiv.org/abs/1605.08416",
                "provenance": "Abstract fetch response my0rpvm5wpeggk; full PDF response my0rq6o8ddapbj.",
                "used": (
                    "Definition 1 (tri-colored sum-free set in abelian H: a_i+b_j+c_k=0 iff "
                    "i=j=k); Definition 2 (perfectly matched sequence); Theorem 1 (target set "
                    "<= 3 dim L_{n,d}, d=floor((p-1)n/3); p=2 gives <= 6 C(m,floor(m/3))); "
                    "Section 3 lower bound > C(m,floor(m/3)) * 2^{-sqrt(16m/3)} for sufficiently "
                    "large m.  Explicitly conditional external premiss; independently reproduced "
                    "in committed round17_tcsf/round17_tcsf_audit and round17_pauli/round17_balcon."
                ),
            },
            {
                "key": "VZ_2026",
                "authors": "Jeroen Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "version": "arXiv:2611.34664v1 (25 Nov 2026)",
                "url": "https://arxiv.org/abs/2611.34664",
                "provenance": "Abstract fetch response my0s18blzqxq9l; unrefereed preprint.",
                "used": (
                    "Abstract context: asymptotic spectrum at any fixed tensor is a closed interval "
                    "and laminar/non-crossing quantum functionals are spectral.  Cited as committed "
                    "sibling context; no explicit values used from it."
                ),
            },
            {
                "key": "BCFLN_2026",
                "authors": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "url": "https://arxiv.org/abs/2604.18283",
                "provenance": "Abstract fetch response my0s187c9x1o04; unrefereed preprint.",
                "used": (
                    "Abstract context only: upper/lower quantum functionals generally differ for "
                    "higher-order tensors, laminar weightings extend spectral points.  Cited in "
                    "the class-K scope statement; no values used."
                ),
            },
        ],
        "committed_sibling_data_as_text_only": [
            "round17_pauli notes/claims/data: T_trivial/T_pauli profiles [4,4,16,4,16,4,4], PT rank 4 vs 16, R=b=R~=16, twisted algebras C^4/M_2, monomial subrank bounds, class-K blindness.",
            "round17_fourparty_nonflat notes/claims/data: twisted order-4 cocycle pair LU rescaled/alternating C^4, genuine pauli M_2 pair, 16 cocycles, 8 +-1 gauge classes, PT split 8/8, rectangle family, class-K blindness.",
            "round17_isospectral notes/claims/data: group tensors T_G=sum_{abcd=e}|a,b,c,d> (support d^3, distinct from this lane's duplicated-output T_{G,alpha}), D4/Q8 isospectrality, 1-uniform restriction rigidity lemma, Alder-Strassen rank 11 for C[D4].",
            "round17_balcon notes/claims/data: master table A_trivial/A_pauli, Q~(M_2)=4, R~(M_2)=2^omega, Kleinberg conditional constants 2^{2H_2(1/3)}=(729/16)^{1/3}, Q_M partial functionals, GP1-GP7 open status.",
            "round17_endpoint_exact/round17_k4_subrank notes/claims/data: Q(T_trivial)=2, Q(T_pauli) in [2,3], K_4 endpoints, interval conventions.",
            "round16_euclidean_chart notes/claims/data: Round-16 Euclidean geometric-price convention H(T;x)=W(S) log_2 F_S(T) with a universal spectral point F_S (read as committed data).",
        ],
        "novelty_and_collisions": [
            "The twisted group algebra definitions, alternating bicharacter radical, and semisimple decomposition are standard (Gordienko-Schnabel 2018 Section 2.1; standard projective-representation theory); no priority is claimed for them.",
            "The Alder-Strassen lower bound, Strassen 7-term rank, Winograd lower bound, asymptotic spectrum/CVZ/Strassen framework, and Kleinberg tri-colored-sum-free bounds are external classical/literature results.",
            "The universal flat profile of T_{G,alpha}, the abelian partial-transpose rank formula |G|^2/|R|, the finite cocycle/algebra/invariant tables across orders 4,8,9,16, the 3-party Alder-Strassen exact rank windows, the Q(i) LU reduction of all 16 F_2^2 cocycles to two classes, the basis-dependent Fourier gauge-dependence finding, and the explicit obstruction/spectral-price ledger are lane reconstructions/extensions; no broad priority claim is made.",
            "Collision note: round17_fourparty_nonflat/round17_pauli already established the F_2^2 Pauli pair, PT rank 4 vs 16, and class-K blindness; this lane independently recomputes them and generalizes to finite groups, cocycles, projective representations, the PT rank formula, and rank-cost obstructions.  The committed round17_isospectral T_G family (support d^3) is explicitly distinguished from the duplicated-output T_{G,alpha} family (support d^2) used here.",
            "Unrefereed-preprint caveats: VZ26 arXiv:2611.34664v1 and BCFLN26 arXiv:2604.18283v2 are unrefereed 2026 preprints; Kleinberg arXiv:1605.08416v1 is an unrefereed note (independently reproduced/audited in committed sibling lanes).",
        ],
    }


def build_definitions() -> dict:
    return {
        "field_and_arithmetic": (
            "Q (integers/Fraction), GF(2)/GF(3) bit/residue linear algebra, and the cyclotomic "
            "field Q(zeta_3) = {a + b zeta_3 : a,b in Q}, zeta_3^2 = -1 - zeta_3.  No floating "
            "point, no randomness, no wall clock, no sibling-lane import."
        ),
        "group_tensor_T": (
            "For a finite group G of order d and a normalised unit-modulus 2-cocycle alpha: "
            "T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b, (a*b)^{-1}> in V^{tensor 4} "
            "with dim V = d; support size d^2."
        ),
        "algebra_tensor_A": (
            "For the same data: A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b> in "
            "V^{tensor 3}; this is the multiplication tensor of the twisted group algebra "
            "C^alpha[G] in the group basis u_a u_b = alpha(a,b) u_{ab}."
        ),
        "other_group_tensor": (
            "Distinguished from the committed round17_isospectral 4-party group tensor "
            "T_G = sum_{a,b,c in G} |a,b,c,(abc)^{-1}> of support d^3 (prior lane); here "
            "T_{G,alpha} duplicates the product output and has support d^2."
        ),
        "balanced_concise_connected": (
            "Balanced: every single-party reduction is I_{d_i}/d_i.  Concise: every singleton "
            "flattening rank equals d_i.  Connected: every nontrivial bipartition flattening "
            "rank exceeds 1 (no party-cut product factorization)."
        ),
        "flat_cut": (
            "A cut is flat when all rank nonzero eigenvalues of the normalised reduced state "
            "equal 1/rank; certified exactly by K^2 = (tr K / rank) K on each Gram component "
            "block and trace(K)=norm^2."
        ),
        "complete_labelled_profile": (
            "B(T) = (rank, flat flag, normalised nonzero eigenvalue, zero multiplicity, dim A) "
            "for every labelled nontrivial bipartition A|A^c (14 cuts for arity 4; 6 cuts for "
            "arity 3), with complement spectra equal for pure states."
        ),
        "partial_transpose_invariant": (
            "rho_{01} = Tr_{23}|T><T| (unnormalised, trace norm^2); P = rho_{01}^{T_1} "
            "partial transpose on party 1.  Under local unitaries U_0..U_3, P transforms by "
            "unitary similarity (with U_1^*), so rank(P) and charpoly(P) are local-unitary "
            "invariants and invariant under nonzero complex scalars."
        ),
        "restriction_rigidity": (
            "CORRECTED post-audit: the claimed balanced 1-uniform rigidity lemma is REFUTED "
            "by GHZ_3/GHZ_4 nonunitary invertible stabilizers (round18_algebraic_restriction "
            "R18AR-04).  PT-rank differences (and PT charpolys) give non-LU only.  Non-GL "
            "and single-copy restriction-incomparability of the 11 matched group-basis pairs "
            "are proved by the GL-invariant slice-space determinant factor pattern (R18AR-06) "
            "plus full-rank singleton restriction rigidity (R18AR-08)."
        ),
        "algebra_rank": (
            "For a finite-dimensional associative algebra A over C, R(A) denotes the tensor "
            "rank of its multiplication tensor; Alder-Strassen gives R(A) >= 2 dim A - t(A) "
            "with t(A) the number of maximal two-sided ideals (= dim centre for split semisimple A)."
        ),
        "monomial_subrank": (
            "Q_M(T) is the maximum r with a coordinate-selection box restriction <r>_k <= T; "
            "Q~_M(T)=lim_n Q_M(T^{tensor n})^{1/n} (supermultiplicative, Fekete).  For "
            "T_{F_2^r,alpha} the box matchings are exactly tri-colored sum-free sets in F_2^{r n}."
        ),
        "spectral_class_K_scope": (
            "Class K denotes cut ranks/gauge/flattening points, all CVZ lower quantum "
            "functionals E_theta for every theta (including crossing), singleton support "
            "functionals over C, and laminar upper quantum functionals where applicable "
            "(committed round17_fourparty_nonflat/round17_pauli/round17_balcon scope).  "
            "Outside K: crossing/non-laminar upper functionals (order-dependent, not spectral), "
            "exotic ALP26-type spectral points (no explicit values here), and non-spectral "
            "LU/basis invariants such as PT rank."
        ),
        "declared_caps": {
            "groups_certified": ["C4 (order 4)", "F_2^2 (order 4)", "F_2^3 (order 8)",
                                 "D4 (order 8)", "Q8 (order 8)", "F_2^4 (order 16)",
                                 "Z_3^2 (order 9)"],
            "max_4party_support": 256,
            "max_3party_support": 256,
            "labelled_cuts_per_tensor_4party": 14,
            "labelled_cuts_per_tensor_3party": 6,
            "cut_gram_component_block_max_size": 16,
            "pt_direct_matrix_max_dimension": 64,
            "pt_block_size_max": 16,
            "pt_charpoly_max_degree": 16,
            "f2_cocycle_enumeration_r": {"2": 16, "3": 1024,
                                         "4": "not enumerated (2^21); rank/kernel/alloc counts exact"},
            "alternating_form_counts_r": {"2": 2, "3": 8, "4": 64},
            "algebra_matrix_max_size": 4,
            "algebra_center_system_rows_max": 256,
            "fourier_transform_max_label_dimension": 9,
            "monomial_box_exhaustive_max_order": 4,
            "notes": "Bounded exact computations certify finite facts only; no finite cap is promoted to an unbounded/asymptotic theorem.",
        },
    }


def _cut_summary(report: dict, canonical_only: bool = False):
    masks = core.canonical_masks(report["arity"]) if canonical_only else list(range(1, (1 << report["arity"]) - 1))
    out = []
    for m in masks:
        c = report["cuts"][str(m)]
        out.append({
            "mask": m,
            "rank": c["rank"],
            "flat": c["flat"],
            "normalized_nonzero_eigenvalue": c["normalized_nonzero_eigenvalue"],
            "zero_multiplicity": c["zero_multiplicity"],
            "dim_left": c["dim_left"],
            "flat_square_identity_ok": c["flat_square_identity_ok"],
            "trace_equals_norm_sq": c["trace_equals_norm_sq"],
            "computed_on_complement_mask": c.get("computed_on_complement_mask"),
        })
    return out


def T_SPECS():
    return [
        {"key": "T_C4_trivial", "group": "C4", "order": 4, "cocycle": "trivial",
         "field": "Q", "abelian": True, "dims": (4, 4, 4, 4), "pt_add": "mod4",
         "build": core.tensor_T_cyclic4, "algebra_key": "alg_C4_trivial"},
        {"key": "T_F2_2_trivial", "group": "F_2^2", "order": 4, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (4, 4, 4, 4), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(2, 0), "algebra_key": "alg_F2_2_trivial"},
        {"key": "T_F2_2_pauli", "group": "F_2^2", "order": 4, "cocycle": "k=1 nondegenerate Pauli",
         "field": "Q", "abelian": True, "dims": (4, 4, 4, 4), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(2, 1), "algebra_key": "alg_F2_2_k1"},
        {"key": "T_F2_3_trivial", "group": "F_2^3", "order": 8, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (8, 8, 8, 8), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(3, 0), "algebra_key": "alg_F2_3_trivial"},
        {"key": "T_F2_3_k1", "group": "F_2^3", "order": 8, "cocycle": "k=1 rank-2 alternating",
         "field": "Q", "abelian": True, "dims": (8, 8, 8, 8), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(3, 1), "algebra_key": "alg_F2_3_k1"},
        {"key": "T_D4_trivial", "group": "D_4", "order": 8, "cocycle": "trivial",
         "field": "Q", "abelian": False, "dims": (8, 8, 8, 8), "pt_add": None,
         "build": lambda: core.tensor_T_nonabelian(core.mul_d4,
             [core.group_inverse(core.mul_d4, 8, i) for i in range(8)], 8),
         "algebra_key": "alg_D4_trivial"},
        {"key": "T_Q8_trivial", "group": "Q_8", "order": 8, "cocycle": "trivial",
         "field": "Q", "abelian": False, "dims": (8, 8, 8, 8), "pt_add": None,
         "build": lambda: core.tensor_T_nonabelian(core.mul_q8,
             [core.group_inverse(core.mul_q8, 8, i) for i in range(8)], 8),
         "algebra_key": "alg_Q8_trivial"},
        {"key": "T_F2_4_trivial", "group": "F_2^4", "order": 16, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (16, 16, 16, 16), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(4, 0), "algebra_key": "alg_F2_4_trivial"},
        {"key": "T_F2_4_k1", "group": "F_2^4", "order": 16, "cocycle": "k=1 rank-2 alternating",
         "field": "Q", "abelian": True, "dims": (16, 16, 16, 16), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(4, 1), "algebra_key": "alg_F2_4_k1"},
        {"key": "T_F2_4_k2", "group": "F_2^4", "order": 16, "cocycle": "k=2 nondegenerate",
         "field": "Q", "abelian": True, "dims": (16, 16, 16, 16), "pt_add": "xor",
         "build": lambda: core.tensor_T_f2(4, 2), "algebra_key": "alg_F2_4_k2"},
        {"key": "T_Z3_2_trivial", "group": "Z_3^2", "order": 9, "cocycle": "trivial",
         "field": "QZ3", "abelian": True, "dims": (9, 9, 9, 9), "pt_add": "mod3x3",
         "build": lambda: core.tensor_T_z3(False), "algebra_key": "alg_Z3_2_trivial"},
        {"key": "T_Z3_2_nondeg", "group": "Z_3^2", "order": 9, "cocycle": "nondegenerate F_3 cocycle",
         "field": "QZ3", "abelian": True, "dims": (9, 9, 9, 9), "pt_add": "mod3x3",
         "build": lambda: core.tensor_T_z3(True), "algebra_key": "alg_Z3_2_nondeg"},
    ]


def A_SPECS():
    return [
        {"key": "A_C4_trivial", "group": "C4", "order": 4, "cocycle": "trivial",
         "field": "Q", "abelian": True, "dims": (4, 4, 4),
         "build": core.tensor_A_cyclic4, "algebra_key": "alg_C4_trivial"},
        {"key": "A_F2_2_trivial", "group": "F_2^2", "order": 4, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (4, 4, 4),
         "build": lambda: core.tensor_A_f2(2, 0), "algebra_key": "alg_F2_2_trivial"},
        {"key": "A_F2_2_pauli", "group": "F_2^2", "order": 4, "cocycle": "k=1 Pauli M_2",
         "field": "Q", "abelian": True, "dims": (4, 4, 4),
         "build": lambda: core.tensor_A_f2(2, 1), "algebra_key": "alg_F2_2_k1"},
        {"key": "A_F2_3_trivial", "group": "F_2^3", "order": 8, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (8, 8, 8),
         "build": lambda: core.tensor_A_f2(3, 0), "algebra_key": "alg_F2_3_trivial"},
        {"key": "A_F2_3_k1", "group": "F_2^3", "order": 8, "cocycle": "k=1 M_2+M_2",
         "field": "Q", "abelian": True, "dims": (8, 8, 8),
         "build": lambda: core.tensor_A_f2(3, 1), "algebra_key": "alg_F2_3_k1"},
        {"key": "A_D4_trivial", "group": "D_4", "order": 8, "cocycle": "trivial",
         "field": "Q", "abelian": False, "dims": (8, 8, 8),
         "build": lambda: core.tensor_A_nonabelian(core.mul_d4, 8),
         "algebra_key": "alg_D4_trivial"},
        {"key": "A_Q8_trivial", "group": "Q_8", "order": 8, "cocycle": "trivial",
         "field": "Q", "abelian": False, "dims": (8, 8, 8),
         "build": lambda: core.tensor_A_nonabelian(core.mul_q8, 8),
         "algebra_key": "alg_Q8_trivial"},
        {"key": "A_F2_4_trivial", "group": "F_2^4", "order": 16, "cocycle": "k=0 trivial",
         "field": "Q", "abelian": True, "dims": (16, 16, 16),
         "build": lambda: core.tensor_A_f2(4, 0), "algebra_key": "alg_F2_4_trivial"},
        {"key": "A_F2_4_k1", "group": "F_2^4", "order": 16, "cocycle": "k=1 M_2^4",
         "field": "Q", "abelian": True, "dims": (16, 16, 16),
         "build": lambda: core.tensor_A_f2(4, 1), "algebra_key": "alg_F2_4_k1"},
        {"key": "A_F2_4_k2", "group": "F_2^4", "order": 16, "cocycle": "k=2 M_4",
         "field": "Q", "abelian": True, "dims": (16, 16, 16),
         "build": lambda: core.tensor_A_f2(4, 2), "algebra_key": "alg_F2_4_k2"},
        {"key": "A_Z3_2_trivial", "group": "Z_3^2", "order": 9, "cocycle": "trivial",
         "field": "QZ3", "abelian": True, "dims": (9, 9, 9),
         "build": lambda: core.tensor_A_z3(False), "algebra_key": "alg_Z3_2_trivial"},
        {"key": "A_Z3_2_nondeg", "group": "Z_3^2", "order": 9, "cocycle": "nondegenerate M_3",
         "field": "QZ3", "abelian": True, "dims": (9, 9, 9),
         "build": lambda: core.tensor_A_z3(True), "algebra_key": "alg_Z3_2_nondeg"},
    ]


def _pt_add_fn(name):
    if name == "mod4":
        return core.mod_add_group(4)
    if name == "xor":
        return lambda a, b: a ^ b
    if name == "mod3x3":
        return core.z3_add_encoded
    return None


def build_group_models() -> dict:
    models = {}
    # C4
    models["C4"] = core.check_group_model(core.mod_add_group(4), 4)
    models["C4"]["operation"] = "addition mod 4"
    # F_2^r
    for r in (2, 3, 4):
        d = 1 << r
        models["F_2^%d" % r] = core.check_group_model(lambda a, b: a ^ b, d)
        models["F_2^%d" % r]["operation"] = "bitwise XOR on %d bits" % r
    # D4, Q8
    models["D_4"] = core.check_group_model(core.mul_d4, 8)
    models["D_4"]["operation"] = "r^k s^e with s r s = r^{-1}"
    models["Q_8"] = core.check_group_model(core.mul_q8, 8)
    models["Q_8"]["operation"] = "quaternion units +/-1,+/-i,+/-j,+/-k"
    # Z3^2
    models["Z_3^2"] = core.check_group_model(core.z3_add_encoded, 9)
    models["Z_3^2"]["operation"] = "coordinatewise addition mod 3"
    return models


def compute_profiles():
    profiles_T = {}
    profiles_A = {}
    for spec in T_SPECS():
        T = spec["build"]()
        rep = core.full_labelled_cut_report(T, spec["dims"], spec["field"])
        flags = core.balanced_concise_connected_report(rep, spec["dims"])
        profiles_T[spec["key"]] = {"spec": spec, "tensor": T, "report": rep, "flags": flags}
    for spec in A_SPECS():
        A = spec["build"]()
        rep = core.full_labelled_cut_report(A, spec["dims"], spec["field"])
        flags = core.balanced_concise_connected_report(rep, spec["dims"])
        profiles_A[spec["key"]] = {"spec": spec, "tensor": A, "report": rep, "flags": flags}
    return profiles_T, profiles_A


def build_group_tensor_profiles(profiles_T, profiles_A) -> dict:
    out_T = {}
    for key, item in profiles_T.items():
        spec = item["spec"]
        rep = item["report"]
        cuts = _cut_summary(rep, canonical_only=False)
        out_T[key] = {
            "group": spec["group"],
            "order": spec["order"],
            "cocycle": spec["cocycle"],
            "field": spec["field"],
            "abelian": spec["abelian"],
            "support_size": len(item["tensor"]),
            "norm_sq": spec["order"] ** 2,
            "canonical_masks": core.canonical_masks(4),
            "canonical_ranks": core.profile_rank_signature(rep, canonical_only=True),
            "all_14_cuts": cuts,
            "complement_pair_consistent": rep["complement_pair_consistent"],
            **item["flags"],
        }
    out_A = {}
    for key, item in profiles_A.items():
        spec = item["spec"]
        rep = item["report"]
        cuts = _cut_summary(rep, canonical_only=False)
        out_A[key] = {
            "group": spec["group"],
            "order": spec["order"],
            "cocycle": spec["cocycle"],
            "field": spec["field"],
            "abelian": spec["abelian"],
            "support_size": len(item["tensor"]),
            "norm_sq": spec["order"] ** 2,
            "canonical_masks": core.canonical_masks(3),
            "canonical_ranks": core.profile_rank_signature(rep, canonical_only=True),
            "all_6_cuts": cuts,
            "complement_pair_consistent": rep["complement_pair_consistent"],
            **item["flags"],
        }
    return {"T_4party": out_T, "A_3party": out_A}


def build_cocycle_classification() -> dict:
    info2 = core.beta_map_linear_rank(2)
    info3 = core.beta_map_linear_rank(3)
    info4 = core.beta_map_linear_rank(4)
    cocs2 = core.enumerate_f2_cocycles(2)
    cocs3 = core.enumerate_f2_cocycles(3)
    dist2 = {}
    for Q in cocs2:
        rk = core.beta_rank_from_matrix(core.f2_beta_matrix_from_q(Q, 2))
        dist2[str(rk)] = dist2.get(str(rk), 0) + 1
    dist3 = {}
    for Q in cocs3:
        rk = core.beta_rank_from_matrix(core.f2_beta_matrix_from_q(Q, 3))
        dist3[str(rk)] = dist3.get(str(rk), 0) + 1
    alt2 = core.alternating_rank_counts(2)
    alt3 = core.alternating_rank_counts(3)
    alt4 = core.alternating_rank_counts(4)
    lu2 = core.lu_q_i_cocycle_classes_r2(cocs2)
    lu2_sols = core.lu_q_i_solutions_r2(cocs2)
    # r4 cocycle counts by alternating form rank (from kernel size, not enumerated)
    r4_counts = {}
    for rank_str, form_count in alt4.items():
        r4_counts[rank_str] = form_count * info4["kernel_size"]
    return {
        "F_2^2": {
            "beta_map": info2,
            "alternating_form_counts_by_rank": alt2,
            "cocycle_counts_by_beta_rank": dist2,
            "q_i_lu_reduction": {
                "total": lu2["total"],
                "solved": lu2["solved"],
                "by_beta_rank": lu2["by_beta_rank"],
                "note": "all 16 normalised +-1 cocycles reduce to base trivial or Pauli by local diagonal Q(i) unitaries tau(a)=i^{t(a)}",
            },
            "q_i_solution_flags_count": sum(1 for r in lu2_sols if r["phase_in_Q_i"]),
        },
        "F_2^3": {
            "beta_map": info3,
            "alternating_form_counts_by_rank": alt3,
            "cocycle_counts_by_beta_rank": dist3,
            "enumerated_count": len(cocs3),
        },
        "F_2^4": {
            "beta_map": info4,
            "alternating_form_counts_by_rank": alt4,
            "cocycle_counts_by_beta_rank": r4_counts,
            "enumerated_count": 0,
            "note": "2^21 cocycles not enumerated; exact counts via surjective beta map kernel size 2^15 times alternating-form counts",
        },
        "cohomology_note": (
            "H^2(F_2^r,C*) is classified by alternating bicharacters beta(a,b)=alpha(a,b)/alpha(b,a) "
            "(standard, Gordienko-Schnabel Section 2.1).  The F_2-coefficient cocycle space also has "
            "Ext/F_2-coboundary directions, so many +-1 cocycles share one C*-cohomology class; "
            "the C*-class (and hence the twisted algebra type and PT rank) depends only on beta."
        ),
    }


def _alg_specs():
    return [
        {"key": "alg_C4_trivial", "group": "C4", "order": 4, "field": "Q", "kind": "C^d",
         "alpha": [[Fraction(1)] * 4 for _ in range(4)], "mul": core.mod_add_group(4),
         "rep": "cyclic4_characters"},
        {"key": "alg_F2_2_trivial", "group": "F_2^2", "order": 4, "field": "Q", "kind": "C^d",
         "alpha": core.algebra_alpha_table_f2(2, 0), "mul": lambda a, b: a ^ b, "rep": "f2_chars",
         "r": 2},
        {"key": "alg_F2_2_k1", "group": "F_2^2", "order": 4, "field": "Q", "kind": "M_2^{oplus 1}",
         "alpha": core.algebra_alpha_table_f2(2, 1), "mul": lambda a, b: a ^ b, "rep": "pauli",
         "r": 2, "k": 1},
        {"key": "alg_F2_3_trivial", "group": "F_2^3", "order": 8, "field": "Q", "kind": "C^d",
         "alpha": core.algebra_alpha_table_f2(3, 0), "mul": lambda a, b: a ^ b, "rep": "f2_chars",
         "r": 3},
        {"key": "alg_F2_3_k1", "group": "F_2^3", "order": 8, "field": "Q", "kind": "M_2^{oplus 2}",
         "alpha": core.algebra_alpha_table_f2(3, 1), "mul": lambda a, b: a ^ b, "rep": "pauli",
         "r": 3, "k": 1},
        {"key": "alg_D4_trivial", "group": "D_4", "order": 8, "field": "Q", "kind": "C^4+M_2",
         "alpha": [[Fraction(1)] * 8 for _ in range(8)], "mul": core.mul_d4, "rep": "standard_group_algebra"},
        {"key": "alg_Q8_trivial", "group": "Q_8", "order": 8, "field": "Q", "kind": "C^4+M_2",
         "alpha": [[Fraction(1)] * 8 for _ in range(8)], "mul": core.mul_q8, "rep": "standard_group_algebra"},
        {"key": "alg_F2_4_trivial", "group": "F_2^4", "order": 16, "field": "Q", "kind": "C^d",
         "alpha": core.algebra_alpha_table_f2(4, 0), "mul": lambda a, b: a ^ b, "rep": "f2_chars",
         "r": 4},
        {"key": "alg_F2_4_k1", "group": "F_2^4", "order": 16, "field": "Q", "kind": "M_2^{oplus 4}",
         "alpha": core.algebra_alpha_table_f2(4, 1), "mul": lambda a, b: a ^ b, "rep": "pauli",
         "r": 4, "k": 1},
        {"key": "alg_F2_4_k2", "group": "F_2^4", "order": 16, "field": "Q", "kind": "M_4",
         "alpha": core.algebra_alpha_table_f2(4, 2), "mul": lambda a, b: a ^ b, "rep": "pauli",
         "r": 4, "k": 2},
        {"key": "alg_Z3_2_trivial", "group": "Z_3^2", "order": 9, "field": "QZ3", "kind": "C^d",
         "alpha": core.algebra_alpha_table_z3(False), "mul": core.z3_add_encoded, "rep": "z3_chars"},
        {"key": "alg_Z3_2_nondeg", "group": "Z_3^2", "order": 9, "field": "QZ3", "kind": "M_3",
         "alpha": core.algebra_alpha_table_z3(True), "mul": core.z3_add_encoded, "rep": "z3_clock_shift"},
    ]


def build_algebra_decompositions() -> dict:
    out = {}
    for spec in _alg_specs():
        d = spec["order"]
        field = spec["field"]
        alpha = spec["alpha"] if field == "Q" else spec["alpha"]
        assoc = core.algebra_associativity(alpha, spec["mul"], d, field)
        center = core.algebra_center_dimension(alpha, spec["mul"], d, field)
        rep_cert = None
        rep_kind = spec["rep"]
        if rep_kind == "cyclic4_characters":
            rep_cert = core.verify_cyclic4_characters()
        elif rep_kind == "f2_chars":
            chars = core.f2_character_table(spec["r"])
            rep_cert = core.verify_abelian_trivial_characters(d, lambda a, b: a ^ b, "Q", chars)
            rep_cert["kind"] = "C^d characters (Walsh)"
        elif rep_kind == "z3_chars":
            chars = core.z3_character_table()
            rep_cert = core.verify_abelian_trivial_characters(d, core.z3_add_encoded, "QZ3", chars)
            rep_cert["kind"] = "C^d characters (Z_3^2 dual)"
        elif rep_kind == "pauli":
            rep_cert = core.verify_f2_pauli_rep(spec["r"], spec["k"])
        elif rep_kind == "z3_clock_shift":
            rep_cert = core.verify_z3_nondeg_rep()
        elif rep_kind == "standard_group_algebra":
            rep_cert = {"kind": "C^4 + M_2 standard group-algebra decomposition",
                        "note": "four 1-dimensional characters and one 2-dimensional irrep; centre dim 5 checked directly"}
        window = core.alder_strassen_window(d, center["center_dim"], spec["kind"])
        expected_center = None
        if spec["kind"] == "C^d":
            expected_center = d
        elif spec["kind"].startswith("M_2^{oplus"):
            expected_center = int(spec["kind"].split("oplus ")[1].rstrip("}"))
        elif spec["kind"] in ("M_3", "M_4"):
            expected_center = 1
        elif spec["kind"] == "C^4+M_2":
            expected_center = 5
        out[spec["key"]] = {
            "group": spec["group"],
            "order": d,
            "field": field,
            "kind": spec["kind"],
            "associativity": assoc,
            "center": center,
            "expected_center_dim": expected_center,
            "center_matches_kind": center["center_dim"] == expected_center,
            "explicit_representation_certificate": rep_cert,
            "alder_strassen_rank_window": window,
        }
    return out


def build_pt_invariants(profiles_T, algebras) -> dict:
    out = {}
    for spec in T_SPECS():
        key = spec["key"]
        item = profiles_T[key]
        T = item["tensor"]
        d = spec["order"]
        rep = item["report"]
        rank_rho01 = rep["cuts"]["3"]["rank"]
        if spec["abelian"]:
            add_fn = _pt_add_fn(spec["pt_add"])
            block = core.pt_rank_block_abelian(T, d, add_fn, spec["field"])
            pt_rank = block["pt_rank"]
            block_ranks = block["block_ranks"]
        else:
            pt_rank = core.pt_rank_direct_rational(T, d)
            block_ranks = None
        # exact abelian theory |G|^2 / |R|
        theory_rank = None
        radical_size = None
        alg_key = spec["algebra_key"]
        if spec["abelian"]:
            alg = algebras[alg_key]
            kind = alg["kind"]
            if kind == "C^d":
                d_alg = 1
            elif kind.startswith("M_2^{oplus"):
                d_alg = 2
            elif kind == "M_3":
                d_alg = 3
            elif kind == "M_4":
                d_alg = 4
            else:
                d_alg = None
            if d_alg is not None:
                radical_size = d // (d_alg ** 2)
                theory_rank = (d * d) // radical_size
        charpoly = None
        if key in ("T_F2_2_trivial", "T_F2_2_pauli"):
            P = core.pt_matrix_direct_rational(T, d)
            cp = core.charpoly_faddeev_leverrier(P)
            charpoly = [core.frac_str(x) for x in cp]
        out[key] = {
            "group": spec["group"],
            "order": d,
            "field": spec["field"],
            "rank_rho01": rank_rho01,
            "pt_rank": pt_rank,
            "pt_block_ranks": block_ranks,
            "abelian_theory_radical_size_R": radical_size,
            "abelian_theory_pt_rank": theory_rank,
            "matches_abelian_formula": (pt_rank == theory_rank) if theory_rank is not None else None,
            "pt_charpoly_descending_coeffs": charpoly,
        }
    # separation pairs: same order and identical complete canonical profile, different PT rank
    specs = {s["key"]: s for s in T_SPECS()}
    keys = sorted(out.keys())
    separated = []
    unseparated_same_pt = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            if specs[k1]["order"] != specs[k2]["order"]:
                continue
            r1 = core.profile_rank_signature(profiles_T[k1]["report"], True)
            r2 = core.profile_rank_signature(profiles_T[k2]["report"], True)
            if r1 != r2:
                continue
            rec = {
                "pair": [k1, k2],
                "order": specs[k1]["order"],
                "canonical_ranks": r1,
                "pt_ranks": [out[k1]["pt_rank"], out[k2]["pt_rank"]],
                "same_pt_rank": out[k1]["pt_rank"] == out[k2]["pt_rank"],
            }
            if out[k1]["pt_rank"] != out[k2]["pt_rank"]:
                separated.append(rec)
            else:
                unseparated_same_pt.append(rec)
    return {
        "per_tensor": out,
        "separated_pairs_by_pt_rank": separated,
        "same_profile_and_same_pt_rank_pairs": unseparated_same_pt,
        "verdict": (
            "Different PT rank (or charpoly) certifies non-LU up to nonzero scalars.  The claimed "
            "balanced 1-uniform rigidity upgrade to non-GL is REFUTED by R18AR-04; non-GL and "
            "single-copy restriction-incomparability of the 11 matched pairs use the R18AR-06 "
            "slice-determinant GL invariant and R18AR-08 full-rank singleton rigidity."
        ),
    }


def build_rank_ledger(profiles_T, profiles_A, algebras) -> dict:
    out_T = {}
    for spec in T_SPECS():
        key = spec["key"]
        item = profiles_T[key]
        d = spec["order"]
        rep = item["report"]
        crossing = rep["cuts"]["5"]["rank"]
        support = len(item["tensor"])
        out_T[key] = {
            "order": d,
            "support_upper_bound": support,
            "crossing_2_2_flattening_rank": crossing,
            "tensor_rank_exact": d * d,
            "border_rank_exact": d * d,
            "asymptotic_rank_exact": d * d,
            "rank_equals_support_and_crossing": support == crossing == d * d,
            "proof_scope": "support bound and crossing flattening rank coincide at d^2; same argument in every tensor power T^{tensor n} on G^n (support d^{2n}, crossing flattening full rank d^{2n}) gives R~ = d^2 exactly",
        }
    out_A = {}
    for spec in A_SPECS():
        key = spec["key"]
        item = profiles_A[key]
        d = spec["order"]
        alg = algebras[spec["algebra_key"]]
        win = alg["alder_strassen_rank_window"]
        out_A[key] = {
            "order": d,
            "support_size": len(item["tensor"]),
            "algebra_kind": alg["kind"],
            "algebra_rank_window": win,
            "trivial_diagonal_rank_d": d,
            "single_copy_rank_gap_lower_vs_trivial": win["alder_strassen_lower"] - d,
        }
    # exact tensor powers for d=4 representatives
    power_checks = {}
    for name, T, d in (
        ("T_C4_trivial", core.tensor_T_cyclic4(), 4),
        ("T_F2_2_trivial", core.tensor_T_f2(2, 0), 4),
        ("T_F2_2_pauli", core.tensor_T_f2(2, 1), 4),
    ):
        power_checks[name] = core.tensor_power_support_check_T(T, d)
    return {
        "T_4party": out_T,
        "A_3party": out_A,
        "tensor_power_support_checks_d4": power_checks,
    }


def build_fourier_invariants(profiles_T) -> dict:
    canonical = {}
    for key, r, nondeg in (
        ("T_F2_2_trivial", 2, False),
        ("T_F2_2_pauli", 2, True),
        ("T_F2_3_trivial", 3, False),
        ("T_F2_3_k1", 3, True),
    ):
        canonical[key] = core.fourier_support_f2(profiles_T[key]["tensor"], r)
    for key, nondeg in (("T_Z3_2_trivial", False), ("T_Z3_2_nondeg", True)):
        canonical[key] = core.fourier_support_z3(profiles_T[key]["tensor"], nondeg)
    # gauge-dependence check on all 16 F_2^2 cocycles
    cocs2 = core.enumerate_f2_cocycles(2)
    gauge_dist = {}
    by_beta = {}
    for Q in cocs2:
        d = 4
        T = {}
        for a in range(d):
            for b in range(d):
                c = a ^ b
                T[(a, b, c, c)] = Fraction(-1) if Q[(a, b)] else Fraction(1)
        fs = core.fourier_support_f2(T, 2)
        rk = core.beta_rank_from_matrix(core.f2_beta_matrix_from_q(Q, 2))
        gauge_dist[str(fs["support"])] = gauge_dist.get(str(fs["support"]), 0) + 1
        key = "beta_rank_%d" % rk
        by_beta.setdefault(key, {})
        by_beta[key][str(fs["support"])] = by_beta[key].get(str(fs["support"]), 0) + 1
    return {
        "canonical_representatives": canonical,
        "gauge_dependence_all_16_F2_2_cocycles": gauge_dist,
        "gauge_dependence_by_beta_rank": by_beta,
        "verdict": (
            "Fourier/Walsh support is a basis-dependent diagnostic, not a local-unitary or GL "
            "invariant: the 8 beta=0 cocycles (all LU-equivalent to trivial via Q(i) diagonal "
            "unitaries) exhibit supports 16, 64 and 256.  Canonical trivial vs Pauli/nondeg "
            "supports (16 vs 64; 64 vs 256; 81 vs 729) separate those chosen representatives "
            "but cannot replace PT/GL invariants."
        ),
    }


def build_monomial_section() -> dict:
    return {
        "kleinberg_premiss": {
            "source": "Kleinberg arXiv:1605.08416v1 (26 May 2016)",
            "definitions": "Definition 1 tri-colored sum-free set; Definition 2 perfectly matched sequence",
            "theorem": "Theorem 1: target set <= 3 dim L_{m,d}, d=floor((p-1)m/3); for p=2 < 6 C(m,floor(m/3)); Section 3 lower > C(m,floor(m/3))*2^{-sqrt(16m/3)} for sufficiently large m",
            "status": "conditional external premiss (independently reproduced/audited in committed round17_tcsf/round17_tcsf_audit)",
        },
        "equivalence": (
            "For G=F_2^r, any normalised unit-modulus cocycle alpha and all n>=1: a coordinate "
            "box diagonal matching of T_{G,alpha}^{tensor n} is exactly a tri-colored sum-free "
            "set in G^n = F_2^{r n}.  Party-0 diagonal scaling removes alpha on any matching "
            "because the first-party projection is injective; hence Q_M(T_{G,alpha}^{tensor n}) "
            "= tcsf(F_2^{r n}) is independent of alpha and of the twisted algebra."
        ),
        "constants": core.monomial_constants_report(),
        "finite_n1_box_max": {
            "F_2^1_trivial": core.monomial_box_max_n1_f2(1),
            "F_2^2_trivial": core.monomial_box_max_n1_f2(2),
        },
        "class_k_log2_rank_sums": {
            "r=2": core.class_k_log2_rank_sums(2),
            "r=3": core.class_k_log2_rank_sums(3),
        },
        "conditional_ledger": (
            "For r=2: Q~(T_trivial)=Q~(T_pauli) in [(729/16)^{1/3},4]; for r=3: in [27/4,8]; "
            "r=4: in [(531441/256)^{1/3},16]; r=1: in [3/2^{2/3},2].  The monomial lower bound "
            "equals the asymptotic monomial subrank and is identical across cocycles; no "
            "spectral point or geometric price is produced by this bound."
        ),
    }


def build_spectral_and_asymptotic(algebras) -> dict:
    return {
        "rigidity_lemma": {
            "statement": "balanced (1-uniform) nonzero tensors: any GL restriction S=(x_i A_i)T forces every A_i scalar times unitary",
            "consequence": "non-LU implies non-GL and restriction-incomparability in both directions",
            "source_status": "committed round17_isospectral/round17_fourparty_nonflat data, short trace/polar proof restated in notes",
        },
        "internal_algebra_spectra": {
            "summary": (
                "Different twisted algebras (C^d vs M_2^m vs M_4 vs M_3 vs C^4+M_2) have different "
                "single-copy multiplication rank windows (Alder-Strassen) despite identical "
                "complete labelled bipartite spectra of the associated T_{G,alpha}; this is an "
                "internal-algebra resource cost, not an asymptotic cost of T_{G,alpha}."
            ),
            "rank_windows": {k: v["alder_strassen_rank_window"] for k, v in algebras.items()},
        },
        "three_party_algebra_pair_ledger": [
            {
                "pair": ["A_F2_2_trivial (GL~ <4>_3)", "A_F2_2_pauli (GL~ M_2)"],
                "canonical_ranks": [4, 4, 4],
                "single_copy_rank": [4, 7],
                "asymptotic_subrank": ["4", "4 (Strassen Q~(M_2)=4)"],
                "asymptotic_rank": ["4", "2^omega (omega open)"],
                "asymptotic_restriction": (
                    "A_trivial <=_asympt A_pauli holds via Q~(M_2)=4; reverse "
                    "A_pauli <=_asympt A_trivial would force R~(M_2)=2^omega <= 4, hence omega=2. "
                    "Strictness/equivalence is open and tied to omega; no unconditional distinct "
                    "asymptotic restriction class is claimed."
                ),
                "status": "single-copy rank separation proved; asymptotic status open/conditional on omega",
            },
            {
                "pair": ["A_F2_3_trivial (C^8)", "A_F2_3_k1 (M_2+M_2)"],
                "canonical_ranks": [8, 8, 8],
                "single_copy_rank": [8, 14],
                "status": "exact single-copy rank gap 6 (Alder-Strassen tight); asymptotic rank/subrank open",
            },
            {
                "pair": ["A_F2_4_trivial (C^16)", "A_F2_4_k1 (M_2^4)"],
                "canonical_ranks": [16, 16, 16],
                "single_copy_rank": [16, 28],
                "status": "exact single-copy rank gap 12 (Alder-Strassen tight); asymptotic open",
            },
            {
                "pair": ["A_F2_4_trivial (C^16)", "A_F2_4_k2 (M_4)"],
                "canonical_ranks": [16, 16, 16],
                "single_copy_rank_window": [[16, 16], [31, 49]],
                "status": "rank gap proved (31>16); exact R(M_4) open; asymptotic open",
            },
            {
                "pair": ["A_Z3_2_trivial (C^9)", "A_Z3_2_nondeg (M_3)"],
                "canonical_ranks": [9, 9, 9],
                "single_copy_rank_window": [[9, 9], [17, 27]],
                "status": "rank gap proved (17>9); exact R(M_3) open; asymptotic open",
            },
            {
                "pair": ["A_D4_trivial", "A_Q8_trivial"],
                "canonical_ranks": [8, 8, 8],
                "single_copy_rank_window": [[11, 11], [11, 11]],
                "status": "same exact algebra rank 11 (C[D4]~=C[Q8]); no rank separation",
            },
        ],
        "four_party_pairs_ledger": [
            {
                "pair_class": "all T_{G,alpha} of the same order d",
                "labelled_profile": "identical flat profile [d,d,d^2,d,d^2,d,d] (and complement cuts)",
                "tensor_rank_border_asymptotic_rank": "all exactly d^2 (exact, all tensor powers)",
                "monomial_asymptotic_subrank": "identical across cocycles (F_2^r conditional constant 2^{rH_2(1/3)})",
                "status": "distinct LU/GL/single-copy restriction classes certified by PT rank; asymptotic restriction separation not proved",
            },
            {
                "pair_class": "nonabelian order-8 T_D4 vs T_Q8 trivial cocycles",
                "pt_ranks": [20, 20],
                "status": "same complete labelled profile; PT rank same; no non-LU claim by PT; algebra centres both 5 and group algebras isomorphic",
            },
            {
                "pair_class": "D4/Q8 vs F_2^3 trivial",
                "pt_ranks": [20, 8],
                "status": "same order-8 flat profile; PT separates (20 vs 8), hence non-LU/non-GL; internal algebras C^4+M_2 vs C^8",
            },
        ],
        "class_k_blindness": {
            "statement": (
                "Every pair of nonzero tensors with identical complete labelled all-cuts-flat "
                "profiles has equal class-K values: all cut ranks/gauge points, all CVZ lower "
                "quantum functionals E_theta (every theta, crossing included), all groupings, "
                "singleton support functionals over C, and laminar upper quantum functionals "
                "(where maximal-rank flat or by flat matched-pair evaluation).  Committed "
                "round17_fourparty_nonflat/round17_pauli/round17_balcon results are used as text data."
            ),
            "log2_rank_sums": {
                "r=2": core.class_k_log2_rank_sums(2),
                "r=3": core.class_k_log2_rank_sums(3),
            },
            "spectral_point_separator": "none constructed; class K blind; exotic spectral points open with no explicit values here",
            "geometric_price_separator": (
                "Under the committed Round-16 convention H(T;x)=W(S) log2 F_S(T), any class-K "
                "choice of F_S gives equal prices on matched flat-profile pairs; no separating "
                "price is exhibited."
            ),
        },
        "noncommutativity_cost_ledger": {
            "summary": (
                "Noncommutativity creates a measurable single-copy internal-algebra rank cost "
                "(Alder-Strassen; exact for C^d vs M_2^{oplus m} and C^4+M_2), but no measurable "
                "asymptotic rank/subrank cost for the associated 4-party T_{G,alpha} (exact "
                "R~=d^2 and identical cut/monomial data).  The 3-party algebra tensors show "
                "single-copy rank gaps; whether they yield asymptotic separation is open and "
                "for M_2 reduces to omega."
            ),
            "four_party_exact_asymptotic_rank_cost": 0,
            "four_party_cut_spectral_cost": 0,
            "internal_algebra_single_copy_cost_examples": {
                "F_2^2: C^4 vs M_2": "4 vs 7 (gap 3 exact; Alder-Strassen tight)",
                "F_2^3: C^8 vs M_2^2": "8 vs 14 (gap 6 exact)",
                "F_2^4: C^16 vs M_2^4": "16 vs 28 (gap 12 exact)",
                "F_2^4: C^16 vs M_4": "16 vs [31,49] (gap >=15; exact open)",
                "Z_3^2: C^9 vs M_3": "9 vs [17,27] (gap >=8; exact open)",
                "D_4/Q_8: C^8 vs C^4+M_2": "8 vs 11 (gap 3 exact)",
            },
        },
        "omega_connection": (
            "R~(M_2)=2^omega with omega>=2 open; single-copy R(M_2)=7>4.  Reverse asymptotic "
            "restriction M_2 to <4>_3 would imply omega=2; no claim of omega>2 or <2 is made.  "
            "No graph/quantum/physics interpretation is claimed."
        ),
        "open_ledger": [
            "omega>2 open; R~(M_2)=2^omega is the only suspected asymptotic separation for the Pauli algebra pair.",
            "Exact tensor ranks R(M_3), R(M_4) open beyond Alder-Strassen lower and naive/Strassen upper bounds.",
            "No unconditional asymptotic restriction separation for any connected balanced matched-spectrum pair constructed here.",
            "No universal spectral point or geometric price separating matched all-cuts-flat pairs is constructed; exotic spectral points have no explicit values.",
            "Exact Q~ of T_{G,alpha} open in the monomial interval [2^{rH_2(1/3)},d] for F_2^r; general finite abelian groups not evaluated for monomial asymptotics.",
            "Cocycles on nonabelian groups and their projective representations are only touched by trivial-cocycle D4/Q8 certificates; full nonabelian Schur-multiplier classification not claimed.",
            "Bounded caps (orders <=16, arity <=4, matrix sizes <=4, Fourier d<=9) certify finite facts only.",
        ],
        "residual_risks": [
            "Some external theorems (Alder-Strassen, Strassen, Winograd, Kleinberg, CVZ) are cited; only their exact statements and small finite consequences are used. Winograd direct fetch was rate-limited (429); metadata from Crossref reference list and committed notes.",
            "The abelian PT rank formula |G|^2/|R| is proved for finite abelian G via standard cohomology/alternating bicharacter factorization; explicit finite blocks are checked for orders 4,8,9,16. Nonabelian PT ranks (D4/Q8 trivial) are computed directly but no formula is claimed.",
            "The balanced 1-uniform rigidity lemma is REFUTED by R18AR-04; non-LU comes from PT, non-GL/incomparability from R18AR-06/08. Asymptotic restriction classes remain open.",
            "Class-K blindness is scoped: exotic/external spectral points outside K and non-laminar upper functionals are not covered; crossing upper functionals are order-dependent and not spectral points.",
            "Fourier support is basis-dependent and varies within one LU class; it must not be used as a GL/LU invariant.",
            "The F_2^4 cocycle count 2^21 is derived from exact GF(2) linear algebra (surjective beta map, kernel 2^15) and alternating-form counts, not by enumerating 2^21 cocycles; finite cocycle checks are exact for r=2 (16) and r=3 (1024).",
        ],
    }


def _check(name, ok, details):
    return {"name": name, "ok": bool(ok), "details": details}


def build_all() -> dict:
    profiles_T, profiles_A = compute_profiles()
    group_models = build_group_models()
    group_profiles = build_group_tensor_profiles(profiles_T, profiles_A)
    cocycle_cls = build_cocycle_classification()
    algebras = build_algebra_decompositions()
    rank_ledger = build_rank_ledger(profiles_T, profiles_A, algebras)
    pt = build_pt_invariants(profiles_T, algebras)
    fourier = build_fourier_invariants(profiles_T)
    monomial = build_monomial_section()
    spectral = build_spectral_and_asymptotic(algebras)

    # Run declared checks
    checks = []
    # 1 provenance / exact contract
    ok_prov = (
        len(STARTUP_WEB_SEARCH["web_search"]) >= 8
        and len(STARTUP_WEB_SEARCH["fetch_content"]) >= 8
        and all(r["response_id"] for r in STARTUP_WEB_SEARCH["web_search"])
        and all(r["response_id"] for r in STARTUP_WEB_SEARCH["fetch_content"])
    )
    checks.append(_check("startup_and_exact_contract", ok_prov,
                         {"web_search_ids": len(STARTUP_WEB_SEARCH["web_search"]),
                          "fetch_ids": len(STARTUP_WEB_SEARCH["fetch_content"])}))

    # 2 universal flat profile
    ok_prof = True
    details_prof = {}
    for key, rec in group_profiles["T_4party"].items():
        d = rec["order"]
        expected = [d, d, d * d, d, d * d, d, d]
        good = (
            rec["canonical_ranks"] == expected
            and rec["balanced"] and rec["concise"] and rec["connected"]
            and rec["complement_pair_consistent"]
            and all(c["flat"] for c in rec["all_14_cuts"])
        )
        ok_prof = ok_prof and good
        details_prof[key] = {"expected": expected, "observed": rec["canonical_ranks"], "ok": good}
    checks.append(_check("universal_flat_profile_T", ok_prof, details_prof))

    ok_profA = True
    for key, rec in group_profiles["A_3party"].items():
        d = rec["order"]
        expected = [d, d, d]
        good = (
            rec["canonical_ranks"] == expected
            and rec["balanced"] and rec["concise"] and rec["connected"]
            and rec["complement_pair_consistent"]
            and all(c["flat"] for c in rec["all_6_cuts"])
        )
        ok_profA = ok_profA and good
    checks.append(_check("universal_flat_profile_A", ok_profA,
                         {"count": len(group_profiles["A_3party"])}))

    # 3 rank / asymptotic rank and powers
    ok_rank = all(
        rec["rank_equals_support_and_crossing"]
        and rec["tensor_rank_exact"] == rec["order"] ** 2
        and rec["border_rank_exact"] == rec["order"] ** 2
        and rec["asymptotic_rank_exact"] == rec["order"] ** 2
        for rec in rank_ledger["T_4party"].values()
    )
    ok_power = all(
        rec["support_count"] == rec["expected_support"]
        and rec["distinct_keys"]
        and rec["crossing_unique_right_per_left"]
        and rec["all_coefficients_nonzero"]
        for rec in rank_ledger["tensor_power_support_checks_d4"].values()
    )
    checks.append(_check("exact_rank_border_asymptotic_rank", ok_rank and ok_power,
                         {"T_records": len(rank_ledger["T_4party"]),
                          "power_checks": len(rank_ledger["tensor_power_support_checks_d4"])}))

    # 4 cocycle classification
    c2 = cocycle_cls["F_2^2"]
    c3 = cocycle_cls["F_2^3"]
    c4 = cocycle_cls["F_2^4"]
    ok_coc = (
        c2["beta_map"]["cocycle_count"] == 16
        and c2["beta_map"]["surjective"]
        and c2["cocycle_counts_by_beta_rank"] == {"0": 8, "2": 8}
        and c2["q_i_lu_reduction"]["solved"] == 16
        and c3["beta_map"]["cocycle_count"] == 1024
        and c3["beta_map"]["surjective"]
        and c3["enumerated_count"] == 1024
        and c3["cocycle_counts_by_beta_rank"] == {"0": 128, "2": 896}
        and c4["beta_map"]["cocycle_count"] == 2 ** 21
        and c4["beta_map"]["surjective"]
        and c4["cocycle_counts_by_beta_rank"] == {"0": 32768, "2": 1146880, "4": 917504}
    )
    checks.append(_check("cocycle_classification", ok_coc,
                         {"r2": c2["beta_map"], "r3_dim": c3["beta_map"]["cocycle_dim"],
                          "r4_dim": c4["beta_map"]["cocycle_dim"]}))

    # 5 algebra decompositions
    ok_alg = True
    alg_details = {}
    for key, rec in algebras.items():
        rep = rec["explicit_representation_certificate"]
        rep_ok = True
        if rep is not None:
            if "violations" in rep:
                rep_ok = rep_ok and (rep["violations"] == 0)
            if "basis_matrix_rank" in rep:
                rep_ok = rep_ok and (rep["basis_matrix_rank"] == rec["order"])
        win = rec["alder_strassen_rank_window"]
        win_ok = win["upper"] is not None and win["alder_strassen_lower"] <= win["upper"]
        good = (
            rec["associativity"]["violations"] == 0
            and rec["center_matches_kind"]
            and rep_ok and win_ok
        )
        ok_alg = ok_alg and good
        alg_details[key] = {"center_dim": rec["center"]["center_dim"], "kind": rec["kind"],
                            "window": win, "ok": good}
    checks.append(_check("algebra_decompositions_and_rank_windows", ok_alg, alg_details))

    # 6 PT invariants
    ok_pt = True
    for key, rec in pt["per_tensor"].items():
        if rec["matches_abelian_formula"] is not None:
            ok_pt = ok_pt and rec["matches_abelian_formula"]
    ok_pt = ok_pt and len(pt["separated_pairs_by_pt_rank"]) > 0
    ok_pt = ok_pt and (pt["per_tensor"]["T_F2_2_trivial"]["pt_charpoly_descending_coeffs"]
                       != pt["per_tensor"]["T_F2_2_pauli"]["pt_charpoly_descending_coeffs"])
    checks.append(_check("partial_transpose_formula_and_separations", ok_pt,
                         {"separated_pairs": len(pt["separated_pairs_by_pt_rank"]),
                          "unseparated_same_pt": len(pt["same_profile_and_same_pt_rank_pairs"])}))

    # 7 Fourier caveat
    gd = fourier["gauge_dependence_all_16_F2_2_cocycles"]
    ok_fourier = (
        fourier["canonical_representatives"]["T_F2_2_trivial"]["support"] == 16
        and fourier["canonical_representatives"]["T_F2_2_pauli"]["support"] == 64
        and fourier["canonical_representatives"]["T_Z3_2_trivial"]["support"] == 81
        and fourier["canonical_representatives"]["T_Z3_2_nondeg"]["support"] == 729
        and len(gd) >= 2
        and "16" in gd
    )
    checks.append(_check("fourier_canonical_and_gauge_caveat", ok_fourier,
                         {"gauge_distribution": gd}))

    # 8 monomial / class K
    consts = monomial["constants"]
    ok_mono = (
        consts["1"]["c_less_than_upper"]
        and consts["2"]["c_less_than_upper"]
        and consts["3"]["c_less_than_upper"]
        and consts["4"]["c_less_than_upper"]
        and consts["3"]["exact_rational"] == "27/4"
        and monomial["finite_n1_box_max"]["F_2^2_trivial"]["max_size"] == 2
        and monomial["finite_n1_box_max"]["F_2^1_trivial"]["max_size"] == 1
        and monomial["class_k_log2_rank_sums"]["r=2"]["uniform_all_7"] == "18/7"
        and monomial["class_k_log2_rank_sums"]["r=3"]["uniform_all_7"] == "27/7"
    )
    checks.append(_check("monomial_constants_class_k", ok_mono,
                         {"box_F2_2": monomial["finite_n1_box_max"]["F_2^2_trivial"]["max_size"],
                          "constants": {k: consts[k]["cube_bracket"]["lower"] for k in sorted(consts)}}))

    # 9 asymptotic/spectral status
    ok_spec = (
        len(spectral["three_party_algebra_pair_ledger"]) >= 5
        and len(spectral["four_party_pairs_ledger"]) >= 2
        and "omega>=2 open" in spectral["omega_connection"]
        and "none constructed" in spectral["class_k_blindness"]["spectral_point_separator"]
        and "no separating price" in spectral["class_k_blindness"]["geometric_price_separator"]
        and spectral["noncommutativity_cost_ledger"]["four_party_exact_asymptotic_rank_cost"] == 0
    )
    checks.append(_check("spectral_and_asymptotic_status", ok_spec,
                         {"three_party_rows": len(spectral["three_party_algebra_pair_ledger"]),
                          "four_party_rows": len(spectral["four_party_pairs_ledger"])}))

    # 10 open ledger / residual risks
    ok_open = len(spectral["open_ledger"]) >= 5 and len(spectral["residual_risks"]) >= 4
    checks.append(_check("open_ledger_and_residual_risks", ok_open,
                         {"open": len(spectral["open_ledger"]),
                          "risks": len(spectral["residual_risks"])}))

    all_ok = all(c["ok"] for c in checks)
    return {
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": build_sources(),
        "definitions": build_definitions(),
        "group_models": group_models,
        "group_tensor_profiles": group_profiles,
        "cocycle_classification": cocycle_cls,
        "algebra_decompositions": algebras,
        "exact_rank_ledger": rank_ledger,
        "pt_invariants": pt,
        "fourier_invariants": fourier,
        "monomial_subrank": monomial,
        "spectral_and_asymptotic": spectral,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "all_checks_passed": bool(all_ok),
            "failed_checks": [c["name"] for c in checks if not c["ok"]],
            "tensor_records_4party": len(profiles_T),
            "tensor_records_3party": len(profiles_A),
            "algebra_records": len(algebras),
        },
    }
