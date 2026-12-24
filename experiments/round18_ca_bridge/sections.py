"""Declarations and narrative sections for the Round-18 lane `round18_ca_bridge`.

This module contains only *declared* material: model axioms, definitions of the
exact cost coordinates, theorem statements (with fields, hypotheses and scope),
the obstruction/gap register, open problems and primary-source provenance.
All numeric certificates are computed in ``core.py``.

No floating point, no randomness, no wall clock, no sibling-lane import.
"""

from __future__ import annotations

LANE = "round18_ca_bridge"
OWNER = "round18-ca-bridge"
ROUND = 18
PREFIX = "R18CAB-"
COMMAND = "python3 -m experiments.round18_ca_bridge.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_bridge.py"

STATUS_LABELS = ["proved", "independently reproduced", "numerically supported",
                 "conjectural", "refuted"]

# ---------------------------------------------------------------------------
# Conventions, fields, caps
# ---------------------------------------------------------------------------

CONVENTIONS = {
    "lane": LANE,
    "owner": OWNER,
    "round": ROUND,
    "prefix": PREFIX,
    "fields": {
        "tensor_amplitudes": "Q; boundary tensors are 0/1 indicator tensors of a Boolean map (amplitude 1, unnormalised)",
        "central_arithmetic": "Python integers, GF(2) bit-mask polynomials on Z_N, exact integer Gram matrices and exact rational (Fraction / fraction-free) linear algebra",
        "spectra": "exact labelled eigenvalues of rho_A(T) = Tr_{A^c}|T><T| / <T,T>; for additive graph tensors the flat spectrum is certified by rank and the exact integer identity G^2 = 2^{N-lambda} G on G = M M^T",
        "no_floating_point": True,
        "no_randomness": True,
        "no_wall_clock": True,
        "no_sibling_lane_import": True,
    },
    "status_labels": STATUS_LABELS,
    "eca_rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; ring cell i is bit i, neighbours i-1, i+1 mod N",
    "ring_polynomial_convention": "GF(2)[Z_N] = GF(2)[S]/(S^N - 1); mask bit k is the coefficient of S^k; composition of linear layers is multiplication mod S^N - 1; the circulant transfer matrix P_p has row i bit j iff p_{(j-i) mod N} = 1",
    "leg_convention": "ring boundary tensor T = sum_{x in {0,1}^N} |x>_{x_0..x_{N-1}} tensor |Phi(x)>_{y_0..y_{N-1}}, 2N binary legs in the order (x_0,...,x_{N-1},y_0,...,y_{N-1})",
    "complete_profile_B": "B(T) = (Spec rho_A(T)) over ALL nonempty proper labelled leg subsets A of the 2N legs, multiplicities and cut labels included (both A and A^c; for a pure tensor the two spectra have the same nonzero eigenvalues and rank, so for two tensors on the same legs equality of the min-side characteristic polynomial on every complement pair is equivalent to equality of B)",
    "signed_radius_rho": "for a polynomial p in GF(2)[Z_N] with support supp(p), rho(p) = max_{k in supp(p)} min(k, N-k); rho(1) = 0; rho(0) is undefined/not used",
    "dependence_radius_delta": "delta(Phi) = smallest d >= 0 such that every output coordinate y_i depends only on inputs x_j with ring distance min((j-i) mod N, (i-j) mod N) <= d; delta = 0 for maps depending only on x_i (or on no input)",
    "status_of_cost_functionals": "presentation-level coordinates are functions of a presentation C; tensor-level coordinates are minima over presentations of the same tensor T or Pareto-set entry data; coordinate-wise minima need not be attained by one presentation and this is recorded explicitly",
    "no_physics": True,
}

# ---------------------------------------------------------------------------
# Model K axioms (R18CAB-01)
# ---------------------------------------------------------------------------

MODEL_K_AXIOMS = [
    ("K1_ring", "periodic ring Z_N of N >= 2 binary cells; cell i is bit i"),
    ("K2_layers", "presentation C = (N; (O_0,f_0),...,(O_{tau-1},f_{tau-1})): tau synchronous layers; layer s has a finite nonempty declared read-offset set O_s subset Z_N with arity a_s = |O_s| >= 1, and a Boolean local rule f_s : {0,1}^{O_s} -> {0,1} applied uniformly at every cell: y_i = f_s((x_{i+o})_{o in O_s}) (indices mod N); O_s need not contain 0 (a pure shift layer has O_s = {1})"),
    ("K3_boundary_tensor", "T(C) = sum_{x in {0,1}^N} |x>_{x-legs} tensor |Phi_C(x)>_{y-legs} over Q, amplitudes 1, 2N binary legs; the graph of Phi_C determines Phi_C uniquely"),
    ("K4_classes", "U = all uniform Boolean CA presentations; A = additive GF(2)-affine presentations (each f_s affine, transfer polynomial p_s(S) = sum_{o in O_s} S^o in GF(2)[Z_N], p_C = prod_s p_s mod S^N - 1, offset b_C); R = reversible presentations (Phi_C bijective; for linear rules P_C invertible in GF(2)[Z_N], not necessarily a permutation matrix); P = partitioned presentations (some layer has O_s contained in a coset of a proper subgroup h Z_N, h > 1, e.g. blocked offsets {0, +-2^k}); W = window presentations (O_s = {-R_s,...,R_s} mod N)"),
    ("K5_cost_coordinates", "exact integer presentation-level coordinates declared in COST_COORDINATES below: depth tau, range R, spacetime volume V, gate count G, radius-window wire W_R, actual-read wire W_a, dependence radius delta, cut communication X_A, patch count p, sequential state bits M_stream"),
    ("K6_tensor_level", "tensor-level coordinates are minima over all presentations C with T(C) = T (coordinate-wise minima and the exact Pareto set); because for fixed N only finitely many offset sets and rules exist per bounded cost box, every minimum below is attained by an explicit presentation"),
    ("K7_static_profile", "B(T) is the complete labelled bipartite spectral profile of the 2N boundary legs (multiplicities and cut labels); for additive graph tensors T_P, B(T_P) is determined by the labelled matroid connectivity function lambda_P and conversely"),
    ("K8_symmetry", "all presentation cost coordinates are invariant under ring dihedral relabeling (cell rotations/reflections) and transform equivariantly under leg relabeling transporting T; in particular every cost coordinate is a leg-permutation-covariant function of (T, presentation)"),
    ("K9_local_invariance_of_B", "any tensor product of invertible single-leg linear maps (in particular bit-flip permutations on output legs) leaves B(T) unchanged exactly"),
]

COST_COORDINATES = {
    "tau": "depth = number of layers tau",
    "R": "interaction range = max_s R_s with R_s = max_{o in O_s} min(o mod N, N - (o mod N)) (R = 0 iff every O_s = {0}; a radius-R window presentation has O_s = {-R,...,R} mod N with arity min(N, 2R+1))",
    "V": "spacetime volume = N * tau (cell-updates; G = N * tau gate evaluations)",
    "W_R": "radius-window wire cost = N * sum_s (2 R_s + 2) (each cell-update gate reads a full window of 2R_s+1 cells and writes 1)",
    "W_a": "actual-read wire cost = N * sum_s (a_s + 1) (each gate reads exactly a_s = |O_s| inputs and writes 1)",
    "delta": "dependence radius delta(Phi) of the boundary Boolean map (tensor invariant, see conventions)",
    "X_A": "directed cut communication reads for a declared cell set A subset Z_N: X_A(C) = sum_s sum_{i in Z_N} #{o in O_s : 1_A(i+o) != 1_A(i)}",
    "p": "patch count = number of connected components of the co-dependency graph on input cells (i ~ j when some output depends on both and i ~ i' when they feed a common output)",
    "M_stream": "sequential/transducer state bits for a cell ordering pi: max over prefix cell cuts k of lambda_T(prefix_k) (equivalently log_2 of the exact minimal state dimension 2^{max_k lambda_T(prefix_k)})",
    "D_1": "tensor-level minimal unit-radius depth: shortest length tau of a product of tau radius-one masks in GF(2)[Z_N] equal to the transfer polynomial (0 only for the identity tensor; infinity if no such product exists, i.e. P not in the semigroup S_N)",
    "W_R_min": "tensor-level minimal radius-window wire cost over all presentations",
    "W_a_min": "tensor-level minimal actual-read wire cost over all presentations",
    "V_min": "tensor-level minimal spacetime volume over all presentations",
}

COMPOSITION_ALGEBRA = {
    "sequential": "C o C' = concatenate layers (C' first, then C); transfer polynomial p_{C o C'} = p_C p_{C'} mod (S^N - 1) for additive presentations; Phi_{C o C'} = Phi_C o Phi_{C'}",
    "repeated": "C^{o m} = m-fold sequential composition",
    "exact_laws": {
        "tau": "tau(C o C') = tau(C) + tau(C')",
        "V": "V(C o C') = V(C) + V(C') = N (tau(C) + tau(C'))",
        "G": "G(C o C') = G(C) + G(C')",
        "W_R": "W_R(C o C') = W_R(C) + W_R(C')",
        "W_a": "W_a(C o C') = W_a(C) + W_a(C')",
        "X_A": "X_A(C o C') = X_A(C) + X_A(C') for every fixed cell cut A",
        "R": "R(C o C') = max(R(C), R(C'))",
        "delta": "delta(Phi_C o Phi_{C'}) <= delta(Phi_C) + delta(Phi_{C'}) (subadditive)",
        "rho": "rho(p_C p_{C'}) <= rho(p_C) + rho(p_{C'}) mod (S^N - 1) (subadditive)",
    },
    "tensor_level_subadditivity": {
        "D_1": "D_1(T_{P Q}) <= D_1(T_P) + D_1(T_Q)",
        "W_R_min": "W_R_min(T_{P Q}) <= W_R_min(T_P) + W_R_min(T_Q)",
        "W_a_min": "W_a_min(T_{P Q}) <= W_a_min(T_P) + W_a_min(T_Q)",
        "V_min": "V_min(T_{P Q}) <= V_min(T_P) + V_min(T_Q)",
    },
    "matched_spectrum_closure": "in the commutative ring GF(2)[Z_N], if P' = (P^T)^{-1} = rev(P^{-1}) and Q' = rev(Q^{-1}) are the duality partners of invertible circulants P, Q, then rev((PQ)^{-1}) = P' Q'; so complete-spectrum-matched duality pairs are closed under sequential composition",
}

# ---------------------------------------------------------------------------
# Theorem index and statements
# ---------------------------------------------------------------------------

THEOREM_INDEX = {
    "R18CAB-01": "Model K declarations, exact cost coordinates and composition/repeated-execution algebra",
    "R18CAB-02": "Universal dependence-radius theorem: delta(Phi) <= sum_s R_s, W_R >= 2N(delta+tau) for all Boolean CA (nonlinear included); exact W_R_min(T_Phi) = 2N(delta(Phi)+1); min-depth with unbounded range is trivial",
    "R18CAB-03": "Additive ring-CA bridge formulas: delta = rho(P), W_R_min = 0 for P=1 and 2N(rho+1) for P!=1, exact depth-conditioned Pareto W_R_min(tau) = 2N(rho+tau) (tau>=1), V*X_A >= 2N rho(rho+1), exact unit-radius BFS depth D_1/reachability and exact Rule-150 depths",
    "R18CAB-04": "All-m analytic asymptotic static-vs-causal separation on the ring N = 2^m (m >= 3): identical complete labelled spectra, D_1 = 1 vs N/2 - 1, W_R_min = 4N vs N^2, exact order d = N/2, explicit inverse polynomial",
    "R18CAB-05": "Static-spectrum fiber / bridge-envelope theorem: circulant additive B-fibers are {P, rev(P^{-1})} (exact for all circulant P at N <= 7); Delta_W = 2N Delta_rho; Delta = 0 and singleton fibers for permutation (reversible linear) P; exact gap tables",
    "R18CAB-06": "No-go 1 (cut-determined / B-factorizable class): quantitative estimator error >= Delta_c/2, unbounded on the N = 2^m family; affine-coset separation (identity vs output complement: equal B, W_R_min 0 vs 2N)",
    "R18CAB-07": "No-go 2 (unlabeled / leg-permutation transport class): frame-depth pair T_{90,N,2^k} vs T_{102,N,2^{k+1}} has equal unlabeled spectra and causal depths differing by factor exactly 2",
    "R18CAB-08": "Reversible linear ring-CA class: permutation-shift subclass has exact bridge with zero gap (singleton B-fibers {S^s}; B determines D_1 = rho and W_R_min exactly); general reversible linear circulant rules are NOT zero-gap (audit D1 N=8 Rule150 masks 131/109: D_1 1 vs 3, W_R_min 32 vs 64)",
    "R18CAB-09": "Partitioned/blocked CA tradeoff: exact Frobenius decoupling identity (all linear radius-one rules), three declared presentations of the same Rule-150 tensor with exact cost vectors, exact coordinate-wise minima and lower bounds",
    "R18CAB-10": "Transducer / sequential streaming-state positive bridge: exact state cost 2^{M_stream(T)}, B-determined (party-regrouped profile); cell streaming is strictly coarser than the complete leg profile",
    "R18CAB-11": "Composition and repeated-execution cost theory: closure of matched-spectrum pairs, subadditivity, exact linear amplification on the N = 2^m Rule-150 family and static folding B(T) = B(d-T)",
    "R18CAB-12": "Obstruction and gap register O1-O8, open problems and primary-source provenance / novelty audit",
}

THEOREM_STATEMENTS = {
    "R18CAB-01": {
        "status": "proved",
        "statement": "Model K is declared by axioms K1-K9 with exact integer presentation-level cost coordinates (tau, R, V, G, W_R, W_a, delta, X_A, p, M_stream) and tensor-level minima (D_1, W_R_min, W_a_min, V_min). Sequential composition is exactly additive in tau, V, G, W_R, W_a and X_A, has R = max, and subadditive delta and rho.",
        "proof": "Direct from the definitions: concatenating the layer lists adds the layer lengths and the per-layer cost sums; the dependence radius of a composition of local maps with radii R_s is at most the sum of the radii; transfer polynomials multiply and the signed support radius is subadditive on Z_N (proved in R18CAB-03).",
        "hypotheses": "exact integer arithmetic; declared class U (and subclasses A, R, P, W)",
        "scope": "Model-specific; coordinates are declared, not claimed intrinsic to arbitrary causal networks or to physical spacetime.",
    },
    "R18CAB-02": {
        "status": "proved",
        "statement": "Let C be any presentation in class U (uniform Boolean CA, layers of range R_s, any local rules f_s) on Z_N with boundary map Phi_C. Define the dependence radius delta(Phi) as the smallest d such that every output y_i depends only on inputs x_j at ring distance <= d from i. Then (i) delta(Phi_C) <= sum_s R_s; (ii) for every non-identity tensor T_Phi, W_R(C) = N sum_s (2R_s+2) >= 2N(delta(Phi)+tau) >= 2N(delta(Phi)+1), tau * R(C) >= delta(Phi), and W_R_min(T_Phi) = 2N(delta(Phi)+1) exactly; (iii) the minimum depth over all unbounded-range presentations is 1 for every non-identity T_Phi, so depth alone is not a bridge coordinate; (iv) D_R(T_Phi) >= ceil(delta(Phi)/R) for every range budget R.",
        "proof": "(i) Induction on layers: after s layers output y_i depends on intermediate cells within distance sum_{r<s} R_r, and one more radius-R_s layer expands this to sum_{r<=s} R_r (ring distance never exceeds unwrapped displacement). (ii) W_R = 2N(sum_s R_s + tau) >= 2N(delta + tau) >= 2N(delta+1) since tau >= 1 for a non-identity map. Since the map is a uniform radius-delta CA, a single layer with O = {-delta..delta} and rule g(w) = (Phi(x))_0 for any completion x of w (well defined by the dependence condition) realises T_Phi with W_R = N(2delta+2) = 2N(delta+1). (iii) the same single-layer presentation. (iv) every layer has R_s <= R so tau R >= sum_s R_s >= delta.",
        "hypotheses": "class U, arbitrary N >= 2, arbitrary Boolean local rules (nonlinear allowed)",
        "scope": "Uniform translation-invariant CA on a periodic ring; the equality W_R_min = 2N(delta+1) uses that a single window layer of radius delta is an admissible presentation in class U. Bounded exhaustive certificates cover all 256 ECA rules at N=3 (T<=3) and N=4 (T<=2).",
    },
    "R18CAB-03": {
        "status": "proved",
        "statement": "In the additive class A on Z_N with transfer polynomial p = p_C in GF(2)[Z_N]: (i) delta(Phi_C) = rho(p) and rho(p_C) <= sum_s R_s for every presentation; (ii) W_R_min(T_P) = 0 for the identity tensor P = 1 and W_R_min(T_P) = 2N(rho(P)+1) exactly for P != 1, and the minimum of W_R over depth-tau presentations of T_P (tau >= 1) equals 2N(rho(P)+tau) exactly; (iii) for every presentation with layer radii R_s and R = max R_s, tau R >= rho(P); (iv) for a contiguous cell cut A of size m and every FULL-WINDOW presentation O_s={-R_s..R_s} satisfying R_s <= min(m, N-m), X_A(C) = sum_s 2R_s(R_s+1) and V(C) X_A(C) >= 2N rho(P)(rho(P)+1) (sparse-offset presentations do not obey this formula; audit D2 counterexamples); (v) D_1(T_P) is the shortest word length of P in the multiplicative semigroup S_N generated by the 7 radius-one masks on Z_N (D_1 = 0 for P = 1; D_1 = infinity if P is not in S_N); D_1(T_P) >= rho(P) with equality iff P is a product of rho(P) radius-one polynomials; S_N is closed under reversal and, on units, under inversion, and the duality involution rev o inv preserves S_N, so every B-fiber is entirely unit-radius reachable or entirely unreachable. (v') For N <= 13 exact BFS: |S_N| and the unreachable unit counts are tabulated; for N = 8,10,11,13 many invertible masks are not unit-radius reachable at any depth while all invertible masks are reachable for N <= 5 and N = 7.",
        "proof": "(i) output i depends on input j iff P[i,j] = 1, i.e. iff (j-i) mod N lies in supp(P); the maximum ring distance is rho(P). Layer support unwrapped lies in [-sum R_s, sum R_s] and reduction mod N never increases signed distance, so rho(p_C) <= sum R_s. (ii) W_R = 2N(sum R_s + tau) >= 2N(rho + tau); the single layer with O = signed support of P at radius rho attains 2N(rho+1), and padding with tau-1 zero-radius identity layers attains 2N(rho+tau). (iii) sum_s R_s <= tau R. (iv) for a contiguous arc of size m with R_s <= min(m, N-m), each signed offset d in 1..R_s contributes exactly 4d directed crossing reads, so the layer contributes sum_{d=1}^{R_s} 4d = 2R_s(R_s+1); then X_A = sum_s 2R_s^2 + 2 sum_s R_s >= 2 (sum R_s)^2/tau + 2 rho by Cauchy-Schwarz, and V X_A = N tau X_A >= 2N rho(rho + tau) >= 2N rho(rho+1). (v) a unit-radius presentation is a product of tau radius-one polynomials, so tau >= rho(product) = rho(P); exact shortest-word BFS over the semigroup S_N gives equality or detects non-membership (D_1 = infinity); reversal and inversion permute the radius-one generating set (rev(q) and q^{-1} for invertible radius-one q are radius-one or a power of q), so S_N and its unit subgroup are closed under rev and inv, hence under rev o inv.",
        "hypotheses": "additive GF(2)-linear class A on Z_N; (iv) requires the declared contiguous-arc cut regime R_s <= min(m, N-m)",
        "scope": "Additive graph tensors only; D_1 equality in (v) is a factorisation condition, verified exactly for the Rule-150 tables. rho(P) is a tensor-level invariant (the graph code determines P), not a function of B alone.",
    },
    "R18CAB-04": {
        "status": "proved",
        "statement": "Let N = 2^m with m >= 3, P = 1 + S + S^{-1} in GF(2)[Z_N] (Rule 150). Then: (a) ord(P) = d = N/2 = 2^{m-1}; (b) P^{-1} = U + R_j where U = sum_{k=0}^{N-1} S^k and R_j is the residue-class sum over k = j mod 3 with j = 2 for m even and j = 1 for m odd; (c) rho(P) = 1 and rho(P^{-1}) = N/2 - 1 = d - 1; (d) for 1 <= T <= d-1, rho(P^T) = T exactly; (e) the tensors T_P and T_{P^{-1}} have identical complete labelled profiles B(T_P) = B(T_{P^{-1}}) on all 2^{2N}-2 labelled cuts, are distinct, and have exact causal costs D_1(T_P) = 1, D_1(T_{P^{-1}}) = d - 1, W_R_min(T_P) = 4N, W_R_min(T_{P^{-1}}) = N^2, tau*R = 1 vs N/2 - 1, and (for FULL-WINDOW contiguous-arc presentations only) V*X_A >= 4N vs N^2 (N/2 - 1) (sparse read-offset presentations violate this formula; audit D2 counterexamples); the wire ratio is exactly N/4 -> infinity.",
        "proof": "(a) char-2 Frobenius: P^{2^{m-1}} = 1 + S^{2^{m-1}} + S^{-2^{m-1}} = 1 because 2^{m-1} = -2^{m-1} mod 2^m; P^{2^{m-2}} = 1 + S^{2^{m-2}} + S^{3*2^{m-2}} has three distinct monomials for m >= 3, so the order is exactly 2^{m-1}. (b) verified by exact residue-class multiplication in GF(2)[Z_N]: with U = R_0+R_1+R_2 and S^{N} = 1, N mod 3 = 1 (m even) or 2 (m odd); in both cases P(U + R_j) = 1 and rho(U + R_j) = N/2 - 1 since N/2 mod 3 is 2 (m even, excluded from support because j = 2) or 1 (m odd, excluded because j = 1) while N/2 - 1 is in the support. (c) immediate. (d) the unwrapped support of (1+S+S^{-1})^T is contained in [-T,T] and contains +-T with coefficient 1; for T <= N/2 - 1 < N/2 the signed radius is exactly T. (e) spectral equality is the duality identity B(T_P) = B(T_{P^T}) = B(T_{rev(P^{-1})}) (proved in R18CAB-05) with P symmetric, so rev(P^{-1}) = P^{-1}; distinctness follows from P^2 != 1 since d >= 4; costs follow from R18CAB-03 with rho(P) = 1, rho(P^{-1}) = N/2 - 1 and the explicit realisations P^1 = P and P^{d-1} = P^{-1}.",
        "hypotheses": "N = 2^m, m >= 3; GF(2)[Z_N]; exact integer/rational arithmetic",
        "scope": "Analytic for all m >= 3 (not a finite catalogue); bounded certificates m = 3..7 support it (N = 8..128) plus an exhaustive spectrum check on all 32767 canonical complement pairs (all 65536-2 labelled cuts) at N = 8.",
    },
    "R18CAB-05": {
        "status": "proved",
        "statement": "For an invertible graph tensor T_P over GF(2)^N (P circulant), the complete labelled profile B(T_P) equals B(T_Q) iff lambda_P = lambda_Q pointwise; code duality gives lambda_{C_P} = lambda_{C_{(P^T)^{-1}}} pointwise, so B(T_P) = B(T_{P^T}) = B(T_{rev(P^{-1})}). Within the circulant additive class at N <= 7 (exhaustive over all 2^N matrices) every B-fiber has size 1 or 2, every size-2 fiber is exactly {P, rev(P^{-1})}, and no singular coincidence occurs. Write C(T) = (D_1, rho, W_R_min, V*X): on a two-element fiber Delta_rho = |rho(P) - rho(P')| and Delta_W = 2N Delta_rho exactly, while Delta_D1 = |D_1(P) - D_1(P')| is computed by exact shortest-word BFS and need NOT equal Delta_rho (e.g. N = 5 pair {11,28}: rho equal (2,2) but D_1 = (4,3); N = 7 pair {14,110}: rho equal (3,3) but D_1 = (3,8)); if P is a permutation matrix (reversible linear shift) then rev(P^{-1}) = P, the fiber is the singleton {P} and Delta = 0; if P is not in the unit-radius semigroup S_N then D_1 = infinity for both members (duality preserves S_N), e.g. all six N = 6 duality pairs. Exact gap table for N <= 7, and Delta_rho = N/2 - 2 -> infinity on the R18CAB-04 family.",
        "proof": "Duality: for C <= GF(2)^{2N}, (proj_A C^perp)^perp = {v in proj_A : (v,0) in C}; this gives r_{C^perp}(A) = |A| - k + r_C(A^c) and lambda_{C^perp}(A) = lambda_C(A). For graph codes C_P^perp = C_{(P^T)^{-1}}. For a permutation P = S^s, P^{-1} = S^{-s} and rev(S^{-s}) = S^s = P, so the duality partner is P itself and the fiber is the singleton {P}; the labelled lambda function of a shift counts pairs split by the cut and determines the pairing {i <-> i+s}, hence s. The fiber classification is a bounded exact census (N <= 7) and the case N = 2^m is R18CAB-04.",
        "hypotheses": "additive circulant graph tensors on Z_N; fiber census N <= 7 exhaustive; general-N fiber classification is open beyond the analytic N = 2^m family and permutation case",
        "scope": "Bounded exact census N <= 7 plus proved analytic subfamilies; the general-N 'fiber size <= 2' statement remains conjectural (inherited R17CA-16(i)).",
    },
    "R18CAB-06": {
        "status": "proved",
        "statement": "No-go 1: let F be any functional that factors through the labelled connectivity profile lambda_T (cut-determined class), in particular any F = f(B(T)), any nonnegative linear price sum_A a_A lambda_T(A), or any CVZ quantum functional on additive tensors. Then F(T_P) = F(T_{P'}) on every complete-spectrum-matched pair, while the causal coordinates of R18CAB-04 differ by Delta_D1 = N/2 - 2, Delta_W = N^2 - 4N, Delta_{V X} -> infinity. Consequently for any estimator g(F(T)) of a causal coordinate c: sup over the pair of |c - g o F| >= |c(T_A) - c(T_B)|/2 = Delta_c/2, which is unbounded on the N = 2^m family; no cut-determined proxy has finite worst-case error on the additive ring-CA class. Secondary exact separation: the identity tensor T_id and its output-complement coset T_{x -> x+1} have B(T_id) = B(T_{comp}) (K9: output bit-flip is a local permutation) while W_R_min = V_min = 0 vs W_R_min = 2N, V_min = N.",
        "proof": "If F = f(B) then B(T_A) = B(T_B) forces F(T_A) = F(T_B); the triangle inequality gives |c(A) - g(F(A))| + |c(B) - g(F(B))| >= |c(A) - c(B)| = Delta_c, so at least one error is >= Delta_c/2. The affine-coset separation: B is invariant under local invertible leg maps (K9), the identity tensor has the depth-0 cost-0 presentation, and any presentation of the non-identity complement tensor has tau >= 1 layers with arity >= 1, so W_R >= N(0+2) = 2N and V >= N, attained by the radius-0 complement layer.",
        "hypotheses": "cut-determined / B-factorizable functionals on the additive ring-CA class; affine-coset statement in class A on Z_N for all N >= 2",
        "scope": "Scoped to cut-determined functionals and the declared class; it is not an impossibility theorem for arbitrary non-cut-determined static invariants or for nonlinear tensors whose causal cost is unknown.",
    },
    "R18CAB-07": {
        "status": "proved",
        "statement": "No-go 2 (transport/unlabeled class): let F be any functional invariant under arbitrary leg permutations (unlabeled/frame-orbit data, e.g. multiset of labelled cut spectra or any function of the unlabeled spectrum). For every N and k >= 0 the exact matrix identity P_90^{2^k} = S^{2^k} P_60^{2^{k+1}} holds in GF(2)[Z_N], giving T_{90,N,2^k}[x,y] = T_{102,N,2^{k+1}}[x, y'] with y'_j = y_{j+2^k}; hence F(T_{90,N,2^k}) = F(T_{102,N,2^{k+1}}) while in the unwrapped regime 2^{k+1} <= N/2 the exact unit-radius depths are D_1 = 2^k and D_1 = 2^{k+1} (factor exactly 2) and spacetime volumes differ by exactly 2. In addition every complete-spectrum-matched pair (in particular the R18CAB-04 family) is also matched by every leg-permutation-invariant functional. Presentation transport (ring dihedral relabeling) leaves all declared cost coordinates invariant by K8.",
        "proof": "P_90 = S + S^{-1}, P_60 = I + S^{-1}; char-2 Frobenius gives P_90^{2^k} = S^{2^k} + S^{-2^k} and P_60^{2^{k+1}} = I + S^{-2^{k+1}}, hence S^{2^k} P_60^{2^{k+1}} = S^{2^k} + S^{-2^k}. The entrywise tensor identity follows. Costs: delta(T_{90,N,2^k}) = rho(S^{2^k} + S^{-2^k}) = min(2^k, N - 2^k) = 2^k for 2^{k+1} <= N, and iterating rule 90 2^k times attains D_1 <= 2^k, so D_1 = 2^k by R18CAB-03(v); similarly D_1(T_{102,N,2^{k+1}}) = 2^{k+1} because P_60 is a radius-one polynomial with rho(P_60^{2^{k+1}}) = 2^{k+1} in the unwrapped regime.",
        "hypotheses": "unlabeled/leg-permutation-invariant functionals; regime 4*2^k <= N (equivalently N >= 2^{k+2}) for both tensors to be unwrapped; P_60 = I+S^{-1} (earlier labeled P_102/rule102 in error)",
        "scope": "No-go for transport/unlabeled static data; labeled spectral data does distinguish the two tensors in general (recorded in the certificates), so the no-go is specific to the unlabeled class.",
    },
    "R18CAB-08": {
        "status": "refuted",
        "statement": "Corrected reversible-linear statement (historical general no-separation claim refuted): for permutation shifts P=S^s, B(T_{S^s}) has singleton fiber {S^s}, D_1(T_{S^s})=rho(S^s)=min(s,N-s), W_R_min=0 for s=0 and 2N(rho+1) for s!=0; hence gap Delta=0 in the permutation-shift subclass. For general invertible circulant transfer matrices the reversible linear class is NOT zero-gap: N=8 Rule-150 mask 131 (inverse 109) is invertible/non-permutation and T_P vs T_{P^{-1}} have identical complete spectra with D_1=1 vs 3 and W_R_min=32 vs 64 (N=5 masks 19/13: 1 vs 2, 20 vs 30).",
        "proof": "For a permutation P = S^s, P^{-1} = S^{-s} and rev(P^{-1}) = S^s = P, so by R18CAB-05 the fiber of B(T_{S^s}) is the singleton {P}. The labelled lambda function counts pairs {x_i, y_{i+s}} split by the cut; the cut {x_0, y_t} separates shift s from shift t whenever t != s (certificates below), so the profile determines s. The shift tensor is realised by iterating the radius-1 shift min(s, N-s) times in the direction of the sign and no presentation can beat rho(S^s) by R18CAB-03(v).",
        "hypotheses": "permutation-shift subclass for the zero-gap statement; general invertible circulant P for the counterexample (N=8 mask131/inverse109, N=5 masks19/13)",
        "scope": "Exact bridge only for permutation shifts S^s; general reversible linear circulant rules (e.g. Rule 150) have matched-spectrum gaps, confirmed by audit D1; nonlinear reversible rules (ECA 51 complement, 105) remain outside this linear subclass.",
    },
    "R18CAB-09": {
        "status": "proved",
        "statement": "Partitioned/blocked CA tradeoff (all k >= 1, m >= 2, N = 2^k m, any radius-one linear rule R): P_R^{2^k} = sum_{o in supp(p_R)} S^{2^k o} (char-2 Frobenius), so T_{R,N,2^k} = tensor_{a<2^k} T_{R,m,1} under the leg relabeling x_{a + 2^k b} <-> (a,b), y_{a + 2^k b} <-> (a,b), where the decimated block rule has coefficient at d equal to the parity of #{o in supp(p_R) : o = d mod m}. For R = Rule 150 (p = 1 + S + S^{-1}) and m >= 3 (so q = 2^k <= N/3 < N/2) the same tensor T_{150,N,q} admits three declared presentations: P1 connected unit-radius (tau = q, R = 1, arity 3, W_R = W_a = 4N q, p = 1, V = N q); P2 blocked/partitioned (tau = 1, R = q, arity 3 with offsets {0, +-q}, W_R = 2N(q+1), W_a = 4N, p = q, V = N); P3 direct window (tau = 1, R = q, arity 2q+1, W_R = 2N(q+1), W_a = N(2q+2), p = 1, V = N). Exact tensor-level minima: D_1 = q, V_min = N, W_R_min = 2N(q+1), W_a_min = 4N, and coordinate-wise minima are NOT simultaneously attained. Lower bounds: tau R >= delta = q and W_R >= 2N(delta+tau) for all presentations (R18CAB-02); W_a >= 2N for every non-identity map, and W_a >= N(2 tau + 1) for every non-constant non-permutation map.",
        "proof": "Frobenius: (A+B)^{2^k} = A^{2^k} + B^{2^k} over GF(2) for commuting matrices, so P_R^{2^k} = sum_o S^{2^k o}; exponents reduce mod N = 2^k m to multiples of 2^k, and the coefficient at 2^k d is the parity of the number of o in supp(p_R) with o = d mod m, giving the stated decimated block rule on the m-ring. Exact costs are obtained by evaluating the declared coordinate formulas on P1, P2, P3, which are verified to realise the same tensor on all 2^N inputs. Minima: D_1 >= rho(P_150^q) = q and P1 attains; W_R_min = 2N(rho+1) by R18CAB-03; W_a_min: any presentation with tau >= 2 has W_a >= N(2 tau+1) >= 5N, and a single layer (tau = 1) realising the tensor must read at least the 3 distinct dependent offsets {0, +-q} so has arity >= 3 and W_a >= 4N, attained by P2; V_min = N since tau >= 1 for a non-identity map. Non-simultaneous attainment: a presentation with tau = 1 and W_a = 4N must have arity 3 and read exactly the three dependent offsets at range q, so it is P2 (p = q), whereas p = 1 requires either range-q window reads (P3, W_a = N(2q+2)) or depth q (P1, W_a = 4N q). The lower bound W_a >= N(2 tau+1) for non-constant non-permutation maps holds because a layer of arity 1 is a one-bit Boolean function, hence constant (forcing a constant map) or a permutation, so at least one layer has arity >= 2 and the rest have arity >= 1, giving sum a_s >= tau + 1.",
        "hypotheses": "N = 2^k m, m >= 3 for the exact cost vector statements (m >= 2 for the Frobenius identity); Rule 150 for the cost vectors",
        "scope": "Exact for the declared uniform CA model; the blocked presentation is a legitimate class-U presentation because its read offsets are {0, +-q} and its local rule is uniform across cells. The 'blocked' picture is thus a range/read-set tradeoff inside class U, not a different model; m = 2 is degenerate (P_150^{N/2} = 1) and excluded from the cost table.",
    },
    "R18CAB-10": {
        "status": "proved",
        "statement": "Transducer / sequential streaming-state bridge: let a sequential exact realization of T_Phi process cells in an order pi with a state register of q states cut after each prefix S_k. Then by the Schmidt rank bound q >= rank_{A(prefix_k)}(T) = 2^{lambda_T(A(prefix_k))} for every k, where A(S) = {x_i : i in S} union {y_i : i in S}; and the bound is attained simultaneously for all k by the canonical exact sequential contraction. Hence the minimal state dimension is 2^{M_stream(T; pi)} with M_stream(T; pi) = max_k lambda_T(A(prefix_k)), and the minimal transducer/streaming state cost M_stream(T) = min_pi max_k lambda_T(A(prefix_k)) is exactly a function of the party-regrouped labelled spectrum (hence of B(T)). M_stream is strictly coarser than the complete leg profile: at N = 5 Rule 150, M_stream = 4 while max over all labelled leg cuts is 5.",
        "proof": "Lower bound: the prefix cut separates processed from unprocessed cells; the tensor flattened at this cut is a sum over the q states, hence rank <= q, and for additive graph tensors rank = 2^{lambda}. Upper bound: the exact left-nested row-space contraction of a tensor (standard MPS construction) achieves bond dimension equal to the prefix rank at every cut. Since lambda on cell-party cuts is part of the labelled profile, M_stream is B-determined; the final strictness certificate exhibits the cut distinction between cell cuts (max 4) and general labelled leg cuts (max 5).",
        "hypotheses": "exact sequential tensor realization (finite-state transducer / streaming tensor network) of a ring boundary tensor; additive graph tensors for exact lambda values",
        "scope": "Positive bridge for the state/memory coordinate only; no claim that the delay, depth or wire of a streaming transducer is B-determined. Finite DP values are bounded certificates at the declared caps.",
    },
    "R18CAB-11": {
        "status": "proved",
        "statement": "Composition and repeated-execution cost theory: (a) the exact composition laws of R18CAB-01 hold; (b) complete-spectrum-matched duality pairs in GF(2)[Z_N] are closed under composition (rev((PQ)^{-1}) = rev(P^{-1}) rev(Q^{-1})); (c) every tensor-level coordinate in {D_1, W_R_min, W_a_min, V_min} is subadditive under composition, and rho, delta are subadditive; (d) repeated execution on the N = 2^m Rule-150 family: for 1 <= T <= d-1, rho(P^T) = T, D_1(T_{150,N,T}) = T, W_R_min = 2N(T+1), V_min = N and the static profile folds as B(T_{150,N,T}) = B(T_{150,N,d-T}), so the entire causal cost vector grows linearly in T while the static profile depends only on min(T, d-T); the maximal fold gap is at T = 1 vs d-1 with ratios (d-1)/1, W ratio (N^2)/(4N) = N/4 -> infinity.",
        "proof": "(a) R18CAB-01. (b) rev is a ring automorphism and inversion is a ring anti-automorphism, so rev((PQ)^{-1}) = rev(Q^{-1} P^{-1}) = rev(P^{-1}) rev(Q^{-1}) since the ring is commutative. (c) composition realises the composed map with concatenated layers, giving the stated inequalities; rho(pq) <= rho(p)+rho(q) by unwrapped support of a product and monotonicity of signed distance under reduction mod N. (d) R18CAB-04(d) plus the explicit realisations P^T and the folding B(T_P) = B(T_{P'}) applied to P^T and P^{-T} = P^{d-T}.",
        "hypotheses": "class U / class A as stated; the amplification formula is for N = 2^m, m >= 3",
        "scope": "Exact laws; bounded composition certificates for N <= 7 plus the analytic N = 2^m family.",
    },
    "R18CAB-12": {
        "status": "proved",
        "statement": "Obstruction and gap register O1-O8, open problems and provenance/novelty audit for the causal bridge lane.",
        "proof": "Register entries are each supported by the cited theorem or bounded certificate; no register entry is promoted beyond its scope.",
        "hypotheses": "as stated per register item",
        "scope": "Synthesis; includes honest gaps and open questions.",
    },
}

# ---------------------------------------------------------------------------
# Obstruction / gap register
# ---------------------------------------------------------------------------

OBSTRUCTION_REGISTER = [
    ("O1", "no-go", "Cut-determined / B-factorizable no-go (R18CAB-06): no function of B(T) or of the labelled connectivity profile can distinguish the all-m R18CAB-04 pairs; any estimator g o F of a causal coordinate has worst-case error >= Delta_c/2 which is unbounded on the N = 2^m family. Scoped to cut-determined functionals and additive ring-CA tensors."),
    ("O2", "no-go", "Unlabeled / leg-permutation transport no-go (R18CAB-07): no leg-permutation-invariant functional can distinguish the frame-depth pair T_{90,N,2^k} vs T_{102,N,2^{k+1}}, whose exact unit-radius depths differ by the factor 2. Scoped to the transport/unlabeled class; labelled spectra distinguish the pair."),
    ("O3", "corrected/refuted historical negative", "Permutation-shift subclass only: for P=S^s, B-fiber is {S^s} and Delta=0 (R18CAB-08 corrected). General reversible linear circulant rules have matched-spectrum gaps (N=8 Rule150 mask131/inverse109: D_1 1 vs3, W_R_min 32 vs64; audit D1); the earlier no-separation claim for all reversible linear CA is refuted."),
    ("O4", "scope warning", "Depth without a range bound is trivial (R18CAB-02(iii)): every non-identity uniform CA tensor has a depth-1 presentation of radius delta. Statements about 'depth cost' must fix the unit-radius budget (D_1) or a range cap (D_R, V with R <= R_cap); V_min = N for every non-identity tensor."),
    ("O5", "scope warning", "Cost is presentation-dependent (R18CAB-09): the same tensor T_{150,N,2^k} (m >= 3) has presentations with (tau, W_a, p) = (2^k, 4N 2^k, 1), (1, 4N, 2^k), (1, N(2^{k+1}+2), 1); coordinate-wise minima are not simultaneously attained. Tensor-level cost vectors must be read as coordinate-wise minima or Pareto data."),
    ("O6", "honest gap", "General-N B-fiber classification is open: the census is exhaustive only for N <= 7 (all circulant matrices), and the analytic families are the N = 2^m Rule-150 family and permutation matrices. Whether every circulant lambda-fiber has size <= 2 (duality) for all N remains conjectural (inherited R17CA-16(i))."),
    ("O7", "honest gap", "Nonlinear matched-spectrum separations are not delivered: at N = 3 T = 1 every pair in a complete-spectrum class has the same causal coordinates except the trivial affine identity/complement coset (radius-0 offset); no nonlinear pair with matched complete spectra and differing (delta, D_1, W_R_min) is found within the declared caps (N = 3 T <= 3, N = 4 T <= 2)."),
    ("O8", "conditional / scope", "All results are about the declared uniform CA / transducer model on a periodic ring with exact integer costs; no claim is made about Euclidean or other geometric prices, physical spacetime, quantum systems or worst-case circuit complexity outside class U. Nonlinear lower bound D_R >= ceil(delta/R) is not known to be tight in general."),
]

OPEN_QUESTIONS = [
    "General-N circulant lambda-fiber rigidity (size <= 2, duality generated), and the corresponding bridge gap Delta_rho(N) for general N.",
    "Non-cut-determined static invariants that separate matched-spectrum CA pairs (the only obstruction here is to cut-determined/B-factorizable functionals).",
    "Nonlinear uniform CA with matched complete spectra and strictly different (delta, D_1, W_R_min) at N >= 5 or deeper than the declared caps.",
    "Nonlinear reversible rules (e.g. ECA 105) and their exact cost fibers relative to the linear part.",
    "Tightness of D_R(T_Phi) >= ceil(delta(Phi)/R) for general Boolean CA (the additive factorisation condition is sufficient but may not be necessary for non-additive maps).",
    "Exact 2D / Cayley-graph analogues of the dependence-radius and wire formulas (not attempted here).",
]

# ---------------------------------------------------------------------------
# Provenance (primary literature consulted; exact pointers and caveats)
# ---------------------------------------------------------------------------

PROVENANCE = {
    "web_search_startup_response_id": "my0ruedlhsbhyo",
    "novelty_search_response_ids": ["my0rvmbik4mqrw", "my0rva4n4jvfc7"],
    "sources": [
        {
            "key": "MOW1984",
            "citation": "O. Martin, A. M. Odlyzko, S. Wolfram, 'Algebraic properties of cellular automata', Communications in Mathematical Physics 93(2) (1984) 219-258",
            "doi": "10.1007/BF01223745",
            "url": "https://doi.org/10.1007/BF01223745",
            "response_ids": ["my0rv083nfkp7s"],
            "use": "Background for the polynomial representation of finite additive (linear over GF(2)) cellular automata on a periodic ring and for the multiplicative-order description of the period; the polynomial framework GF(2)[Z_N] = GF(2)[S]/(S^N - 1) used in this lane.",
            "caveat": "The publisher page / full PDF was not fetched (paywalled page; the 20+ MB Wolfram CDN PDF exceeded the fetch size limit). Only the bibliographic metadata and abstract-level description were verified via search; no theorem number is quoted and no result of this lane depends on the paper.",
        },
        {
            "key": "HEDLUND1969",
            "citation": "G. A. Hedlund, 'Endomorphisms and automorphisms of the shift dynamical system', Mathematical Systems Theory 3 (1969) 320-375",
            "doi": "10.1007/BF01691062",
            "url": "https://portal.mardi4nfdi.de/wiki/Endomorphisms_and_automorphisms_of_the_shift_dynamical_system",
            "response_ids": ["my0rva4n4jvfc7", "my0rve8ohw739e"],
            "use": "Curtis-Hedlund-Lyndon description of shift-commuting continuous maps as finite-neighbourhood block maps and of automorphisms as invertible endomorphisms with finite local rule (cited for the finite-propagation / uniform-CA convention and for the reversibility terminology).",
            "caveat": "MaRDI review page fetched (response my0rve8ohw739e); the original 1969 article PDF was not fetched. No theorem number beyond the named Curtis-Hedlund-Lyndon theorem is quoted; the lane's own proofs are self-contained.",
        },
        {
            "key": "MORITA_HARAO_1989",
            "citation": "K. Morita, M. Harao, 'Computation universality of one-dimensional reversible (injective) cellular automata', Trans. IEICE Japan E-72(6) (1989) 758-762",
            "doi": "",
            "url": "https://globals.ieice.org/en_transactions/transactions/10.1587/e72-e_6_758/_p",
            "response_ids": ["my0rupopjogn53"],
            "use": "Background: partitioned cellular automata (PCA) are the standard device making reversibility local; context for the declared partitioned/blocked presentation class of R18CAB-09.",
            "caveat": "Search-surfaced bibliographic record only; direct fetch returned HTTP 405. Not used for any claim; no universality claim of this lane relies on it.",
        },
        {
            "key": "MORITA_IMAI_2001",
            "citation": "K. Morita, K. Imai, 'Number-conserving reversible cellular automata and their computation-universality', RAIRO Theoretical Informatics and Applications 35(3) (2001) 239-258",
            "doi": "10.1051/ita:2001123",
            "url": "https://www.numdam.org/item/ITA_2001__35_3_239_0/",
            "response_ids": ["my0ruwl9k43jzm"],
            "use": "Background on partitioned CA (triple-per-cell state, local reversibility) and on reversible CA computation-universality; context only.",
            "caveat": "Numdam abstract page fetched (response my0ruwl9k43jzm); no theorem of this lane is taken from it.",
        },
        {
            "key": "KASHYAP2007",
            "citation": "N. Kashyap, 'Matroid pathwidth and code trellis complexity', arXiv:0705.1384v1 (2007)",
            "doi": "10.48550/arXiv.0705.1384",
            "url": "https://arxiv.org/abs/0705.1384",
            "response_ids": ["my0rui9hj7ciu7"],
            "use": "Background for the sequential-state / trellis-width coordinate: minimum trellis state complexity equals matroid pathwidth and is NP-hard to compute; the lane's M_stream(T) is exactly the min-over-orderings max-prefix connectivity of the party-regrouped profile.",
            "caveat": "Abstract fetched (v1, response my0rui9hj7ciu7); no proof of NP-hardness is reproved here and the lane makes no computational-hardness claim.",
        },
        {
            "key": "PIROLI_CIRAC_2020",
            "citation": "L. Piroli, J. I. Cirac, 'Quantum cellular automata, tensor networks, and area laws', Phys. Rev. Lett. 125 (2020) 190402, arXiv:2007.15371v3",
            "doi": "10.1103/PhysRevLett.125.190402",
            "url": "https://arxiv.org/abs/2007.15371",
            "response_ids": ["my0rusflacrmn5"],
            "use": "Background only: the tensor-network (PEPU / bond-dimension) perspective on cellular automata spacetime tensors; this lane is entirely classical and makes no quantum statement.",
            "caveat": "Abstract fetched (v3, response my0rusflacrmn5); no quantum claim, no area-law claim and no physics interpretation is made.",
        },
    ],
    "novelty_statement": "The three novelty searches (startup my0ruedlhsbhyo; follow-up my0rvmbik4mqrw on static-spectrum vs minimal-depth/wire separations; my0rva4n4jvfc7 on Curtis-Hedlund-Lyndon finite propagation) surfaced classical CA algebra, partitioned CA and tensor-network background but no source reporting the exact fibre/gap bridge formulas, the all-m N = 2^m Rule-150 separation with exact W_R_min = N^2, or the exact universal W_R_min(T_Phi) = 2N(delta+1) theorem. No literature-priority claim is made beyond 'not found in the consulted sources'.",
    "internal_precursors_cited_not_imported": [
        "experiments/round17_ca/notes.md (R17CA-01/02/04/05/06/07/08/14/15)",
        "experiments/round17_ca_level5/notes.md (R17CA5-01/02/03/04/05, model L5, wire bound)",
        "experiments/round17_inverse/notes.md (Theorem 1 cut bound, Theorem 3 path exactness, Theorem 6/7, Theorem 11)",
        "experiments/round17_regular/notes.md (R17REG-09 additive CA no-go)",
        "experiments/round16_ca_lab/notes.md (ring graph tensor conventions, field separation)",
    ],
}
