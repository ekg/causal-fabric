"""Declared definitions, theorems, primary sources and open ledger for
Round-18 lane ``round18_moment_spectral``.

Everything here is data: exact strings and records consumed by
``run_all.py``.  No floats, no imports beyond the standard library.
"""

from __future__ import annotations

from typing import Any, Dict, List

DEFINITIONS: Dict[str, Any] = {
    "lane": "round18_moment_spectral",
    "prefix": "R18MOM-",
    "round": 18,
    "fields": {
        "central": "int, fractions.Fraction over Q, GF(2) bit masks, exact prime-factorised Q[log_2 p] lattice",
        "amplitudes": "rational (integer) tensor coefficients; weighted-support tokens carry rational squared weights whose positive square roots are the amplitudes",
        "spectrum": "diagonal rational Gram matrices expose exact rational eigenvalues; flat non-diagonal Grams expose (tr/rank) exactly; small non-flat Grams use exact charpoly + rational roots (side <= 6)",
        "symbology": "log2(2) is folded into a rational in displays; the exact dictionary retains every prime coefficient",
    },
    "parties": "labeled party set [n] = {0,...,n-1}; a labeled cut A is a nonempty proper subset encoded by a bit mask; canonical masks contain party 0 (n=3: [1,3,5]; n=4: [1,3,5,7,9,11,13])",
    "rho_A": "rho_A(T) = Tr_{A^c} |T><T| / <T,T>; complementary nonzero spectra agree for pure tensors (pure-tensor reciprocity, used to keep Gram sides small)",
    "B": "complete labeled bipartition profile: for every canonical cut (and hence every labeled cut) the ordered eigenvalue multiset of rho_A(T)",
    "M(T)": "M(T) = closure{ B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) } in the compact product of probability-measure spaces; nonempty and compact, contains B(T), G_GL-invariant",
    "Delta_T": "moment / entanglement polytope Delta_T = closure{ (spec rho_1(gT), ..., spec rho_n(gT)) : g in G_GL }; Delta_T = pi(M(T)) for every n, with pi forgetting the non-singleton cuts",
    "cut_rank": "r_A(T) = rank(rho_A(T)) = rank of the A-flattening of T; G_GL-invariant",
    "flat": "a cut is flat when rho_A = P_support / r_A (all nonzero eigenvalues equal); 'balanced' (1-uniform) means every singleton cut is flat with r_A = dim V_i",
    "universal_spectral_point": "normalised (xi(<n>)=n), restriction-monotone, tensor-multiplicative, direct-sum-additive map on complex tensors (CVZ Sec. 1.2; <n>_k = sum_{i<n} |i>^{x k})",
    "orbit_supremum": "F_psi(T) = sup_{mu in M(T)} psi(mu) for a continuous psi on the profile space; the CVZ lower quantum functional is E_theta(T) = sup_{mu in M(T)} sum_b theta_b H(mu_b)",
    "support_functional": "Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma> for w in Q^{d_1} x ... x Q^{d_n} (the concrete instantiation of an orbit-supremum on the polytope)",
    "renyi_orbit_supremum": "E^{(alpha)}_theta(T) = sup_{g in GL} sum_b theta_b R_alpha(rho_b(gT)), R_alpha the Renyi entropy of order alpha in bits",
    "restriction": "S <= T iff S = (A_1 (x) ... (x) A_n) T with local linear maps (possibly singular)",
    "asymptotic_restriction": "S <~ T iff S^{x n} <= T^{x (n+o(n))} as n -> infinity (Strassen/CVZ)",
    "status_labels": [
        "proved (exact argument in this lane, possibly plus exact finite certificate)",
        "independently reproduced (recomputed exact certificate agreeing with a committed sibling value)",
        "conditional (explicit cited external theorem is a premiss)",
        "open",
        "negative / refuted",
    ],
    "caps": {
        "tensor_support_max": 512,
        "gram_side_dim_max_direct": 64,
        "charpoly_side_dim_max": 6,
        "pt_matrix_dim_max": 16,
        "cocycle_enumeration_bits": 9,
        "gauge_enumeration_size": 256,
        "log_comparison_exponent_cap": 512,
        "no_floats": True,
        "no_randomness": True,
        "no_clock": True,
        "no_sibling_imports": True,
        "note": "bounded exact computations certify finite facts only; no finite scan is promoted to an asymptotic theorem",
    },
}

THEOREMS: Dict[str, Any] = {
    "MS-1": {
        "name": "Gauge-correct objects: M(T) compact, Delta_T = pi(M(T)), n=3 bijection, B is only G_U-invariant",
        "status": "proved",
        "statement": (
            "B(T) is invariant under local unitaries only: D_2 = (diag(1,2^{1/6}))^{x3} GHZ_3 = |000>+sqrt(2)|111> has profile "
            "{1/3,2/3} while GHZ_3 has {1/2,1/2}, so an invertible local filter changes B. M(T) and Delta_T are "
            "G_GL-invariant, B(T) in M(T), M(T) is compact and nonempty, and Delta_T = pi(M(T)) for every n "
            "(pi is continuous on the compact profile space). For n=3 every bipartition is a singleton cut, so pi "
            "is a bijection M(T) <-> Delta_T. The map pi is nevertheless not injective on profile points: the "
            "product |Phi>_{01} (x) |Phi>_{23} and GHZ_4 have identical one-party spectra (1/2,1/2)^4 but 2|2 "
            "cut ranks [1,4,4] versus [2,2,2]."
        ),
        "evidence": "exact certificates D2_W3, restriction_witness, population_noninjectivity; checks C02, C03, C04",
    },
    "MS-2": {
        "name": "Complete-invariant (moment hierarchy) theorem",
        "status": "proved_conditional_on_cited_convexity",
        "statement": (
            "(a) M(T) = M(S) if and only if sup_{mu in M(T)} psi = sup_{mu in M(S)} psi for every continuous psi "
            "on the compact profile space: two distinct compact subsets are separated by a continuous function, so "
            "the family of orbit-suprema is a complete invariant of M. (b) Delta_T is a compact convex polytope "
            "with rational vertices (CVZ/2503.22633v1 Theorem 1.2), hence Delta_T = Delta_S if and only if the "
            "rational linear support functionals Lambda_w agree for all w in Q^d. In particular M determines all "
            "CVZ lower quantum functionals E_theta and, for singleton theta, the upper ones (CVZ Theorem 3.30); the "
            "question 'does M determine every universal spectral point' reduces to 'is every universal spectral "
            "point an orbit-supremum (or bounded by one)'."
        ),
        "evidence": "notes.md Sec. 3; check C05; cited items recorded in primary_sources",
    },
    "MS-3": {
        "name": "Single-cut moment/Renyi collapse no-go",
        "status": "proved",
        "statement": (
            "For every cut A, every alpha in [0, inf] and every pure tensor T, sup_{g in GL} R_alpha(rho_A(gT)) = "
            "log_2 r_A(T) exactly: the marginal rank is the G_GL-invariant flattening rank, Renyi entropies are "
            "Schur-concave so the flat spectrum on r symbols is the maximiser, and the whitening filter "
            "(squared weights s_i = 1/g_i) attains it. Equivalently for power sums p_k = sum_i lambda_i^k: "
            "inf_g p_k = r^{1-k} (Jensen, equality iff flat) and sup_g p_k = 1 (attained in the closure). "
            "Consequently every single-cut orbit-supremum built from Schur-concave functionals is determined by "
            "the cut-rank vector alone and takes equal values on all matched-profile pairs: the only non-trivial "
            "geometric content of M is in multi-cut (theta with at least two cuts) trade-offs."
        ),
        "evidence": "exact certificates renyi_collapse (rational spectra, alpha=1,2,3,inf,0 and alpha=1/2 squaring), check C06",
    },
    "MS-4": {
        "name": "Restriction monotonicity of orbit-suprema, exact strictness and failure of the converse",
        "status": "proved",
        "statement": (
            "If S <= T then M(S) subseteq M(T) (any filter of S is a filter of T composed with the restricting "
            "maps), hence Delta_S subseteq Delta_T and F_psi(S) <= F_psi(T) for every continuous psi. The inclusion "
            "is strict in general: with S = |0>_0 (x) (|00>+|11>)_{12} = (|0><0|+|0><1|)(x)I(x)I applied to GHZ_3 we "
            "have S <= GHZ_3 and Delta_S strictly smaller (every filter of S has pure party-0 marginal, so "
            "(1/2,1/2,0)^3 in Delta(GHZ_3) minus Delta(S)). The converse fails: Delta-inclusion is not sufficient "
            "for restriction (2503.22633v1 Sec. 1: for tensors of a format with abc > a^2+b^2+c^2, e.g. (3,3,4), "
            "distinct generic GL-orbits share the full Kronecker polytope)."
        ),
        "evidence": "restriction_witness exact certificate; check C04; cited generic-full-polytope remark",
    },
    "MS-5": {
        "name": "n = 2 completeness theorem: Delta determines everything bipartite",
        "status": "proved",
        "statement": (
            "For bipartite tensors (n=2, i.e. matrices M): (i) rho_1 = M M^dag and rho_2 = M^dag M have equal "
            "spectra, so Delta_T = {(p,p) : p majorised by s(T)^2} is the diagonal majorisation polytope of the "
            "squared Schmidt spectrum; (ii) Delta_T = Delta_S iff the squared Schmidt spectra agree up to "
            "permutation iff GL.T = GL.S iff S <= T and T <= S; (iii) the restriction preorder on bipartite "
            "tensors is exactly the rank order, so every universal spectral point is a function f of the rank, and "
            "additivity plus multiplicativity plus normalisation force f(r) = r, i.e. the matrix rank is the only "
            "universal spectral point; (iv) therefore for n=2 the moment polytope determines every universal "
            "spectral point, the single-copy restriction preorder and the asymptotic restriction preorder. The "
            "failures collected in this lane are a genuine n >= 3 phenomenon."
        ),
        "evidence": "n2_completeness exact certificate (rational matrix, flat point attained by an explicit rational filter, forced rank table); check C07",
    },
    "MS-6": {
        "name": "Strict hierarchy and the CVZ vector does not determine the moment region",
        "status": "proved_region_level_and_conditional_tensor_level",
        "statement": (
            "(a) B does not determine the CVZ vector: D_2 and W_3 have matched profile {1/3,2/3} but uniform CVZ "
            "values 1 versus log_2 3 - 2/3 bits (gap (1/3) log_2(32/27) > 0, witness 32 > 27), and "
            "lambda = (1/2,1/2,1/2) lies in Delta(D_2) (GHZ in GL.D_2) but not in Delta(W_3) (WDGC13 W upper "
            "pyramid sum >= 2 while 3/2 < 2). The separating object is the linear support functional "
            "w = -(1,1,1): sup = -3/2 on the full three-qubit box, -2 on the pyramid. (b) The CVZ vector does not "
            "determine the moment region, already for explicit rational convex regions: P1 = {(1/2,1/2,1/2)}, "
            "P2 = conv{P1,(1,1/2,1/2)}, P3 = [1/2,1]^3 satisfy sup_{P_i} sum_b theta_b H = 1 bit for every "
            "theta in P(B) and every i, yet the rational support functionals w = e_1, e_2 separate them "
            "(1/2 vs 1 and 1/2 vs 1). (c) Tensor-level instance: Delta_4 = U_4 and M_2 have matched flat profile "
            "[4,4,4] and every CVZ quantum functional equal 2 bits, while p_4 = (u_2|u_3|u_4) lies in "
            "Delta(Delta_4) - Delta(M_2) (conditional on 2503.22633v1 Theorem 1.4)."
        ),
        "evidence": "certificates d2_w3, region_strictness, p4; checks C08, C09, C10",
    },
    "MS-7": {
        "name": "Exact pair ledger (profiles, CVZ values, algebra and rank invariants)",
        "status": "proved_exact_certificates_plus_cited_items",
        "statement": (
            "All profile ranks, flatness flags, exact spectra and CVZ values are recomputed exactly in this lane: "
            "Delta_4 and M_2 flat [4,4,4] with all CVZ values 2 bits; T_trivial/T_pauli/T_alternating matched flat "
            "[4,4,16,4,16,4,4] with CVZ values 18/7 (canonical uniform), 2 (singletons), 10/3 (2|2) bits, "
            "partial-transpose ranks of rho_01 equal to 4, 16, 4 (and 16 after the spectator filter diag(1,2,1,1) "
            "on party 2 of T_trivial, certifying that partial-transpose rank is LU-only); OA_plus/OA_minus matched "
            "maximal-rank flat [4,16,16,4,16,4,4] with CVZ 20/7 bits; Y_3 = <3>_3 and U_3 = cw_2 matched flat "
            "[3,3,3] with every CVZ value log_2 3 bits while rank(Y_3) = 3 and rank(U_3) >= 4 (3-dimensional slice "
            "space with no rank-one element, det M = -alpha(beta^2+gamma^2)); K_4 flat [4,4,16,4,4,4,4] with CVZ "
            "16/7 bits; the support-512 group tensors T_{D4}, T_{Q8} have profile [8,8,20,8,8,8,8] with mask 5 "
            "{0,2}|{1,3} non-flat and are LU-equivalent (cited committed unitary), a negative result. For the "
            "noncommutative twist family over G = F_2^2: the 16 normalised +-1 2-cocycles form a 4-dimensional "
            "F_2 space (brute-force confirmed) with 1-dimensional coboundary image and H^2 dimension 3; modulo the "
            "16 achievable local diagonal gauges they fall into exactly 2 orbits of size 8 matching the two "
            "alternating-bicharacter classes; the twisted group algebras have centre dimensions 4 (C^4, trivial "
            "and alternating) and 1 (M_2(C), Pauli). Exact integer matrices relate A_trivial to 16 Delta_4 "
            "(Walsh-Hadamard F, F^2 = 4I, det 16), A_pauli to 4 M_2 (Wedderburn Phi, det 4, composed with the "
            "transpose permutation P, det -1) and A_alternating to A_trivial (diagonal gauge)."
        ),
        "evidence": "checks C11-C16; certificates balanced_and_pt, oa, y3_u3, k4_d4_q8, cocycle_family, gl_equivalences",
    },
    "MS-8": {
        "name": "omega > 2 equivalence for the (Delta_4, M_2) pair and the asymptotic-restriction no-go",
        "status": "proved_conditional_on_cited_theorems",
        "statement": (
            "Let xi range over universal spectral points. (1) xi(U_4) = xi(<4>_3) = 4 for every xi "
            "(normalisation, CVZ Sec. 1.2); (2) xi(Delta_4) <= xi(M_2) for every xi because Delta_4 <~ M_2 "
            "(Strassen Q~(M_2) = 4); (3) the following are equivalent: omega > 2; R~(M_2) = 2^omega > 4; there is a "
            "universal spectral point xi with xi(M_2) > 4 = xi(Delta_4); M_2 is not an asymptotic restriction of "
            "Delta_4 (using R~(a) = max_xi xi(a), CVZ Proposition 1.6, and the characterisation of asymptotic "
            "restriction by spectral points, CVZ Theorem 1.1); (4) if omega = 2 then every universal spectral "
            "point takes the same value on Delta_4 and M_2, while Delta(Delta_4) != Delta(M_2) still holds "
            "(conditional on 2503.22633v1 Theorem 1.4) - so at that pair M is strictly finer than the full "
            "spectral-point value vector. (5) Asymptotic restriction does not imply moment polytope inclusion "
            "(2503.22633v1 Theorem 1.9, Example 4.4 = exactly this pair), so the map T -> Delta_T is not monotone "
            "for <~ and cannot determine the asymptotic restriction preorder."
        ),
        "evidence": "asymptotic_ledger exact arithmetic; checks C17, C18",
    },
}

PRIMARY_SOURCES: Dict[str, Any] = {
    "CVZ17": {
        "authors": "M. Christandl, P. Vrana, J. Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched": True,
        "response_ids": ["my0tsxr3razusg (abstract page, this lane)"],
        "used_labels": [
            "Theorem 1.1 (asymptotic restriction is characterised by spectral points)",
            "Example 1.4 (gauge points zeta_i(f) = dim V_i; normalisation xi(<n>) = n)",
            "Proposition 1.6 (Q~(a) = min_xi xi(a), R~(a) = max_xi xi(a))",
            "Sec. 1.3 entanglement polytope description of the quantum functionals",
            "Definition 3.15/3.16 (H_theta, E_theta)",
            "Theorem 3.30 (E^theta = E_theta for singleton-supported theta)",
            "Corollary 3.31 (F^theta = F_theta is a universal spectral point)",
        ],
        "verified_ascii_snippets": [
            "Theorem 3.30 says that for a probability vector theta supported on the singleton-versus-rest bipartitions, the upper and lower quantum functionals agree: E^theta(t)=E_theta(t)",
            "E_theta(t) = max over Delta_t of sum_i theta(i) H(r_i)",
            "Proposition 1.6 (Q~(a) = min_xi xi(a), R~(a) = max_xi xi(a))",
        ],
        "caveats": "The equality E^theta = E_theta is quoted for singleton-supported theta; for n = 3 every bipartition is a singleton cut, so it covers all theta there. Crossing (non-laminar) upper quantum functionals are order-dependent and not spectral points.",
    },
    "VBCLNWZ25": {
        "authors": "M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam",
        "title": "The moment polytope of matrix multiplication is not maximal",
        "version": "arXiv:2503.22633v1 (28 Mar 2025), unrefereed v1 preprint",
        "doi": "10.48550/arXiv.2503.22633",
        "url": "https://arxiv.org/abs/2503.22633 (abstract) and https://arxiv.org/html/2503.22633v1 (full HTML)",
        "fetched": True,
        "response_ids": ["my0tsxvf8rdzai (abstract)", "my0tszwqi23ch4 (HTML full text, read in slices)"],
        "used_labels": [
            "Definition 1.1 (moment polytope Delta(W) = {spec mu(S) : S in W})",
            "Theorem 1.2 (Delta(W) is a bounded convex polytope with rational vertices)",
            "Theorem 1.4 (Delta(U_{n^2}) not contained in Delta(M_n); p_c = (u_2|u_{c-1}|u_c) in Delta(U_c) minus Delta(M_n) for n^2-n+1 < c <= n^2)",
            "Corollary 1.5 (strict inclusion of Delta(M_n) in the Kronecker polytope)",
            "Theorem 1.6 / Corollary 1.7 (higher-order extension; PEPS expressivity)",
            "Theorem 1.9 (there are S, T with S <~ T and Delta(S) not contained in Delta(T))",
            "Proposition 2.7 (T >= T' implies Delta(T) superseteq Delta(T'))",
            "Example 4.4 (S = U_{m^2}, T = M_m; Strassen U_{m^2} <~ M_m)",
            "Corollary 4.7 (for M_{a,1,b}: restriction <=> degeneration <=> Delta inclusion <=> uniform point membership)",
            "Sec. 1 remarks: Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4); Delta(C^m^{x3}) = Delta(U_m) known for m in {2,3,4} and open for larger m; distinct generic GL-orbits share the full Kronecker polytope for formats with abc > a^2+b^2+c^2",
        ],
        "verified_ascii_snippets": [
            "Theorem 1.4 For every n in N, Delta(U_{n^2}) not contained in Delta(M_n). More generally, for every c,n, if n^2-n+1 < c <= n^2, then the point p_c = (u_2|u_{c-1}|u_c) satisfies p_c in Delta(U_c) and p_c not in Delta(M_n)",
            "Proposition 2.7. If T trianglerighteq T' then Delta(T) superseteq Delta(T')",
            "Example 4.4. We take S = U_{m^2} and T = M_m. Strassen proved that U_{m^2} <~ M_m. On the other hand, our Theorem 1.4 gives Delta(U_{m^2}) not contained in Delta(M_m)",
            "Delta(U_4) equals Delta(C^4 (x) C^4 (x) C^4)",
        ],
        "caveats": "Unrefereed v1 preprint; the non-membership p_4 not in Delta(M_2) is an external premiss, only its rational realisation p_4 in the full polytope is certified in-lane. Strassen's Q~(M_2)=4, R~(M_2)=2^omega and rank(M_2)=7 are carried from the literature, not re-proved.",
    },
    "WDGC13": {
        "authors": "M. Walter, B. Doran, D. Gross, M. Christandl",
        "title": "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
        "version": "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) (2013) 1205-1208",
        "doi": "10.1126/science.1232957",
        "url": "https://arxiv.org/abs/1208.0365",
        "fetched": True,
        "response_ids": ["my0tsyz67lkgfe (abstract page, this lane)"],
        "used_labels": [
            "three-qubit entanglement polytopes in largest-eigenvalue coordinates",
            "W-class polytope = upper pyramid lambda_1+lambda_2+lambda_3 >= 2",
            "GHZ-class polytope = the entire three-qubit polytope",
        ],
        "verified_ascii_snippets": [
            "each entanglement class is associated with a polytope of compatible local eigenvalues",
        ],
        "caveats": "The W-pyramid inequality is read from the published classification and is NOT re-proved in this lane; the Delta(GHZ_2) = full-box claim IS proved in-lane by explicit diagonal filters.",
    },
    "MOMENT": {
        "authors": "classical Hausdorff moment problem (uniqueness on a compact interval)",
        "title": "measures on a compact interval are determined by their moments",
        "version": "standard reference text (fetched open textbook chapter, course notes)",
        "doi": "n/a",
        "url": "https://www.imath.kiev.ua/~golub/ref2/The-Moment-Problem.pdf",
        "fetched": True,
        "response_ids": ["my0tsu50x47hy6 (web_search result bundle)"],
        "used_labels": ["uniqueness of the Hausdorff moment problem: equal moments plus Weierstrass density imply equal measures"],
        "verified_ascii_snippets": [
            "a finite Borel measure supported on a compact interval is uniquely determined by all its moments",
        ],
        "caveats": "Used only for the 'moment functionals determine a compact set' step; the lane's complete-invariant theorem (MS-2) is proved directly by compact-Hausdorff separation, and the moment formulation is a corollary.",
    },
    "RENYI61": {
        "authors": "A. Renyi (1961), with Faddeev-type characterisations reviewed in later sources",
        "title": "On measures of entropy and information; product additivity and Schur-concavity of Renyi entropies",
        "version": "Proc. 4th Berkeley Symp. (1961); secondary review fetched",
        "doi": "n/a",
        "url": "https://business.gwu.edu/sites/g/files/zaxdzs5326/files/downloads/Department_decision_sciences_Publicaiton_Refik-soyer_Information.pdf",
        "fetched": True,
        "response_ids": ["my0tsu50x47hy6 (web_search result bundle)"],
        "used_labels": [
            "Renyi entropy H_alpha(p) = (1/(1-alpha)) log sum p_i^alpha is additive for product distributions",
            "H_alpha is Schur-concave, maximised by the uniform distribution on its support",
        ],
        "verified_ascii_snippets": [
            "Renyi's family retains additivity for independent product distributions: H_alpha(p x q) = H_alpha(p) + H_alpha(q)",
        ],
        "caveats": "Schur-concavity is proved directly in-lane for alpha = 1 (Jensen/concavity), alpha = 2,3,4 (exact rational power sums) and alpha = 1/2 (exact squaring); the general statement is cited.",
    },
}

OPEN_PROBLEMS: List[Dict[str, Any]] = [
    {
        "id": "OPEN-M1",
        "question": "For n >= 3, does M(T) = M(S) imply xi(T) = xi(S) for every universal spectral point xi?",
        "status": "open; true for n = 2 (MS-5, proved); for n = 3 equivalent to the entanglement-polytope representation of all spectral points",
    },
    {
        "id": "OPEN-M2",
        "question": "For n >= 4, is M-equality strictly finer than Delta-equality, i.e. do two tensors exist with equal Delta and different 2|2 cut measures?",
        "status": "open; only profile-point non-injectivity of pi is proved (product-of-Bells vs GHZ_4)",
    },
    {
        "id": "OPEN-M3",
        "question": "M(Y_3) = M(U_3)?",
        "status": "open; matched flat [3,3,3] profile, equal CVZ vector log_2 3, non-GL (rank 3 vs >= 4)",
    },
    {
        "id": "OPEN-M4",
        "question": "M(T_trivial) = M(T_pauli)?",
        "status": "open; matched flat profile and equal CVZ values, non-LU (PT ranks 4 vs 16); non-GL by R18AR-06/08 determinant+singleton rigidity (balanced-rigidity lemma refuted R18AR-04)",
    },
    {
        "id": "OPEN-M5",
        "question": "M(OA_plus) = M(OA_minus)?",
        "status": "open; matched maximal-rank flat profile, equal CVZ 20/7 bits",
    },
    {
        "id": "OPEN-M6",
        "question": "Does an explicit universal spectral point separate Delta_4 from M_2, equivalently is omega > 2?",
        "status": "open; the two are proved equivalent (MS-8); no spectral point is constructed",
    },
    {
        "id": "OPEN-M7",
        "question": "Are there non-entropic orbit-suprema that are universal spectral points (restriction-monotone, multiplicative, additive), i.e. is the CVZ entropy family exhaustive inside the orbit-supremum class?",
        "status": "open; single-cut Schur-concave families collapse to cut ranks (MS-3) and are not multiplicative",
    },
    {
        "id": "OPEN-M8",
        "question": "Exact coherent Q~(T_trivial), Q~(T_pauli) inside [(729/16)^(1/3), 4] and non-cut spectral points",
        "status": "open; Q~ is not a spectral point (fails multiplicativity)",
    },
]

RESIDUAL_RISKS: List[str] = [
    "Reliance on the unrefereed v1 preprint arXiv:2503.22633 (Theorem 1.4 for p_4 not in Delta(M_2), Theorem 1.9, Example 4.4); p_4 membership in the full polytope is exact in-lane, the non-membership is not re-proved.",
    "Strassen's Q~(M_2) = 4, R~(M_2) = 2^omega and rank(M_2) = 7 are carried from the literature (not re-proved here); the omega > 2 equivalence is conditional on them.",
    "The WDGC13 W-class pyramid inequality lambda_1+lambda_2+lambda_3 >= 2 is read from the published classification, not re-proved; the GHZ_2 full-box claim and the concavity evaluation of the CVZ value on the pyramid are proved in-lane.",
    "The region-level strictness certificate MS-6(b) is a statement about explicit rational convex spectral regions; it is NOT a realised tensor pair. The tensor-level instance is conditional on 2503.22633v1 Theorem 1.4.",
    "The D_4/Q_8 local-unitary equivalence is cited from committed Round-17 text and not recomputed; only the profiles, ranks, flatness pattern and the negative status are recomputed here.",
    "rank(U_3) = 4 over C is cited (committed Round-17 Q(i) decomposition and border-rank computation); this lane proves rank(U_3) >= 4 and rank(Y_3) = 3 exactly, which already gives non-GL.",
    "All finite certificates are bounded (support <= 512, Gram side <= 64, charpoly side <= 6, cocycle enumeration over 9 free bits, gauge enumeration over 256 tuples) and certify finite facts only; no finite scan is promoted to an asymptotic theorem.",
    "The complete-invariant theorem MS-2 is a structural statement about the family of orbit-suprema; it does not produce new spectral points and does not settle OPEN-M1.",
    "No priority or novelty over CVZ, Strassen, WDGC13, 2503.22633, the classical moment problem, Renyi/Faddeev or committed sibling lanes is claimed.",
]
