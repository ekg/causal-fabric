"""Definitions, theorem statements, provenance and ledgers for the
Round-18 gauge-reformulation lane.

This module contains no arithmetic and no imports from sibling lanes.  It is
imported only by ``run_all.py`` (to serialise the lane's declared statements
and machine-readable provenance into ``data/results.json``).
"""

from __future__ import annotations

from typing import Any, Dict, List

DEFINITIONS: Dict[str, Any] = {
    "parties": "[n] = {0,...,n-1}; a labelled cut is a nonempty proper subset A; complementary cuts have equal nonzero reduced spectra for a pure tensor.",
    "reduced_state": "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; eigenvalues lambda_i >= 0 summing to 1.",
    "B(T)": "complete labelled bipartition profile: tuple of probability measures mu_A(T)=sum_{lambda_i>0} lambda_i delta_{lambda_i} over all nonempty proper labelled cuts A (complements agree for pure tensors; canonical masks choose the side containing party 0).",
    "M(T)": "closure{ B((A_1 (x) ... (x) A_n)T) : A_i in GL(V_i) } in the compact product of probability-measure spaces; normalisation by <.,.> is included in B.",
    "Delta_T": "entanglement/moment polytope: closure{ (spec rho_1(s),...,spec rho_n(s)) : s in closure(GL.V) of the GL-orbit of T }, ordered eigenvalue vectors; CVZ arXiv:1709.07851v3 Sec. 1.3; 2503.22633v1 Definition 1.1 and Theorem 1.2 (bounded convex polytope with rational vertices).",
    "pi": "forgetful map from M(T) to Delta_T keeping only singleton-cut spectra (with eigenvalue multiplicities); Delta_T = pi(M(T)). For n=3 every bipartition is a singleton cut, so pi is a bijection between M(T) and Delta_T (up to the measure/eigenvalue encoding).",
    "G_U": "local unitary group prod_i U(V_i); B is G_U-invariant.",
    "G_GL": "local invertible linear group prod_i GL(V_i); M, Delta_T and all restriction-monotone spectral points are G_GL-invariant.",
    "universal_spectral_point": "F: complex tensors -> R_{>=0} normalised F(<r>_k)=r, restriction-monotone, multiplicative under tensor product, additive under direct sum (CVZ arXiv:1709.07851v3 Sec. 1.1-1.2).",
    "CVZ_quantum_functional": "H_theta(psi)=sum_{S in B} theta(S) H(rho_S(psi)); E_theta(T)=sup_{A_i in GL} H_theta((x A_i)T); F_theta(T)=2^{E_theta(T)} for theta in P(B); upper quantum functional E^theta, equality E^theta=E_theta for theta in P_s(B) (CVZ Theorem 3.30, Corollary 3.31), hence for all theta when n=3.",
    "orbit_supremum_functional": "for continuous psi on the profile space, F_psi(T)=sup_{g in GL} psi(B(gT)) = sup_{mu in M(T)} psi(mu); these are precisely the continuous functionals that factor through M(T).",
    "restriction": "S <= T iff S=(x A_i)T for local linear maps A_i; S <=_asympt T (S lesssim T) iff S^{x n} <= T^{x(n+o(n))}; degeneration S trianglelefteq T is a limit of restrictions.",
    "balanced": "rho_i(T)=I_{d_i}/d_i for every party i (1-uniform).",
    "flat_cut": "rho_b(T)=Pi_b/r_b with Pi_b the support projector and r_b the cut rank (all nonzero eigenvalues equal 1/r_b).",
    "cocycle_tensor": "for a finite group G and normalised unit-modulus 2-cocycle alpha: A_{G,alpha}=sum_{a,b} alpha(a,b)|a,b,ab> (3-party, dims |G|); T_{G,alpha}=sum alpha(a,b)|a,b,ab,(ab)^{-1}> (4-party duplicated-output, dims |G|).",
    "fields": "all lane certificates are over Q (int, Fraction) and exact log expressions in Q[log_2 p]; tensor amplitudes for weighted-support certificates are positive square roots of declared rational squared weights; asymptotic/spectral statements over C use cited theorems and are labelled conditional where external.",
    "caps": {
        "tensor_support_max": 512,
        "d4_q8_group_order": 8,
        "profile_gram_max_side_dim": 64,
        "small_charpoly_max_dim": 4,
        "pm_3_local_dim": 4,
        "pm_3_terms": 6,
        "pt_matrix_dim": 16,
        "no_floats": True,
        "no_randomness": True,
        "no_clock": True,
        "no_sibling_imports": True,
        "note": "bounded exact certificates certify finite facts only; no finite scan is promoted to an asymptotic theorem.",
    },
}

THEOREMS: Dict[str, Any] = {
    "G1_gauge_and_orbit_supremum": {
        "status": "proved",
        "statement": (
            "B(T) is G_U-invariant but not G_GL-invariant. M(T) and Delta_T are G_GL-invariant, "
            "B(T) in M(T), and Delta_T = pi(M(T)). For every continuous psi on profile space, "
            "F_psi(T)=sup_{g in GL} psi(B(gT)) depends only on M(T). In particular all CVZ lower "
            "quantum functionals E_theta(T)=sup_{mu in M(T)} H_theta(mu) (all theta in P(B)) and, "
            "for singleton theta (all theta when n=3), the upper quantum functionals E^theta=E_theta "
            "are determined by M(T) (and by Delta_T in the singleton case)."
        ),
    },
    "G2_strict_hierarchy": {
        "status": "proved_for_B_and_CVZ_vs_M; conditional_for_p4_nonmembership",
        "statement": (
            "(i) B does not determine M/Delta or CVZ values: D_2=(diag(1,sqrt2))^{x3}GHZ and W_3 have "
            "identical profile {1/3,2/3} at every party, while lambda=(1/2,1/2,1/2) lies in Delta(D_2) "
            "and not in Delta(W_3) (W upper pyramid lambda_1+lambda_2+lambda_3>=2, WDGC13; lambda sum=3/2), "
            "and the uniform CVZ value is 1 bit for D_2 versus log2(3)-2/3 bits for W_3. "
            "(ii) The vector of all CVZ quantum functionals does not determine M/Delta: Delta_4=U_4 and "
            "M_2 have identical flat profile [4,4,4] and every CVZ quantum functional equals 2 bits "
            "(F=4), while p_4=(u_2|u_3|u_4) lies in Delta(Delta_4) and not in Delta(M_2) "
            "(2503.22633v1 Theorem 1.4; p_4 in Delta(U_4) uses Delta(U_4)=Delta(C^4 x C^4 x C^4)). "
            "Hence for n=3 the information chain is B (too coarse for CVZ) < CVZ quantum functionals "
            "(too coarse for M/Delta) < M/Delta (determines all n=3 quantum functionals)."
        ),
    },
    "G3_asymptotic_restriction_no_go": {
        "status": "proved_conditional_on_cited_theorems",
        "statement": (
            "Degeneration/restriction is monotone for the moment polytope: S trianglelefteq T => "
            "Delta(S) subseteq Delta(T) (2503.22633v1 Proposition 2.7). The inclusion is not sufficient "
            "for degeneration/restriction (non-equivalent generic tensors in C^3 x C^3 x C^3 share the "
            "full Kronecker moment polytope). Asymptotic restriction is not monotone for Delta: "
            "there exist S,T with S lesssim T and Delta(S) not subseteq Delta(T) "
            "(2503.22633v1 Theorem 1.9); Example 4.4 is exactly Delta_4=U_4 lesssim M_2 (Strassen "
            "Q~(M_2)=4) with p_4 in Delta(Delta_4) minus Delta(M_2). Conversely, if omega>2 then "
            "M_2 lesssim Delta_4 would force R~(M_2)=2^omega <= 4=R~(Delta_4), hence omega=2; "
            "so conditionally on omega>2, Delta(M_2) subsetneq Delta(Delta_4) holds while "
            "M_2 lesssim Delta_4 fails. Thus Delta/M neither necessary nor sufficient for asymptotic "
            "restriction, and M-equality of generic full-polytope tensors does not imply GL equivalence."
        ),
    },
    "G4_flat_quantum_values_and_table": {
        "status": "proved_and_exact_certificates",
        "statement": (
            "On matched all-cuts-flat pairs with cut ranks r_b, every lower CVZ value is exactly "
            "E_theta=sum_b theta_b log2(r_b) for all theta (identity filter attains maximal marginal "
            "entropy log2 r_b; rank bound caps every filter), and every laminar upper functional "
            "equals the lower value (CVZ Theorem 3.24 / scoped flat theorem; inherited from "
            "Round-17 balanced_adv Theorem 1). For n=3 all bipartitions are singletons, so all CVZ "
            "quantum functionals are spectral and equal the flat formula. Exact values certified here: "
            "Delta_4/M_2: 2 bits (F=4); T_trivial/T_pauli: uniform 7-cut 18/7 bits, singleton 2 bits, "
            "two-two 10/3 bits; OA_plus/OA_minus: 20/7, 2, 4 bits; Y_3/U_3: log2 3 bits; "
            "K_4: 16/7 bits; profiles: Delta_4/M_2 [4,4,4], T_trivial/T_pauli [4,4,16,4,16,4,4], "
            "OA+/- [4,16,16,4,16,4,4], Y_3/U_3 [3,3,3], K_4 [4,4,16,4,4,4,4], "
            "D4/Q8 group tensors [8,8,20,8,8,8,8] with mask 5 non-flat."
        ),
    },
    "G5_balanced_rigidity_and_orbit": {
        "status": "proved_with_exact_certificates",
        "statement": (
            "Balanced 1-uniform rigidity: if T,S are balanced (all single-party reductions I_{d_i}/d_i) "
            "and S=(x A_i)T with A_i in GL, then tracing out all parties but i gives A_i A_i^* = c_i I, "
            "so polar decomposition makes every A_i a nonzero scalar times a unitary. Hence on balanced "
            "tensors GL-equivalence equals LU-equivalence (up to scalar). Exact certificates: "
            "T_trivial and T_pauli are balanced; partial-transpose rank of rho_{01} is 4 versus 16 "
            "(LU invariant), so they are not LU and hence not GL; PT rank is not GL invariant "
            "(spectator filter diag(1,2,1,1) on T_trivial changes it from 4 to 16), so rigidity, not PT "
            "alone, is required. D_4/Q_8 are LU-equivalent (committed exact Q(sqrt2,i) unitary), so they "
            "have equal B, equal M and equal value at every spectral point: no separation."
        ),
    },
    "G6_cocycle_family": {
        "status": "proved_and_conditional_on_p4_nonmembership",
        "statement": (
            "For every finite group G of order d and normalised unit-modulus 2-cocycle alpha, "
            "A_{G,alpha}=sum_{a,b} alpha(a,b)|a,b,ab> has flat complete profile [d,d,d] (unique "
            "support projections; exact certificates for F_2^2 trivial/Pauli/alternating). Over Q, "
            "the Walsh-Hadamard matrix F satisfies F^2=4I and maps A_trivial to 16 Delta_4; the "
            "Wedderburn matrix Phi (det 4) maps A_pauli to 4 M_2 (after the transpose permutation "
            "on party 2), and the diagonal sign gauge maps A_alternating to A_trivial. Thus the "
            "noncommutative Pauli twist C^4 vs M_2 creates a strict M/Delta difference "
            "(conditional on p_4 notin Delta(M_2), 2503.22633v1 Theorem 1.4) that is invisible to B "
            "and to all CVZ quantum functionals. No universal spectral point or asymptotic restriction "
            "separation is known; on the 3-party pair a separator exists iff omega>2. For the "
            "4-party duplicated-output T_trivial/T_pauli, M/Delta equality is open."
        ),
    },
    "G7_coherent_extraction": {
        "status": "proved_relations_and_cited_values",
        "statement": (
            "Coherent subrank Q and asymptotic subrank Q~ are not spectral points (Q~ fails "
            "multiplicativity, witness M_2=<2,1,1>(x)<1,2,1>(x)<1,1,2> with Q~(M_2)=4>1). M/Delta "
            "determines orbit-supremum functionals and CVZ quantum functionals but does not by itself "
            "determine Q or Q~. For T_trivial/T_pauli, B and all CVZ values agree; committed Round-18 "
            "siblings prove Q(T_pauli)=2 and Q(T_trivial)=2, and conditional on Kleinberg "
            "arXiv:1605.08416v1 both have Q~_M=9/2^{4/3} and Q~ in [9/2^{4/3},4]. Exact integer-cube "
            "certificate: c=(729/16)^{1/3} satisfies 3571652/10^6 < c < 3571653/10^6 and c^2>6 "
            "(531441>55296). For the 3-party algebra pair A_trivial~GL Delta_4 vs A_pauli~GL M_2, "
            "the single-copy Q differs (4 vs at most 3), and M/Delta differs, but this gives no Q~ "
            "separation; coherent vs monomial gap remains open."
        ),
    },
    "G8_omega_connection": {
        "status": "conditional_inherited_reduction",
        "statement": (
            "On the balanced matched-flat pair (Delta_4,M_2), M/Delta differ (conditional on "
            "2503.22633v1 Theorem 1.4) while all CVZ quantum functionals equal 4. A universal spectral "
            "point separates them if and only if omega>2 (inherited Round-17 reduction; gap factor "
            "2^{omega-2}); Delta_4 lesssim M_2 holds unconditionally (Strassen Q~(M_2)=4), while "
            "M_2 lesssim Delta_4 holds iff omega=2. If omega=2, all universal spectral points agree on "
            "Delta_4 and M_2 although their M/Delta regions differ, so M is strictly finer than the "
            "value vector of the asymptotic spectrum at this pair; whether M(T)=M(S) forces equality "
            "at all universal spectral points remains open."
        ),
    },
    "G9_d4_q8_negative_and_k4": {
        "status": "proved_negative",
        "statement": (
            "The four-party group tensors T_G=sum_{abcd=e}|a,b,c,d> for G=D_4,Q_8 (order 8, support "
            "512) have identical exact profile [8,8,20,8,8,8,8] (all cuts flat except mask 5, the "
            "{0,2}|{1,3} cut, which is non-flat), and are locally unitary equivalent by the committed "
            "Round-17 Q(sqrt2,i) unitary. Hence D_4/Q_8 is not a matched-spectrum non-LU/GL or "
            "M-vs-spectral separation. These support-512 tensors are a different family from the "
            "support-d^2 duplicated-output T_{G,alpha} studied in Round-18 algebraic_sep; no "
            "conflation is made. K_4 has profile [4,4,16,4,4,4,4] flat (uniform CVZ 16/7 bits), not "
            "matched to D_4/Q_8, and its Q~=4, R~=16 intervals are cited from committed results."
        ),
    },
}

PRIMARY_SOURCES: Dict[str, Any] = {
    "CVZ17": {
        "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched": "https://ar5iv.labs.arxiv.org/html/1709.07851",
        "response_ids": ["my0sinvjs7nb94 (search)", "my0sixfgfxjzsv (fetch ar5iv HTML)"],
        "used_labels": [
            "Theorem 1.1 (spectral theorem)",
            "Example 1.4 (gauge points)",
            "Proposition 1.6 (Q~=min, R~=max over asymptotic spectrum)",
            "Section 1.3 (main results, quantum functionals, entanglement polytope optimization)",
            "Definition 3.15/3.16 (H_theta, E_theta)",
            "Theorem 3.30 (E^theta=E_theta for theta in P_s(B))",
            "Corollary 3.31 (F_theta universal spectral point for singleton theta)",
        ],
        "verified_ascii_snippets": [
            "Universal points in the asymptotic spectrum of tensors",
            "Definition 3.16",
            "Theorem 3.30",
            "Corollary 3.31",
        ],
        "caveats": "ar5iv HTML rendering used for theorem labels; published JAMS version metadata from arXiv listing; no complete line-by-line proof audit in this lane.",
    },
    "VBCLNWZ25": {
        "authors": "Maxim van den Berg, Matthias Christandl, Vladimir Lysikov, Harold Nieuwboer, Michael Walter, Jeroen Zuiddam",
        "title": "The moment polytope of matrix multiplication is not maximal",
        "version": "arXiv:2503.22633v1 (28 Mar 2025); DOI 10.48550/arXiv.2503.22633",
        "url": "https://arxiv.org/abs/2503.22633",
        "fetched": "https://arxiv.org/html/2503.22633v1",
        "response_ids": ["my0sish4ezsg7w (search context)", "my0sivk9kpmly4 (abstract)", "my0sizo1nmixe4 (HTML full text)"],
        "used_labels": [
            "Definition 1.1 (moment polytope of GL-closed variety/orbit)",
            "Theorem 1.2 (moment polytope is bounded convex polytope with rational vertices)",
            "Theorem 1.4 (Delta(U_c) not subset Delta(M_n); p_c=(u_2|u_{c-1}|u_c) separates)",
            "Theorem 1.9 (there exist S,T with S lesssim T and Delta(S) not subset Delta(T))",
            "Proposition 2.7 (degeneration implies moment polytope inclusion)",
            "Example 4.4 (S=U_{m^2}, T=M_m; Delta(U_{m^2}) not subset Delta(M_m))",
            "Corollary 4.7 (uniform point membership equivalence for M_{a,1,b})",
            "Section 1 text: Delta(U_4)=Delta(C^4 x C^4 x C^4); generic tensors have full polytope; reverse implication false for generic tensors",
        ],
        "verified_ascii_snippets": [
            "Asymptotic restriction does not imply moment polytope inclusion",
            "The moment polytope of matrix multiplication is not maximal",
            "Theorem 1.9",
            "Proposition 2.7",
            "Example 4.4",
        ],
        "caveats": "Unrefereed 2025 arXiv v1 preprint; nonmembership p_4 notin Delta(M_2) is an external theorem relied on conditionally, not re-proved in this lane.",
    },
    "WDGC13": {
        "authors": "Michael Walter, Brent Doran, David Gross, Matthias Christandl",
        "title": "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
        "version": "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) (2013) 1205-1208; DOI 10.1126/science.1232957",
        "url": "https://arxiv.org/abs/1208.0365",
        "fetched": "https://ar5iv.labs.arxiv.org/html/1208.0365",
        "response_ids": ["my0sn0whzrcsd0 (search)", "my0sn4bp94ztem (abstract)", "my0sn4untt22rb (ar5iv HTML)"],
        "used_labels": [
            "Main text three-qubit discussion: two full-dimensional entanglement polytopes, W class = upper pyramid, GHZ class = entire polytope",
            "Supplementary criterion (S4) and three-qubit example: lower pyramid lambda_max(1)+lambda_max(2)+lambda_max(3)<2 is outside all smaller polytopes",
            "Four-qubit W inequality lambda_max sums >=3 (used only as analogy)",
        ],
        "verified_ascii_snippets": [
            "the W class (the upper pyramid in Fig. 1) and the other for the GHZ class (the entire polytope, i.e., the union of both pyramids)",
            "Three Qubits",
        ],
        "caveats": "Inequality lambda_1+lambda_2+lambda_3>=2 for the W upper pyramid is read from the published theorem/supplementary text; no independent proof of the invariant-theoretic polytope classification is given in this lane.",
    },
    "BCFLN26": {
        "authors": "Matthias Christandl, Thomas C. Fraser, Itai Leigh, Harold Nieuwboer",
        "title": "On quantum functionals for higher-order tensors",
        "version": "arXiv:2604.18283v2 (18 Sep 2026); DOI 10.48550/arXiv.2604.18283",
        "url": "https://arxiv.org/abs/2604.18283",
        "fetched": "https://arxiv.org/abs/2604.18283",
        "response_ids": ["my0sivo3x38rsw (abstract)"],
        "used_labels": [
            "Abstract context: non-crossing (laminar) quantum functionals anchor new spectral points beyond previously known ones",
        ],
        "verified_ascii_snippets": ["On quantum functionals for higher-order tensors"],
        "caveats": "2026 preprint; not used as a proof premiss for any lane theorem; context only.",
    },
    "VZ26": {
        "authors": "Jeroen Zuiddam",
        "title": "The asymptotic spectrum of tensors is connected",
        "version": "arXiv:2611.34664v1 (25 Nov 2026); DOI 10.48550/arXiv.2611.34664",
        "url": "https://arxiv.org/abs/2611.34664",
        "fetched": "https://arxiv.org/abs/2611.34664",
        "response_ids": ["my0sixjqlxulfo (abstract)"],
        "used_labels": [
            "Abstract context: asymptotic spectrum evaluated at a fixed tensor is a closed interval; path-connectedness",
        ],
        "verified_ascii_snippets": ["The asymptotic spectrum of tensors is connected"],
        "caveats": "2026 preprint; context only, no lane theorem depends on it.",
    },
    "STRASSEN_CARRIED": {
        "authors": "Volker Strassen",
        "title": "The asymptotic spectrum of tensors / Relative bilinear complexity and matrix multiplication",
        "version": "J. reine angew. Math. 384 (1988) 102-152; 375/376 (1987) 406-443; Q~(M_2)=4 and R~(M_2)=2^omega carried via committed Round-17 lanes and 2503.22633 references",
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "fetched": "not re-fetched in this lane (carried/unverified primary metadata)",
        "response_ids": [],
        "used_labels": ["Q~(M_2)=4", "R~(M_2)=2^omega"],
        "verified_ascii_snippets": [],
        "caveats": "Not independently fetched; values are used only as explicitly cited external input for conditional omega statements.",
    },
    "KLEINBERG_CARRIED": {
        "authors": "Robert Kleinberg",
        "title": "A nearly tight upper bound on tri-colored sum-free sets in groups of even order",
        "version": "arXiv:1605.08416v1 (26 May 2016); carried via committed Round-17/18 sibling text",
        "url": "https://arxiv.org/abs/1605.08416",
        "fetched": "not re-fetched in this lane (carried)",
        "response_ids": [],
        "used_labels": ["Q~_M(T_trivial)=Q~_M(T_pauli)=2^{2H_2(1/3)} conditional"],
        "verified_ascii_snippets": [],
        "caveats": "Unrefereed v1; carried as explicitly conditional external premiss.",
    },
}

OPEN_PROBLEMS: List[Dict[str, str]] = [
    {
        "id": "OPEN-G1",
        "statement": "Does M(T)=M(S) imply F(T)=F(S) for every universal spectral point F? Proved for n=2 (rank); for n=3 conditional on the quantum-simplex equality; open in general. A counterexample would be a universal spectral point outside the quantum simplex.",
    },
    {
        "id": "OPEN-G2",
        "statement": "Is the map T -> Delta_T monotone under asymptotic restriction? No in the necessary direction (2503.22633v1 Theorem 1.9); whether Delta(S) subset Delta(T) implies S lesssim T is open and fails conditionally on omega>2 for Delta_4/M_2 if omega>2.",
    },
    {
        "id": "OPEN-G3",
        "statement": "Do T_trivial and T_pauli have M(T_trivial)=M(T_pauli) (or equal Delta_T)? Their B profiles and all constructive CVZ values agree; orbit non-LU; no exact ROI point separates them.",
    },
    {
        "id": "OPEN-G4",
        "statement": "Do the OA/AME(4,4) phase pair OA_plus/OA_minus have M(OA_plus)=M(OA_minus)? B profiles, maximal flat cuts and CVZ values agree; non-LU invariant 256 vs 208; M equality open.",
    },
    {
        "id": "OPEN-G5",
        "statement": "Does M(Y_3)=M(U_3) for the 3-level pair Y_3=Delta_3 and U_3=cw_2? A spectral separator exists iff R~(U_3)>3; omega>2 is sufficient, converse open.",
    },
    {
        "id": "OPEN-G6",
        "statement": "Construct a universal spectral point separating Delta_4 from M_2 (equiv. omega>2) or prove none exists; decide whether M/Delta equality implies asymptotic equivalence on balanced matched pairs.",
    },
    {
        "id": "OPEN-G7",
        "statement": "Does M/Delta determine coherent asymptotic subrank Q~ or asymptotic restriction on non-flat/balanced classes? Q~ is not a spectral point and fails multiplicativity.",
    },
    {
        "id": "OPEN-G8",
        "statement": "Exact coherent Q~(T_pauli), Q~(T_trivial) in [9/2^{4/3},4]; coherent vs monomial gap; construction of non-cut-determined spectral points outside entanglement-polytope functionals.",
    },
]

RESIDUAL_RISKS: List[str] = [
    "p_4 notin Delta(M_2) is Theorem 1.4 of unrefereed arXiv:2503.22633v1; the lane certifies p_4 in the full moment polytope exactly by rational squared weights but does not re-prove the nonmembership/minrank argument.",
    "The W-class upper-pyramid inequality lambda_1+lambda_2+lambda_3>=2 is taken from the published WDGC13 entanglement-polytope classification; not re-proved from invariants here.",
    "Strassen Q~(M_2)=4, R~(M_2)=2^omega and Kleinberg's tri-coloured rate are carried external inputs, not re-fetched/re-proved in this lane.",
    "D4/Q8 LU equivalence is cited from committed Round-17 text (explicit Q(sqrt2,i) unitary); this lane recomputes the profile ranks and non-flat mask but does not re-verify the 8x8 Fourier unitaries.",
    "Upper quantum functionals for non-laminar crossing theta are order-dependent and not spectral points; the lane restricts 'all CVZ spectral values agree' to singleton/laminar cases (all theta for n=3).",
    "Bounded exact certificates (support <=512, local dim <=8, Gram side <=64, p4 6 terms) certify finite facts only; no finite computation is promoted to an asymptotic theorem.",
    "T_trivial/T_pauli M/Delta equality, OA+/- M equality, Y3/U3 M equality and all omega-linked separation questions remain open; no separator is constructed on balanced matched-flat pairs.",
    "D4/Q8 group tensors (support 512) are distinct from the Round-18 duplicated-output T_{G,alpha} family (support d^2); no conflation is made, but cross-lane naming should be checked by the coordinator.",
    "No priority or novelty over CVZ, Strassen, Van den Berg-Christandl-Lysikov-Nieuwboer-Walter-Zuiddam, Walter-Doran-Gross-Christandl, BCFLN, VZ26 or committed sibling lanes is claimed.",
]
