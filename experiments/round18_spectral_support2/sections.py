"""Declared definitions, primary provenance, theorem and open ledgers.

No arithmetic is performed here; all values are declarative text/machine data
consumed by ``run_all.py``.
"""

DEFINITIONS = {
    "lane": "round18_spectral_support2",
    "owner": "round18-spectral-support2",
    "round": 18,
    "prefix": "R18SSP2-",
    "parties_and_masks": {
        "party_set": "[n] = {0,...,n-1}",
        "canonical_masks": "odd masks containing party 0, excluding the full mask; n=3: [1,3,5]; n=4: [1,3,5,7,9,11,13]",
        "singleton_mask": "party 0 -> 1; party i>0 -> full_mask XOR (1<<i)",
        "mask_order_note": "for k=3 the canonical rank order is (R_{0|12}, R_{2|01}, R_{1|02})",
    },
    "reduced_state": "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; complementary cuts have equal nonzero spectra for pure tensors; Gram on the smaller side",
    "profile_B": "complete labelled bipartition profile: for every canonical cut, the sorted normalized eigenvalue multiset of rho_A(T)",
    "orbit_closure_M": "M(T) = closure { B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }; compact nonempty, contains B(T), invariant under local GL",
    "moment_polytope_Delta": "Delta_T = pi(M(T)) = closure{ (spec rho_1(gT),...,spec rho_n(gT)) : g in prod GL(V_i) }; pi forgets non-singleton cuts; for n=3 pi is a bijection",
    "universal_spectral_point": {
        "axioms": "(S1) xi(<r>_k)=r; (S2) S<=T => xi(S)<=xi(T); (S3) xi(S (x) T)=xi(S)xi(T); (S4) xi(S (+) T)=xi(S)+xi(T)",
        "citation": "CVZ17 arXiv:1709.07851v3 Section 1.1 (a)-(d); immediate consequences: GL-invariance and homogeneity of degree 0",
    },
    "quantum_functionals": {
        "lower_E_theta": "E_theta(T) = sup_{A_1,...,A_k} H_theta((A_1 (x) ... (x) A_k) T), H_theta = sum_b theta_b H(rho_b)",
        "upper_E_theta_sup": "E^theta(T) = sup { sum_b theta_b H(lambda^(b)/n) : n>=1, isotypic projections of T^{x n} nonzero }",
        "exponential_scale": "F_theta = 2^{E_theta}, F^theta = 2^{E^theta}",
        "regularized": "R_theta(T) = sup_{n>=1} (1/n) E_theta(T^{x n}); R^theta(T) = inf_{n>=1} (1/n) E^theta(T^{x n})",
        "rank_product_M_theta": "M^theta(T) = prod_b R_b(T)^{theta_b} = 2^{sum_b theta_b log_2 R_b(T)}",
        "citations": "CVZ17 Section 1.3, Definition 3.16, Theorem 3.24, Theorem 3.30, Corollary 3.31; BCFLN26 abstract/laminar weightings; VZ26 abstract/interval theorem",
    },
    "support_functional": "Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma>, w rational; an orbit-supremum since Delta_T = pi(M(T)) and pi is surjective",
    "orbit_supremum": "F_psi(T) = sup_{mu in M(T)} psi(mu) for continuous psi; M-determined and restriction-monotone; closed under pointwise max but not under sums/products of objectives",
    "purity_orbit_supremum": "G(T) = sup_{mu in M(T)} (-sum_b p_2(mu_b)) with p_2(rho) = sum_i lambda_i^2",
    "flat_all_cuts_flat_balanced": {
        "flat_cut": "every nonzero eigenvalue of rho_b equals 1/r_b",
        "all_cuts_flat": "flat at every canonical cut",
        "balanced": "rho_i = I_{d_i}/d_i at every singleton cut",
        "concise": "singleton flattening rank equals local dimension d_i",
        "connected": "every proper nontrivial cut has rank > 1",
    },
    "slice_spaces": {
        "slice_space": "W(T) = span of (row,col) slice matrices indexed by fixed legs; dim W equals the flattening rank across the bipartition",
        "dual_slice_space": "W^perp = {Y : tr(Y^T M)=0 for all M in W}",
        "maxrank": "maxrank(W) = max{rank M : M in W}; GL-invariant and restriction-monotone (committed Derksen-Makam context)",
        "full_rank_singleton_rigidity": "if S=(x_i A_i)T with S,T concise same-format tensors (singleton flattening ranks = local dims), every A_i is invertible",
    },
    "class_K": "cut/gauge ranks R_b, minimum cut rank, rank product M^theta on flat tensors, singleton quantum functionals, support/edge functionals and laminar quantum functionals on flat tensors",
    "fields": "exact int, fractions.Fraction over Q, exact Q(zeta_3) pairs, exact prime-factorised rational Q[log_2 p] lattice with integer-power comparison; real/complex only in cited statements",
    "caps": {
        "tensor_support_max": 512,
        "gram_side_dim_max": 64,
        "charpoly_side_dim_max": 16,
        "log_compare_exponent_sum_cap": 4096,
        "slice_space_dim_max": 16,
        "dual_slice_dim_max": 8,
        "maxrank_witness_grid_cap": 81,
        "torus_filter_grid_max": 64,
        "theta_grid_denominator_max": 12,
        "support_polytope_vertex_max": 8,
        "p4_terms": 6,
        "m0_m1_filter_count_max": 48,
        "polytope_rational_grid_max": 64,
        "no_floats": True,
        "no_randomness": True,
        "no_clock": True,
        "no_sibling_imports": True,
        "grade": "exact int / Fraction / Q(zeta_3) pairs / rational Q[log_2 p] lattice only",
        "note": "bounded exact computations certify finite facts only and are never promoted to asymptotic theorems",
    },
    "no_omega_claim": "no unproved omega>2 assertion is made; all omega>2 equivalences are recorded as open/conditional only",
    "no_priority_claim": "no priority or novelty over cited authors or committed sibling lanes is claimed",
}

PRIMARY_SOURCES = {
    "CVZ17": {
        "title": "Universal points in the asymptotic spectrum of tensors",
        "authors": ["M. Christandl", "P. Vrana", "J. Zuiddam"],
        "identifier": "arXiv:1709.07851v3",
        "date": "2018-05-26",
        "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched": True,
        "fetch_response_ids": ["my10oceea28a13", "my10oeuxtn0r0y"],
        "used_labels": [
            "Section 1.1 spectral point axioms (a)-(d)",
            "Theorem 1.1 spectral theorem",
            "Example 1.4 gauge points",
            "Proposition 1.6 Q~ = min xi, R~ = max xi",
            "Definition 3.16 lower quantum functional E_theta",
            "Theorem 3.24 E_theta <= E^theta",
            "Theorem 3.30 and Corollary 3.31 singleton equality and universal spectral point",
        ],
        "caveats": "Used for definitions and cited theorem statements; exact in-lane computations are independent finite certificates.",
        "verified_ascii_snippets": [
            "Strassen named spectral points.",
            "E_theta(t) = sup_{A_1,...,A_k} H_theta((A_1 (x) ... (x) A_k) t)",
            "Theorem 3.30. Let theta in P_s(B). Then E^theta(t) = E_theta(t).",
            "Corollary 3.31. Let theta in P_s(B). Then F^theta = F_theta is a point in the asymptotic spectrum Delta(T), a universal spectral point.",
            "Q~(a) = min_{xi in Delta} phi(a)(xi)   R~(a) = max_{xi in Delta} phi(a)(xi)",
        ],
    },
    "VBCLNWZ25": {
        "title": "The moment polytope of matrix multiplication is not maximal",
        "authors": ["M. van den Berg", "V. Lysikov", "H. Nieuwboer", "M. Walter", "J. Zuiddam"],
        "identifier": "arXiv:2503.22633v1",
        "date": "2025-03-28",
        "doi": "10.48550/arXiv.2503.22633",
        "url": "https://arxiv.org/abs/2503.22633",
        "fetched": True,
        "fetch_response_ids": ["my10oceea28a13", "my10oeuxtn0r0y"],
        "used_labels": [
            "Definition 1.1 moment polytope Delta(W)",
            "Theorem 1.2 rational polytope",
            "Theorem 1.4 for every n, Delta(U_{n^2}) not subset Delta(M_n); p_c=(u_2|u_{c-1}|u_c) in Delta(U_c) and not in Delta(M_n) for n^2-n+1 < c <= n^2",
            "Theorem 1.9 asymptotic restriction does not imply moment polytope inclusion",
            "Proposition 2.7 degeneration implies moment polytope inclusion",
            "Section 1 remark Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)",
        ],
        "caveats": "Unrefereed v1 preprint; p_4 notin Delta(M_2) is an external premiss; in-lane p_4 membership in the full polytope is an independent exact certificate.",
        "verified_ascii_snippets": [
            "Theorem 1.4. For every n in N, Delta(U_{n^2}) not subset Delta(M_n).",
            "Namely, the point p_c := (u_2 | u_{c-1} | u_c) satisfies p_c in Delta(U_c) and p_c not in Delta(M_n).",
            "Theorem 1.9. There exist tensors S,T such that S <~ T and Delta(S) not subset Delta(T).",
            "if S trianglelefteq T, then Delta(S) subset Delta(T) (Proposition 2.7)",
        ],
    },
    "WDGC13": {
        "title": "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
        "authors": ["M. Walter", "B. Doran", "D. Gross", "M. Christandl"],
        "identifier": "arXiv:1208.0365v4",
        "date": "2014-11-14",
        "journal": "Science 340(6137) (2013) 1205-1208",
        "doi": "10.1126/science.1232957",
        "url": "https://arxiv.org/abs/1208.0365",
        "fetched": True,
        "fetch_response_ids": ["my10oceea28a13"],
        "used_labels": [
            "three-qubit entanglement polytopes in largest-eigenvalue coordinates",
            "W-class upper pyramid lambda_1+lambda_2+lambda_3 >= 2 inside [1/2,1]^3",
            "GHZ-class polytope = the full three-qubit polytope [1/2,1]^3",
        ],
        "caveats": "Polytope inequalities read from the published classification; all rational vertex arithmetic and support-function evaluations are performed in-lane; not re-proved from first principles.",
        "verified_ascii_snippets": [
            "For three qubits, the paper describes the W-class polytope as the upper pyramid in the space of the three largest local reduced-state eigenvalues.",
            "The GHZ-class polytope is the full region, including that pyramid.",
        ],
    },
    "BCFLN26": {
        "title": "On quantum functionals for higher-order tensors",
        "authors": ["M. Christandl", "T. C. Fraser", "I. Leigh", "H. Nieuwboer"],
        "identifier": "arXiv:2604.18283v2",
        "date": "2026-09-18",
        "doi": "10.48550/arXiv.2604.18283",
        "url": "https://arxiv.org/abs/2604.18283",
        "fetched": True,
        "fetch_response_ids": ["my10si9txtqnmr"],
        "used_labels": [
            "abstract: upper and lower quantum functionals coincide on embedded three-tensors and all laminar weightings",
            "upper quantum functional rank bound E^theta <= M^theta for laminar theta (Proposition 3.2 label carried from committed sibling text; abstract only fetched here)",
        ],
        "caveats": "Only the abstract was fetched; the Proposition 3.2 label is carried from committed sibling text and used only for the conditional upper-side flat identity; lower-side E_theta=R_theta=M^theta is proved elementarily in-lane.",
        "verified_ascii_snippets": [
            "the upper and lower quantum functionals coincide and are spectral points in Strassen's asymptotic spectrum",
            "The set is shown to include embedded three-tensors and W-like states and concerns all laminar weightings",
        ],
    },
    "VZ26": {
        "title": "The asymptotic spectrum of tensors is connected",
        "authors": ["J. Zuiddam"],
        "identifier": "arXiv:2611.34664v1",
        "date": "2026-11-25",
        "doi": "10.48550/arXiv.2611.34664",
        "url": "https://arxiv.org/abs/2611.34664",
        "fetched": True,
        "fetch_response_ids": ["my10si9txtqnmr"],
        "used_labels": [
            "abstract: the asymptotic spectrum evaluated at any fixed tensor is a closed interval",
            "abstract: laminar (non-crossing) quantum functionals; interval interpolation context",
        ],
        "caveats": "Unrefereed 2026 single-version preprint; abstract only fetched; used as context and for cited conditional statements only.",
        "verified_ascii_snippets": [
            "the asymptotic spectrum evaluated at any fixed tensor is a closed interval",
            "new results and simpler proofs of previous results regarding the asymptotic spectrum of rectangular matrix multiplication, polynomial multiplication and non-crossing (laminar) quantum functionals",
        ],
    },
    "SDW26": {
        "title": "Strassen's support functionals coincide with the quantum functionals",
        "authors": ["K. Sakabe", "M. L. Dogan", "M. Walter"],
        "identifier": "arXiv:2601.21553v2",
        "date": "2026-10-02",
        "doi": "10.48550/arXiv.2601.21553",
        "url": "https://arxiv.org/abs/2601.21553",
        "fetched": True,
        "fetch_response_ids": ["my10oceea28a13"],
        "used_labels": [
            "abstract: over complex numbers Strassen support functionals coincide with the quantum functionals",
        ],
        "caveats": "Context only; not a proof premiss in this lane.",
        "verified_ascii_snippets": [
            "we answer this question in the affirmative for tensors over complex numbers by proving that the support functionals coincide with the quantum functionals",
        ],
    },
    "ALP26": {
        "title": "The edge of the asymptotic spectrum of tensors",
        "authors": ["J. Alman", "B. Li", "K. Pratt"],
        "identifier": "arXiv:2604.01386v2",
        "date": "2026-09-27",
        "doi": "10.48550/arXiv.2604.01386",
        "url": "https://arxiv.org/abs/2604.01386",
        "fetched": True,
        "fetch_response_ids": ["my10oceea28a13"],
        "used_labels": [
            "abstract: edge support functionals are spectral points over arbitrary fields and are uniquely determined by matrix multiplication tensors",
            "abstract: existence of spectral points for higher-mode tensors beyond previously known",
        ],
        "caveats": "Context only (edge/gauge context); not a proof premiss in this lane.",
        "verified_ascii_snippets": [
            "We show that not only are these functionals spectral points, but that they are uniquely determined as spectral points by their behavior on matrix multiplication tensors.",
        ],
    },
    "DM18": {
        "title": "On non-commutative rank and tensor rank",
        "authors": ["H. Derksen", "V. Makam"],
        "identifier": "arXiv:1606.06701v1",
        "date": "2016-06-21",
        "doi": "10.1080/03081087.2017.1337058",
        "url": "https://arxiv.org/abs/1606.06701",
        "fetched": True,
        "fetch_response_ids": ["my10si9txtqnmr"],
        "used_labels": [
            "commutative maximal rank maxrank context for slice spaces",
        ],
        "caveats": "Abstract only fetched; maxrank invariant context carried from committed sibling text; no ncrank value is newly claimed in this lane.",
        "verified_ascii_snippets": [
            "On non-commutative rank and tensor rank",
        ],
    },
    "STRASSEN_CARRIED": {
        "title": "Strassen asymptotic subrank/rank values (carried metadata)",
        "authors": ["V. Strassen"],
        "identifier": "Crelle 1987/1988/1991 (carried, not re-fetched)",
        "date": "carried",
        "doi": None,
        "url": None,
        "fetched": False,
        "fetch_response_ids": [],
        "used_labels": [
            "Q~(M_2)=4 and R~(M_2)=2^omega carried via committed sibling text",
            "omega > 2 openness carried via committed sibling text",
        ],
        "caveats": "Carried unverified primary metadata not re-fetched in this lane; no omega>2 assertion and no Q~/R~ computation is claimed in-lane.",
        "verified_ascii_snippets": [],
    },
}

THEOREMS = {
    "SSP2-1": {
        "title": "Exact matched catalogue and complete labelled profile ledger",
        "status": "proved",
        "statement": (
            "Exact integer/Fraction Gram, rank, flatness, balance, concision and "
            "connectedness for 33 declared tensors (3-/4-party units, D_2-profile "
            "W_3, GHZ_3, T_sk, S_prime, OA_pm, m0/m1, K_4, A_{G,alpha} and "
            "T_{G,alpha} group-algebra families) with exact Q(zeta_3) Gram 9I_9 "
            "for A_{Z_3^2,nondeg}; exact matched profiles for all declared pairs; "
            "m0/m1 exact normalized 2|2 charpoly (x-1/8)^4 (x-1/16)^8 x^4."
        ),
    },
    "SSP2-2": {
        "title": "Lower flat-evaluation theorem and non-flat brackets",
        "status": "proved_lower_cited_upper",
        "statement": (
            "For every all-cuts-flat T and every theta: E_theta(T)=R_theta(T)=M^theta(T) "
            "= sum_b theta_b log_2 R_b(T) (elementary: rank invariance + H<=log_2 rank "
            "+ flat identity attainment).  For laminar theta additionally "
            "E^theta=R^theta=M^theta conditionally on cited BCFLN26 Prop 3.2, "
            "CVZ17 Thm 3.24 and VZ26/CVZ Thm 3.30 Cor 3.31.  For m0/m1 exact "
            "singleton-supported values E_theta=R_theta=2 and exact pair-cut "
            "brackets 7/2 <= E <= R <= log_2 12 and 37/14 <= E <= R <= 2+(3/7)log_2 3."
        ),
    },
    "SSP2-3": {
        "title": "Exact support functionals and orbit-suprema separating D_2/W_3",
        "status": "proved_conditional_on_WDGC13",
        "statement": (
            "Using the cited WDGC13 three-qubit polytopes (exact rational vertex "
            "enumeration: cube 8 vertices, W pyramid 7 vertices): Lambda_w with "
            "w=((-1,0),(-1,0),(-1,0)) has exact values -3/2 (D_2) and -2 (W_3); "
            "the uniform CVZ quantum functional E_theta has exact values 1 bit "
            "(D_2) and log_2 3 - 2/3 bits (W_3), separated since 27<32; the "
            "purity-sum orbit-supremum G has exact values -3/2 and -5/3, separated "
            "since 10>9 (grid minima confirm).  D_2 and W_3 share B(T)={(2/3,1/3)^3}."
        ),
    },
    "SSP2-4": {
        "title": "Torus/diagonal orbit regions: phase-blindness and m0/m1 witness",
        "status": "proved_finite_witness",
        "statement": (
            "The structural rank-one-block phase-isolation sufficient condition "
            "holds for T_trivial, T_pauli, T_alternating, OA_plus, OA_minus and "
            "the F_2^2 cocycle family; 16-filter n=4 diagonal grids give 0 profile "
            "differences and 0 unresolved for T_trivial/T_pauli and OA_plus/OA_minus. "
            "m0 and m1 have different supports (16 each), are not phase-equivalent, "
            "and the explicit rational diagonal filter diag(1,2,4,8) on party 3 "
            "produces exact party-0 spectra {29/68,97/340,73/340,5/68} (m0) and "
            "{133/340,133/340,37/340,37/340} (m1).  A single filter is a finite "
            "witness only and does not by itself prove the orbit-closure sets differ."
        ),
    },
    "SSP2-5": {
        "title": "Majorization and pure-corner orbit-closure no-go",
        "status": "proved",
        "statement": (
            "Every declared cut spectrum majorizes the flat vector (flat is the "
            "unique majorization minimum); the pure product corner lies in the "
            "closure of every nonzero M(T) via diagonal filters with exact bound "
            "lambda_max >= N^2/(N^2+S-1) at N=16 for 12 representative tensors "
            "including m0/m1.  Hence coordinatewise Schur-concave orbit-suprema "
            "are maximised at flat (rank-vector determined) and coordinatewise "
            "Schur-convex ones at the pure corner (format determined); matched "
            "rank-vector pairs are blind to both classes."
        ),
    },
    "SSP2-6": {
        "title": "Candidate invariant audit and rank-vector classification no-go",
        "status": "proved",
        "statement": (
            "Exact basis determinant -5 for the achievable rank vectors "
            "(2,2,1),(2,1,2),(1,2,2); the only normalized additive multiplicative "
            "functions of the 3-party rank vector are the three single-cut gauge "
            "points (one-hot solutions verified).  Exact axiom failures: arithmetic "
            "mean mult 8/3 != 25/9; sum-of-squares normalization 4 != 2 and "
            "additivity 34/3 != 6; geometric mean additivity cube 36 > 32; max mult "
            "6 != 9 and add 5 != 6; min mult 2 != 1 and add 3 != 2; M^theta mixed "
            "additivity 12 > 6+4*sqrt(2) (36 > 32) with equality iff proportional "
            "rank vectors; support size GL 2 -> 8 and monotone 1 -> 2.  All "
            "rank-vector functions are blind on matched rank-vector pairs."
        ),
    },
    "SSP2-7": {
        "title": "Exact GL-invariant separations: T_sk/S_prime and m0/m1",
        "status": "proved",
        "statement": (
            "Slice-space maxrank(W) distinguishes the matched all-cuts-flat pair "
            "T_sk/S_prime (exact 2 vs 3; skew structural upper 2 meets explicit "
            "rank-2 witness; S_prime rank-3 witness det -2).  Dual slice-space "
            "maxrank(W^perp) on cut (row=0,col=3,fixed=(1,2)) distinguishes the "
            "matched non-flat pair m0/m1 (exact 3 vs 2; common-kernel upper bounds "
            "3 and 2 meet explicit rank witnesses).  Full-rank singleton rigidity "
            "(proved) makes both pairs non-GL and single-copy restriction-"
            "incomparable; neither is an asymptotic or universal spectral-point "
            "separation."
        ),
    },
    "SSP2-8": {
        "title": "Group-algebra GL relations, p_4 and conditional moment separation",
        "status": "proved_and_conditional",
        "statement": (
            "Exact integer matrices: Walsh-Hadamard F (F^2=4I, det 16) with "
            "(F^3) A_F2^2_triv = 16 Delta_4; Wedderburn Phi (det 4) with transpose "
            "P (det -1) satisfying (Phi^3) A_F2^2_pauli then P = 4 M_2; diagonal "
            "sign gauge maps A_alt to A_triv.  Exact p_4 squared-weight certificate "
            "(weights sum 1, unique rest fibres, marginals (1/2,1/2,0,0), "
            "(1/3,1/3,1/3,0), (1/4,1/4,1/4,1/4)); conditional on cited VBCLNWZ25 "
            "Theorem 1.4 p_4 notin Delta(M_2), so Delta(Delta_4) != Delta(M_2) and "
            "by GL invariance M(A_F2^2_triv)!=M(A_F2^2_pauli); rational polytope "
            "separation (Theorem 1.2) yields a non-constructive rational w with "
            "Lambda_w differing.  No unconditional spectral separator and no "
            "omega>2 claim."
        ),
    },
    "SSP2-9": {
        "title": "Honest negative: no new universal spectral point, no matched-pair spectral separator",
        "status": "refuted_or_open",
        "statement": (
            "No new universal spectral point is constructed and no universal "
            "spectral point separator is obtained on T_trivial/T_pauli, "
            "OA_plus/OA_minus, Y_3/U_3, T_sk/S_prime, A_D4/A_Q8, A_F2^4 k1/k2 "
            "or m0/m1; conditional separation only on Delta_4/M_2 and the "
            "GL-related A_F2^2 pair.  All open items recorded in OPEN-SSP2."
        ),
    },
}

OPEN_PROBLEMS = [
    {"id": "OPEN-SSP2-1", "question": "M(T_trivial) = M(T_pauli)?"},
    {"id": "OPEN-SSP2-2", "question": "M(OA_plus) = M(OA_minus)?"},
    {"id": "OPEN-SSP2-3", "question": "M(m0) = M(m1) (orbit-closure profile equality) despite non-GL dual-slice separation?"},
    {"id": "OPEN-SSP2-4", "question": "M(Y_3) = M(U_3)?"},
    {"id": "OPEN-SSP2-5", "question": "Is there a universal spectral point separating T_sk from S_prime?"},
    {"id": "OPEN-SSP2-6", "question": "Is there a universal spectral or asymptotic separation of m0 from m1 (beyond GL invariants)?"},
    {"id": "OPEN-SSP2-7", "question": "Unconditional p_4 notin Delta(M_2), hence unconditional M(A_F2^2_triv) != M(A_F2^2_pauli), independent of arXiv:2503.22633v1?"},
    {"id": "OPEN-SSP2-8", "question": "Exact pair-cut lower quantum functional E_theta(m0) / E_theta(m1) inside [7/2, log_2 12]?"},
    {"id": "OPEN-SSP2-9", "question": "Does omega > 2 hold?  Spectral separation of Delta_4/M_2 is equivalent to omega > 2; this lane makes no omega claim."},
    {"id": "OPEN-SSP2-10", "question": "Classify non-Schur-monotone multi-cut orbit-suprema separating balanced matched flat pairs."},
]

RESIDUAL_RISKS = [
    "Reliance on unrefereed arXiv:2503.22633v1 (Theorem 1.4, Theorem 1.9, Proposition 2.7, Theorem 1.2); p_4 membership in the full polytope is exact in-lane, non-membership in Delta(M_2) is not re-proved.",
    "WDGC13 three-qubit polytope classification is cited and not re-proved; exact rational vertex enumeration and all support-function arithmetic are in-lane.",
    "BCFLN26 / VZ26 / CVZ17 upper-quantum-functional statements are cited; the upper-side flat identity is conditional, while the lower-side flat evaluation is proved elementarily in-lane.",
    "Strassen asymptotic values and omega>2 openness are carried metadata not re-fetched; no omega>2 claim is made.",
    "The 16-filter diagonal grid and the single explicit m0/m1 diagonal filter are finite witnesses; a single filter does not prove orbit-closure set inequality.",
    "Slice maxrank exact values use common-kernel / skew structural upper bounds and finite witness coefficient scans; full-rank singleton rigidity is single-copy, not asymptotic.",
    "The in-lane rank-vector classification basis covers k=3 only; the k=4 extension is cited from committed sibling MF4-1 and not re-proved here.",
    "Bounded exact computations with declared caps certify finite facts only and are never promoted to unbounded or asymptotic theorems.",
    "Committed sibling lanes are read as committed text only; no sibling module is imported, executed or edited.",
    "No priority or novelty over CVZ17, VBCLNWZ25, WDGC13, BCFLN26, VZ26, SDW26, ALP26, Derksen-Makam, Strassen or committed sibling lanes is claimed.",
    "The m0/m1 2|2 cut spectra are certified by exact normalized charpoly factorization (x-1/8)^4 (x-1/16)^8 x^4; masks 3 and 5 Gram matrices are non-diagonal but share this exact charpoly.",
    "The conditional moment-polytope separation of Delta_4/M_2 does not give an explicit separating rational support functional in-lane; existence follows non-constructively from rational-polytope separation.",
]
