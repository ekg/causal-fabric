"""Declared definitions, theorems, primary sources and open ledger for
Round-18 wave-4 lane ``round18_moment_asymptotic``.

Everything here is data: exact strings and records consumed by
``run_all.py``.  No floats, no imports beyond the standard library.
"""

from __future__ import annotations

from typing import Any, Dict, List

DEFINITIONS: Dict[str, Any] = {
    "lane": "round18_moment_asymptotic",
    "prefix": "R18MAS-",
    "round": 18,
    "fields": {
        "central": "int, fractions.Fraction over Q, GF(2) bit masks, exact Gaussian integers for mu_4 gauges, exact prime-factorised Q[log_2 p] lattice",
        "amplitudes": "rational tensor coefficients; weighted-support moment tokens carry rational squared weights whose positive square roots are the amplitudes",
        "spectrum": "diagonal rational Grams expose rational eigenvalues; flat non-diagonal Grams expose (tr/rank) via G^2 r = tr G; no floating point is used anywhere",
        "symbology": "log2(2) is folded into the rational part in displays; the exact dictionary keeps every prime coefficient",
    },
    "parties": "labeled party set [n] = {0,...,n-1}; a labeled cut A is a nonempty proper subset encoded by a bit mask; canonical masks contain party 0 (n=2: [1]; n=3: [1,3,5]; n=4: [1,3,5,7,9,11,13])",
    "rho_A": "rho_A(T) = Tr_{A^c} |T><T| / <T,T>; complementary nonzero spectra agree for pure tensors",
    "B": "complete labeled bipartition profile: for every canonical cut the ordered eigenvalue multiset of rho_A(T)",
    "M(T)": "M(T) = closure{ B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) } in the compact product of probability-measure spaces; nonempty and compact, contains B(T), G_GL-invariant",
    "Delta_T": "moment / entanglement polytope Delta_T = closure{ (spec rho_1(gT), ..., spec rho_n(gT)) : g in G_GL }; Delta_T = pi(M(T))",
    "cut_rank": "r_A(T) = rank(rho_A(T)) = rank of the A-flattening; G_GL-invariant",
    "flat": "a cut is flat when rho_A = P_support / r_A; 'balanced' (1-uniform) means every singleton cut is flat with r_A = dim V_i; 'all-cuts-flat' means every canonical cut is flat",
    "universal_spectral_point": "normalised (xi(<n>)=n), restriction-monotone, tensor-multiplicative, direct-sum-additive map on complex tensors (CVZ Sec. 1.1-1.2)",
    "orbit_supremum": "F_psi(T) = sup_{mu in M(T)} psi(mu) for a continuous psi on profile space; the CVZ lower quantum functional is E_theta(T) = sup_{mu in M(T)} sum_b theta_b H(mu_b)",
    "linear_support_functional": "Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma> for w in Q^{d_1} x ... x Q^{d_n}",
    "Q_statement": "(Q) M(T) = M(S) implies xi(T) = xi(S) for every universal spectral point xi (the lane's main determination question)",
    "O_statement": "(O) every universal spectral point xi equals an orbit-supremum F_psi for some continuous psi on profile space; (O) implies (Q), the converse is not proved",
    "restriction": "S <= T iff S = (A_1 (x) ... (x) A_n) T with local linear maps (possibly singular)",
    "asymptotic_restriction": "S <~ T iff S^{x n} <= T^{x (n+o(n))} as n -> infinity (Strassen/CVZ)",
    "status_labels": [
        "proved (exact argument in this lane, possibly plus exact finite certificate)",
        "independently reproduced (exact certificate recomputed in this lane agreeing with a committed sibling value)",
        "conditional (explicit cited external theorem is a premiss)",
        "open",
        "negative / refuted",
    ],
    "caps": {
        "tensor_support_max": 512,
        "gram_side_dim_max_direct": 64,
        "charpoly_side_dim_max": 4,
        "cocycle_enumeration_bits": 9,
        "gauge_enumeration_mu4": 64,
        "log_comparison_exponent_cap": 4096,
        "region_theta_grid_points": 28,
        "y3_u3_slice_box_size": 729,
        "no_floats": True,
        "no_randomness": True,
        "no_clock": True,
        "no_sibling_imports": True,
        "note": "bounded exact computations certify finite facts only; no finite scan is promoted to an asymptotic theorem",
    },
}

THEOREMS: Dict[str, Any] = {
    "MAS-1": {
        "name": "Gauge-correct determination hierarchy and the n=3 rational linear-separation reduction",
        "status": "proved_conditional_on_cited_convexity",
        "statement": (
            "(a) M(T) = M(S) iff sup_{mu in M(T)} psi = sup_{mu in M(S)} psi for every continuous psi on the "
            "compact profile space (distinct compact subsets are separated by a continuous function), so the "
            "orbit-supremum family is a complete invariant of M. In particular all CVZ lower quantum functionals "
            "E_theta (all theta) and all gauge points are M-determined. (b) Delta_T is a bounded convex polytope "
            "with rational vertices (cited 2503.22633v1 Theorem 1.2), so Delta_T = Delta_S iff all rational "
            "linear support functionals Lambda_w agree. (c) For n = 3 every cut is a singleton, so M(T) = Delta_T "
            "as profile regions, and M(T) != M(S) implies that some rational w separates the two polytopes. "
            "Every Lambda_w is itself an orbit-supremum, hence M-determined. Therefore for n = 3 statement (Q) "
            "is equivalent to: every universal spectral point is determined by the countable family {Lambda_w}. "
            "Exact witness in action: D_2 and W_3 share profile {2/3,1/3}; the point p0=(1/2,1/2,1/2) is in "
            "Delta(D_2) (attained by squared filter weights (1,1/2) on party 0 of D_2 weights (1,2)) but not in "
            "Delta(W_3) (WDGC13 W pyramid sum>=2; exact 3/2 < 2); the rational functional w=(-1,-1,-1) has "
            "sup -3/2 on the full box and -2 on the W pyramid."
        ),
        "evidence": "d2_w3_separation certificate; check C07; cited convexity/rationality in primary_sources.VBCLNWZ25",
    },
    "MAS-2": {
        "name": "Orbit-supremum lattice non-additivity obstruction (exact W_3 witness)",
        "status": "proved",
        "statement": (
            "The orbit-supremum family {F_psi(T) = sup_{M(T)} psi} is closed under pointwise maximum, positive "
            "scaling and addition of constants, but NOT under sums or products. Exact witness: on W_3, for each "
            "of the three singleton cuts the entropy orbit-supremum is 1 bit (F = 2^{1} = 2, rank 2, attained by "
            "squared diagonal filter weights (1,1/2)), so the product of the three single-cut orbit-suprema is "
            "8; but the orbit-supremum of the SUM of the three cut entropies is 3 h(2/3) = 3 log_2 3 - 2 bits, "
            "i.e. F = 27/4, strictly less than 8 because 3^3 = 27 < 32 = 2^5. On D_2 the flat point "
            "(1/2,1/2,1/2)^3 lies in Delta(D_2) and the joint orbit-supremum is 3 bits (F = 8), equal to the "
            "product. Consequence: an orbit-supremum optimised over M(T) is not automatically multiplicative or "
            "additive; the fact that the CVZ quantum functionals F_theta are universal spectral points is a "
            "nontrivial representation-theoretic theorem (CVZ), not a formal consequence of the definition of M. "
            "No counterexample to (O) is constructed; this is a structural obstacle, not a refutation."
        ),
        "evidence": "nonadditivity_certificate exact log-lattice arithmetic; check C05",
    },
    "MAS-3": {
        "name": "Flat-majorisation minimum / Schur-concave maximisation theorem: coordinatewise Schur-concave orbit-suprema collapse to cut ranks",
        "status": "proved",
        "statement": (
            "Let T be an all-cuts-flat tensor with cut ranks r_b (every canonical cut marginal flat). For every "
            "g in GL(V_1) x ... x GL(V_n) and every cut b, rank rho_b(gT) = r_b and spec rho_b(gT) is a "
            "probability vector on at most r_b outcomes, hence majorises the flat spectrum "
            "(1/r_b,...,1/r_b). Therefore the flat profile mu* = (flat_{r_b})_b is the unique majorisation MINIMUM of M(T) in "
            "the product majorisation order and B(T) = mu* (corrected wording: flat is minimum, not maximum). Consequently (i) for every theta in P(B), "
            "E_theta(T) = sup_{M(T)} sum_b theta_b H(mu_b) = sum_b theta_b log_2 r_b (and for n=3 this equals the "
            "upper quantum functional too, CVZ Theorem 3.30); (ii) every single-cut Renyi orbit-supremum of every "
            "order alpha is log_2 r_b; (iii) every orbit-supremum (or orbit-infimum) whose objective is "
            "coordinatewise Schur-monotone in the cut eigenvalue vectors equals its value at the cut-rank vector. "
            "The entropy/Renyi/CVZ values are the Schur-concave maxima at the flat minimum. Hence matched all-cuts-flat pairs are blind to the entire coordinatewise Schur-concave orbit-supremum "
            "class and to pure-corner Schur-convex maxima; only non-Schur-monotone multi-cut trade-off functionals such as "
            "general rational linear support functionals Lambda_w can separate."
        ),
        "evidence": "flat_maximality_certificate (entropy grid exact checks + GL rank invariance probes); matched profiles (declared, Delta_4, M_2, Y_3, U_3, OA, T_trivial/T_pauli); check C03, C04",
    },
    "MAS-4": {
        "name": "Matched-pair ledger: exact profiles, CVZ values, partial transpose and Y_3/U_3 rank separation",
        "status": "proved_exact_certificates_and_cited_items",
        "statement": (
            "Independently recomputed exact profiles, ranks, flatness, balance and flat CVZ values: "
            "(i) Delta_4 and M_2: flat [4,4,4], all CVZ values 2 bits; (ii) Y_3=<3>_3 and U_3=cw_2: flat "
            "[3,3,3], all CVZ values log_2 3 bits; rank(Y_3)=3, and the party-0 slice space of U_3 consists of "
            "M(alpha,beta,gamma)=[[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]] with det = -alpha(beta^2+gamma^2) "
            "and 2x2 minors whose common zero locus over C is (0,0,0) (minors include -beta^2, -gamma^2, "
            "alpha^2), so the slice space has dimension 3 and contains no rank-one element; hence rank(U_3) >= 4 "
            "and Y_3, U_3 are not GL-equivalent (upper bound rank(U_3)<=6 by support, =4 over C cited); "
            "(iii) OA_plus/OA_minus (standard GF(4) field table, identity 1): flat [4,16,16,4,16,4,4], balanced, "
            "CVZ uniform 20/7, singleton 2, two-two 4 bits; (iv) T_trivial/T_pauli/T_alternating: flat "
            "[4,4,16,4,16,4,4], balanced, CVZ uniform 18/7, singleton 2, two-two 10/3 bits; partial-transpose "
            "rank of rho_{01} is 4 (trivial), 16 (pauli), 4 (alternating); the spectator filter diag(1,2,1,1) on "
            "party 2 of T_trivial raises the PT rank of rho_{01} from 4 to 16, so PT rank is LU-only and not a "
            "GL invariant; the balanced 1-uniform rigidity lemma is REFUTED by R18AR-04, so non-GL/incomparability "
            "of T_trivial/T_pauli uses R18AR-06/08 determinant and full-rank singleton rigidity. On every matched pair all lower CVZ "
            "values coincide and no universal spectral point separator is constructed; M-equality for "
            "Y_3/U_3, OA_plus/OA_minus, T_trivial/T_pauli and Delta_4/M_2 remains open (Delta_4/M_2 separated "
            "conditionally on cited Theorem 1.4)."
        ),
        "evidence": "checks C03, C10; matched_pairs ledger; exact GF(4) table verification",
    },
    "MAS-5": {
        "name": "Noncommutative cocycle GL/gauge reduction on F_2^2 (3-party and 4-party families)",
        "status": "proved",
        "statement": (
            "For G = F_2^2 the normalised +-1 cocycles q:GxG->F_2 form a 4-dimensional F_2 space (16 elements, "
            "exhaustively enumerated over 2^9 free bits), the normalised coboundaries form a 1-dimensional space "
            "(2 elements), so dim H^2(F_2^2; F_2) = 3. The alternating commutator bicharacter "
            "beta_q(a,b)=q(a,b)+q(b,a) takes exactly two values (zero and the unique nonzero alternating form) "
            "with 8 cocycles each. The 64 mu_4 diagonal gauges beta(a)=i^{e(a)} with delta-beta in {+-1} "
            "(32 normalised-preserving) partition the 16 normalised cocycles into exactly 2 orbits of size 8, "
            "precisely the alternating-bicharacter classes. Exact tensor-level Gaussian-integer verification: "
            "every one of the 16 three-party tensors A_q maps under a diagonal gauge (beta on parties 0,1, "
            "beta^{-1} on party 2) to A_trivial or A_pauli according to its class, and every one of the 16 "
            "four-party tensors T_q maps under (beta, beta, beta^{-1}, identity) to T_trivial or T_pauli. "
            "Moreover exact integer matrices give (F^3) A_trivial = 16 Delta_4 with F the Walsh-Hadamard "
            "matrix (F^2 = 4 I, det F = 16); (Phi^3) A_pauli followed by the transpose permutation P on party 2 "
            "equals 4 M_2 with det Phi = 4 and det P = -1; and the diagonal gauge beta(a)=(-1)^{a1 a2} maps "
            "A_alternating to A_trivial (and T_alternating to T_trivial). Therefore (a) M-equality over the "
            "whole 16-member three-party cocycle family is GL^3-equivalent to the single pair "
            "(Delta_4, M_2), and (b) M-equality over the 16-member four-party duplicated-output cocycle family "
            "reduces to the single pair M(T_trivial) = M(T_pauli) (OPEN-MAS4). The twisted group algebra "
            "C_alpha[G] (centre dimension 4 for the trivial class, 1 for the Pauli class) has no restriction-"
            "monotone cost extracted here."
        ),
        "evidence": "cocycle_certificate and gl_relations_certificate; checks C11, C12",
    },
    "MAS-6": {
        "name": "omega > 2 equivalence and the asymptotic-restriction / moment-polytope no-go",
        "status": "proved_conditional_on_cited_theorems",
        "statement": (
            "Let xi range over universal spectral points. xi(Delta_4) = xi(<4>_3) = 4 for every xi (normalisation); "
            "xi(Delta_4) <= xi(M_2) for every xi because Delta_4 <~ M_2 (Strassen Q~(M_2) = 4, carried). Using "
            "CVZ Proposition 1.6 (R~(a) = max_xi xi(a)) and CVZ Theorem 1.1, the following are equivalent: "
            "omega > 2; R~(M_2) = 2^omega > 4; there exists a universal spectral point xi with xi(M_2) > 4 = "
            "xi(Delta_4); M_2 is not an asymptotic restriction of Delta_4. Exact rational arithmetic: 2^omega > 4 "
            "for omega = 5/2 (2^5 = 32 > 16) and omega = 3 (8 > 4), false (equality) at omega = 2. If omega = 2 "
            "then every universal spectral point agrees on Delta_4 and M_2, while Delta(Delta_4) != Delta(M_2) "
            "still holds conditionally on cited 2503.22633v1 Theorem 1.4: at this pair the moment polytope is "
            "strictly finer than the full spectral-point value vector. The map T -> Delta_T is not monotone for "
            "asymptotic restriction: degeneration implies inclusion (cited Proposition 2.7), inclusion is not "
            "sufficient (distinct generic GL-orbits share the full Kronecker polytope), and Theorem 1.9 with "
            "Example 4.4 gives U_{m^2} <~ M_m while Delta(U_{m^2}) is not contained in Delta(M_m); hence Delta "
            "cannot determine the asymptotic restriction preorder (contrast n=2 where it does). Conditionally "
            "on omega > 2 the inclusion Delta(M_2) subsetneq Delta(Delta_4) holds while M_2 <~ Delta_4 fails. "
            "omega > 2 is open and no universal spectral point separator is constructed."
        ),
        "evidence": "omega_certificate exact power comparisons; checks C13; cited labels in primary_sources.VBCLNWZ25 / CVZ17",
    },
    "MAS-7": {
        "name": "Region-level entropy insufficiency and exact p_4 moment certificate",
        "status": "proved_region_level_and_conditional_tensor_level",
        "statement": (
            "(a) In the three-qubit box [1/2,1]^3 take p0=(1/2,1/2,1/2), v1=(1,1/2,1/2), v2=(1/2,1,1/2), "
            "v3=(1/2,1/2,1), v4=(1,1,1/2), and the nested rational convex regions P1={p0} subsetneq "
            "P2=conv{p0,v1,v2} subsetneq P3=conv{p0,v1,v2,v3,v4}. Since every coordinate lambda_i lies in "
            "[1/2,1], the binary entropy h(lambda_i) <= 1 bit with equality iff lambda_i = 1/2; hence for every "
            "probability weighting theta on the three parties, sup_{P_j} sum_i theta_i h(lambda_i) = 1 bit for "
            "every j (exactly verified on all 28 rational grid weightings theta_i = a_i/6 with sum a_i = 6). "
            "Yet the rational linear support functionals e_1 and e_3 separate: e_1 maxima (1/2, 1, 1) separate "
            "P1 from P2, and e_3 maxima (1/2, 1/2, 1) separate P2 from P3. This is a statement about explicit "
            "rational convex regions, NOT a realised tensor pair. (b) Tensor-level instance: the 6-term "
            "squared-weight tensor with weights (1/4,1/6,1/12,1/12,1/6,1/4) on keys (0,0,0),(0,1,1),(1,0,1),"
            "(0,2,2),(1,1,2),(1,2,3) has weights summing to 1 and exact diagonal reduced Grams "
            "(1/2,1/2,0,0), (1/3,1/3,1/3,0), (1/4,1/4,1/4,1/4); hence p_4=(u_2|u_3|u_4) lies in the full moment "
            "polytope and, by the cited equality Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4), in Delta(Delta_4); "
            "p_4 not in Delta(M_2) is the cited 2503.22633v1 Theorem 1.4."
        ),
        "evidence": "region_certificate and p4_certificate; checks C08, C09",
    },
}

PRIMARY_SOURCES: Dict[str, Any] = {
    "CVZ17": {
        "authors": "M. Christandl, P. Vrana, J. Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851 and https://ar5iv.labs.arxiv.org/html/1709.07851",
        "fetched": True,
        "response_ids": [
            "my0y8cvdvp67e1 (arxiv abstract page, this lane)",
            "my0y8wau6h7mdz (ar5iv HTML full text, this lane)",
        ],
        "used_labels": [
            "Sec. 1.1 properties (a)-(d) of spectral points (monotone, multiplicative, additive, normalised)",
            "Theorem 1.1 (spectral theorem: asymptotic restriction characterised by spectral points)",
            "Example 1.4 (gauge points zeta_(i)(f) = dim V_i)",
            "Proposition 1.6 (Q~(a) = min_xi xi(a), R~(a) = max_xi xi(a))",
            "Sec. 1.3: E_theta(t) = sup { sum_i theta(i) H(lambda^(i)) : (lambda^(1),...,lambda^(k)) in Delta_t }",
            "quantum functionals F_theta = 2^{E_theta} are universal spectral points",
            "Delta_t = { (r_1(s),...,r_k(s)) : s in closure(G.t) } is the entanglement polytope",
        ],
        "verified_ascii_snippets": [
            "such maps are called spectral points: monotone under restriction, multiplicative under tensor product, additive under direct sum, normalised to have value n at the unit tensor <n>",
            "Example 1.4 (Gauge points). Define zeta_(i): T -> R_{>=0}: f |-> dim V_i. The maps zeta_(i) are universal spectral points and are named gauge points.",
            "Proposition 1.6. Let X subset T be a semiring. Let (Delta, phi) be an asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi) and R~(a) = max_{xi in Delta} phi(a)(xi).",
            "E_theta(t) = sup { sum_i theta(i) H(lambda^(i)) | (lambda^(1), ... , lambda^(k)) in Delta_t }",
            "Delta_t = { (r_1(s), ... , r_k(s)) | s in closure(G cdot t) }",
        ],
        "caveats": "The upper quantum functional equality E^theta = E_theta is quoted for singleton-supported theta (CVZ Theorem 3.30); for n=3 every bipartition is a singleton cut so it covers all theta there. Crossing non-laminar upper quantum functionals are order-dependent and not spectral points.",
    },
    "VBCLNWZ25": {
        "authors": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam",
        "title": "The moment polytope of matrix multiplication is not maximal",
        "version": "arXiv:2503.22633v1 (28 Mar 2025), unrefereed v1 preprint",
        "doi": "10.48550/arXiv.2503.22633",
        "url": "https://arxiv.org/abs/2503.22633 and https://arxiv.org/html/2503.22633v1",
        "fetched": True,
        "response_ids": [
            "my0y8cn19xd5vk (arxiv abstract page, this lane)",
            "my0y8xeycr8smb (HTML full text, this lane)",
        ],
        "used_labels": [
            "Definition 1.1 (moment polytope Delta(W) = { spec mu(S) : S in W })",
            "Theorem 1.2 (Delta(W) is a bounded convex polytope with rational vertices)",
            "Theorem 1.4 (p_c = (u_2|u_{c-1}|u_c) in Delta(U_c) minus Delta(M_n) for n^2-n+1 < c <= n^2)",
            "Corollary 1.5 (strict inclusion of Delta(M_n) in the Kronecker polytope)",
            "Theorem 1.6 / Corollary 1.7 (higher-order extension)",
            "Theorem 1.9 (asymptotic restriction does not imply moment polytope inclusion)",
            "Proposition 2.7 (degeneration monotonicity Delta(T) supseteq Delta(T'))",
            "Example 4.4 (U_{m^2} <~ M_m with Delta(U_{m^2}) not subseteq Delta(M_m))",
            "Sec. 1 remarks: Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4); Delta(C^m^{x3}) = Delta(U_m) for m in {2,3,4} and open for larger m; distinct generic GL-orbits share the full Kronecker polytope; explicit p_4 = (1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4)",
        ],
        "verified_ascii_snippets": [
            "Theorem 1.2. Let W subset C^a (x) C^b (x) C^c be an irreducible algebraic variety that is closed under the action of GL. Then Delta(W) is a (bounded convex) polytope with rational vertices.",
            "Theorem 1.4. For every n in N, Delta(U_{n^2}) is not contained in Delta(M_n). More generally, for every c,n, if n^2-n+1 < c <= n^2, then the point p_c = (u_2|u_{c-1}|u_c) satisfies p_c in Delta(U_c) and p_c not in Delta(M_n).",
            "Proposition 2.7. If T trianglerighteq T' then Delta(T) superseteq Delta(T')",
            "Example 4.4. We take S = U_{m^2} and T = M_m. Strassen proved that U_{m^2} <~ M_m. On the other hand, our Theorem 1.4 gives Delta(U_{m^2}) not contained in Delta(M_m).",
            "p_4 = (1/2, 1/2, 0, 0 | 1/3, 1/3, 1/3, 0 | 1/4, 1/4, 1/4, 1/4) ... is not an element of Delta(M_2)",
            "Delta(U_4) equals Delta(C^4 (x) C^4 (x) C^4)",
            "Delta(C^m (x) C^m (x) C^m) = Delta(U_m) for every m in {2,3,4}; this equality is open for all larger m",
            "we obtain a no-go result for a natural operational characterization of moment polytope inclusion in terms of asymptotic restriction",
        ],
        "caveats": "Unrefereed v1 preprint; p_4 membership in the full moment polytope is exact in-lane, non-membership p_4 not in Delta(M_2) and Theorem 1.9 / Example 4.4 are external premisses carried from it. Strassen Q~(M_2)=4, R~(M_2)=2^omega and rank(M_2)=7 are carried from the literature.",
    },
    "WDGC13": {
        "authors": "M. Walter, B. Doran, D. Gross, M. Christandl",
        "title": "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
        "version": "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) (2013) 1205-1208",
        "doi": "10.1126/science.1232957",
        "url": "https://arxiv.org/abs/1208.0365 and https://ar5iv.labs.arxiv.org/html/1208.0365",
        "fetched": True,
        "response_ids": [
            "my0y8crutan7do (arxiv abstract page, this lane)",
            "my0y92xjgrcjup (ar5iv HTML full text, this lane)",
        ],
        "used_labels": [
            "three-qubit entanglement polytopes in largest-eigenvalue coordinates lambda_i in [1/2,1]",
            "W-class polytope = upper pyramid (tip at the product point (1,1,1)); GHZ-class polytope = entire polytope",
            "four-qubit W-class inequality lambda_max(1)+...+lambda_max(4) >= 3",
        ],
        "verified_ascii_snippets": [
            "There are two full-dimensional polytopes: one for the W class (the upper pyramid in Fig. 1) and the other for the GHZ class (the entire polytope, i.e., the union of both pyramids).",
            "The tip of the upper pyramid constitutes a polytope by itself, indicating a product state.",
            "the 4-qubit W class: in complete analogy to the previous case, its polytope is an upper pyramid of eigenvalues that fulfill lambda_max(1)+lambda_max(2)+lambda_max(3)+lambda_max(4) >= 3",
        ],
        "caveats": "The three-qubit W upper pyramid inequality lambda_1+lambda_2+lambda_3 >= 2 is read from the published classification and is NOT re-proved in this lane; the exact arithmetic checks 3/2 < 2 and the minimisation of the linear functional are done in-lane.",
    },
    "FADDEEV": {
        "authors": "D. K. Faddeev (1956), with a modern secondary statement in Csiszar (2008) / Baez-Fritz-Leinster (2011)",
        "title": "On the concept of entropy of a finite probabilistic scheme; axiomatic characterisation of Shannon entropy",
        "version": "Uspekhi Mat. Nauk 11 (1956); secondary summaries fetched via web_search only",
        "doi": "n/a",
        "url": "https://www.mdpi.com/1099-4300/13/11/1945 and https://www.mdpi.com/1099-4300/10/3/261",
        "fetched": False,
        "response_ids": ["my0y92y33hm6r0 (web_search result bundle)"],
        "used_labels": [
            "Faddeev characterisation: symmetry/recursivity plus continuity determine Shannon entropy up to a constant factor",
        ],
        "verified_ascii_snippets": [
            "Faddeev showed that recursivity plus 3-symmetry (symmetry for n = 3) plus continuity for n = 2 determine H(P) up to constant factor.",
        ],
        "caveats": "Background context only (not a proof premiss): the lane proves the finite arithmetic inequalities directly; the Faddeev uniqueness statement is cited as classical context for why additive symmetric entropies are expected to be Shannon.",
    },
}

OPEN_PROBLEMS: List[Dict[str, Any]] = [
    {
        "id": "OPEN-MAS1",
        "question": "Statement (Q): for n >= 3, does M(T) = M(S) imply xi(T) = xi(S) for every universal spectral point xi?",
        "status": "open; true for n=2 (matrix rank is the only spectral point); for n=3 equivalent to determination by the rational linear support functionals {Lambda_w} (MAS-1)",
    },
    {
        "id": "OPEN-MAS2",
        "question": "Statement (O): is every universal spectral point an orbit-supremum F_psi?",
        "status": "open; (O) implies (Q); orbit-suprema are not closed under sums/products (MAS-2); no non-orbit-supremum spectral point is constructed",
    },
    {
        "id": "OPEN-MAS3",
        "question": "M(Y_3) = M(U_3)? Here Y_3 = <3>_3 is the unit tensor with Delta(Y_3) = Delta(C^3 (x) C^3 (x) C^3) (known Kronecker polytope for (3,3,3), cited), while U_3 = cw_2.",
        "status": "open; matched flat [3,3,3], all CVZ values log_2 3, non-GL (rank 3 vs >=4); no M-separator found",
    },
    {
        "id": "OPEN-MAS4",
        "question": "M(T_trivial) = M(T_pauli)?",
        "status": "open; reduces the whole 16-member 4-party duplicated-output cocycle family (MAS-5); matched flat profile, equal CVZ values, non-LU/GL (PT rank 4 vs 16); no M-separator found",
    },
    {
        "id": "OPEN-MAS5",
        "question": "M(OA_plus) = M(OA_minus)?",
        "status": "open; matched maximal-rank flat profile [4,16,16,4,16,4,4], equal CVZ 20/7; no M-separator found",
    },
    {
        "id": "OPEN-MAS6",
        "question": "Explicit universal spectral point separating Delta_4 from M_2 (equivalently omega > 2), and whether omega > 2 produces an n-party separator for lifted families.",
        "status": "open; equivalence recorded in MAS-6; no spectral point constructed",
    },
    {
        "id": "OPEN-MAS7",
        "question": "Are there universal spectral points not representable as orbit-suprema (for example edge/support points on n >= 4)?",
        "status": "open; all known constructive complex points (gauge, quantum, support=same by SDW) are orbit-suprema; no values on the matched pairs known",
    },
    {
        "id": "OPEN-MAS8",
        "question": "For n >= 4, is M-equality strictly finer than Delta-equality (do 2|2 cut measures add data)?",
        "status": "open; only profile-point non-injectivity of pi is known",
    },
]

RESIDUAL_RISKS: List[str] = [
    "Reliance on the unrefereed v1 preprint arXiv:2503.22633 (Theorem 1.4 for p_4 not in Delta(M_2), Theorem 1.9, Proposition 2.7, Example 4.4); p_4 membership in the full moment polytope is exact in-lane, the non-membership is not re-proved.",
    "Strassen's Q~(M_2) = 4, R~(M_2) = 2^omega and rank(M_2) = 7 are carried from the literature (not re-proved here); the omega > 2 equivalence is conditional on them.",
    "The WDGC13 three-qubit W-class pyramid inequality lambda_1+lambda_2+lambda_3 >= 2 is read from the published classification and not re-proved; the flat point p0 in Delta(D_2) and the exact linear functional values are proved in-lane.",
    "The region-level certificate MAS-7(a) is a statement about explicit rational convex regions, NOT a realised tensor pair; the tensor-level instance is conditional on 2503.22633v1 Theorem 1.4.",
    "Faddeev/Renyi entropy uniqueness is background context only (secondary summaries fetched via search, not a proof premiss); the lane's inequalities are exact finite arithmetic.",
    "rank(U_3) = 4 over C is cited from committed Round-17 text; this lane proves rank(U_3) >= 4 and rank(Y_3) = 3 exactly (which suffices for non-GL).",
    "The mu_4 diagonal gauge equivalences use complex invertible diagonal matrices (exact Gaussian integers); they are valid GL^3/GL^4 equivalences over C, while the cocycle cohomology enumeration is over F_2 coefficients (dim H^2 = 3, contrasting with dim 1 over C^*).",
    "All finite certificates are bounded (tensor support <= 512, Gram side <= 64, cocycle enumeration over 9 free bits, mu_4 gauge enumeration 64, region grid 28 points, Y_3/U_3 slice box 729 points) and certify finite facts only; no finite scan is promoted to an asymptotic theorem.",
    "The corrected flat-majorisation-minimum/Schur-concave theorem MAS-3 collapses coordinatewise Schur-concave orbit-suprema (flat is the majorisation minimum, not maximum); it does NOT prove M-equality of any matched pair and does NOT bound non-Schur-monotone rational linear support functionals.",
    "No priority or novelty over CVZ, Strassen, WDGC13, 2503.22633, Faddeev/Renyi or committed sibling lanes is claimed.",
]
