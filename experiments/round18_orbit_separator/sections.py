"""Definitions, caps and theorem-statement metadata for lane
``round18_orbit_separator`` (R18OSEP-).  Pure data: imported by ``run_all``.
"""

LANE = "round18_orbit_separator"
OWNER = "round18-orbit-separator"
GOAL = "my0rmxio-n1hkoc"
PREFIX = "R18OSEP-"
BASE_COMMIT = "645964e"
TASK = (
    "exact orbit-closure / moment-polytope separators and determination "
    "(M(T) vs Delta_T) on the declared matched pairs"
)

DEFINITIONS = [
    ("parties", "[n] = {0,...,n-1}; canonical cut masks contain party 0: "
                "n=2: (1,); n=3: (1,3,5); n=4: (1,3,5,7,9,11,13)"),
    ("reduced state", "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; exact Gram matrix on "
                      "the smaller side of the cut; singleton Gram "
                      "G_i[a][b] = sum_rest T[a,rest] T[b,rest]"),
    ("profile B(T)", "for every canonical cut, the sorted non-increasing "
                     "eigenvalue tuple of the singleton/cut Gram"),
    ("M(T)", "closure{ B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }, compact, "
             "GL-local invariant, contains B(T)"),
    ("Delta_T", "moment polytope: closure{ (spec rho_1(gT),...,spec rho_n(gT)) } "
                "in the product of Weyl chambers; equal to pi(M(T)); for n=3 "
                "the map pi is a bijection, so M(T) = Delta_T as sets"),
    ("1PS limit oracle", "for rational T, a rational pre-filter S = (x)_i S_i and "
                         "integer exponent vectors a=(a_i), the top-weight "
                         "sub-tensor of (x)_i S_i T is an exact limit point of "
                         "the orbit closure (Theorem OS-1)"),
    ("support functional", "Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma> for "
                           "rational w; equals the orbit-supremum "
                           "sup_{mu in M(T)} <w, pi(mu)>"),
    ("orbit-supremum", "F_psi(T) = sup_{mu in M(T)} psi(mu) for continuous psi; "
                       "M-determined and restriction-monotone"),
    ("universal spectral point", "CVZ17 Sec. 1.1 axioms (S1) xi(<r>_k)=r, "
                                 "(S2) S<=T => xi(S)<=xi(T), "
                                 "(S3) xi(S (x) T)=xi(S) xi(T), "
                                 "(S4) xi(S (+) T)=xi(S)+xi(T)"),
    ("slice space / maxrank", "W(T) = span of the party-0 slices M_a of T, "
                              "a subspace of Mat_{d1 x d2}; "
                              "maxrank(W) = max{rank M : M in W}"),
    ("det-cubic invariant", "for dims (3,3,3), F_T(x) = det(sum_a x_a M_a) is a "
                            "ternary cubic; under T -> (A_0 (x) A_1 (x) A_2)T "
                            "one has F_{T'}(x) = det(A_1) det(A_2) F_T(A_0^T x), "
                            "so the projective equivalence class of F_T is a "
                            "GL(C)-invariant (hence Delta is constant on the "
                            "class of tensors with a given cubic class)"),
    ("fields", "exact Python int, fractions.Fraction over Q, ordered pairs for "
               "Gaussian rationals Q(i) (only for cubic factorization "
               "certificates); no floats, no random numbers, no clock, no "
               "third-party import in owned modules"),
    ("caps", "support <= 256; Gram side <= 16; charpoly side <= 16; 1PS "
             "exponent grids <= 8^3 (3-party) and <= 5^4 (4-party); pre-filter "
             "families <= 9 matrices; simplex pivot cap 4000; cited polytope "
             "vertex lists <= 330 vertices"),
]

THEOREMS = [
    ("OS-1", "exact 1PS limit lemma: for rational T, rational invertible "
             "pre-filter S and integer exponents a, "
             "A * top_weight_tensor(A^{-1} T, a) is an exact limit point of the "
             "orbit closure GL . T, hence its normalised singleton Gram "
             "spectra give a certified point of Delta_T (proved, exact)"),
    ("OS-2", "three-qubit determination and corrected polytopes: using the "
             "primary machine-readable vertex data of arXiv:2510.08336v1 the "
             "Kronecker polytope of shape 2x2x2 has 5 vertices (it is NOT the "
             "8-vertex cube of lambda in [1/2,1]^3) and the W tensor polytope "
             "has 4 vertices; the support functional w=(-1,-1,-1) takes -3/2 on "
             "Delta(D_2)=Kronecker and -2 on Delta(W_3) (proved, conditional on "
             "the cited data)"),
    ("OS-3", "determination of the declared 3x3x3 moment polytopes "
             "(proved, conditional on cited Nurmiev classification, Theorems "
             "5.7/5.13/5.22 and Table C.4 of arXiv:2510.08336v1 plus the "
             "standard Kempf-Ness equivalence 'semistable <=> uniform point in "
             "Delta_T'): Delta(Y_3)=Delta(Delta_3)=Delta(S_prime)="
             "Delta(U_3_cw2)=Kronecker_3x3x3 and Delta(T_sk)=Delta(D) with "
             "T_sk = D = e_0^e_1^e_2 exactly; consequently for n=3 "
             "M(Y_3)=M(U_3_cw2)=M(S_prime) and M(T_sk) != M(S_prime)"),
    ("OS-4", "exact rational support-functional separator of the matched flat "
             "pair T_sk / S_prime: w=(-1,-1,1,-1,-1,1,1,-1,-1) has exact values "
             "Lambda_w(T_sk) = -1 and Lambda_w(S_prime) = 1/3 (gap 4/3), "
             "certified by exact maximisation over the cited vertex lists; "
             "Lambda_w is an orbit-supremum and M-determined (proved, "
             "conditional on OS-3)"),
    ("OS-5", "exact rational separator for the matched pair Delta_4 / M_2 in "
             "C^4 (x) C^4 (x) C^4: the cited inequality h=(-1,0,0,-1|0,0,1,1|"
             "1,1,0,0) of arXiv:2510.08336v1 holds on Delta(M_2) "
             "(min over the 181 cited M_2 vertices is 0) and fails on the "
             "Kronecker polytope (min -1/6); w = -h gives Lambda_w(Delta_4) = "
             "1/6 and Lambda_w(M_2) = 0; exact LP certificates show "
             "p_4 = (1/2,1/2,0,0|1/3,1/3,1/3,0|1/4,1/4,1/4,1/4) and "
             "p_paper = (1/2,1/6,1/6,1/6|1/2,1/2,0,0|1/4,1/4,1/4,1/4) are "
             "vertices of the cited Kronecker polytope and are not in "
             "Delta(M_2) (proved, conditional on the cited vertex data, which "
             "is 'with high probability' for 4x4x4)"),
    ("OS-6", "slice/dual invariants are not spectral points: the party-0 slice "
             "invariant maxrank(W) is GL-invariant, normalised, direct-sum "
             "additive and restriction-monotone, but fails tensor "
             "multiplicativity with the exact witness T = |000>+|011>+|111> "
             "(maxrank(T)=2, maxrank(T (x) T)=3 < 4), so it is not a universal "
             "spectral point; on T_sk/S_prime it is coarser than the M-region "
             "separation of OS-3/OS-4 (proved, exact)"),
    ("OS-7", "honest negatives and scope: the four-party pairs "
             "T_trivial/T_pauli, OA_plus/OA_minus and m0/m1 admit no exact "
             "determination in this lane (no cited classification of 4-party "
             "4-dimensional moment polytopes is available); exact 1PS limit "
             "catalogues are recorded but unequal finite limit-point sets do "
             "not prove Delta-inequality; no new universal spectral point is "
             "constructed and no omega>2 claim is made (negative/open)"),
]

OPEN_PROBLEMS = [
    ("OPEN-OSEP-1", "M(T_trivial) = M(T_pauli)? (four-party; only finite "
                    "1PS limit catalogues and torus blindness available)"),
    ("OPEN-OSEP-2", "M(OA_plus) = M(OA_minus)? (four-party)"),
    ("OPEN-OSEP-3", "M(m0) = M(m1)? (four-party non-flat pair; exact diagonal "
                    "and non-diagonal 1PS limit catalogues differ)"),
    ("OPEN-OSEP-4", "unconditional 4x4x4 moment polytopes: the Kronecker, U_4, "
                    "M_2 and P_4 vertex data of arXiv:2510.08336v1 are "
                    "computed probabilistically ('high probability'); an "
                    "independent deterministic proof of p_4 notin Delta(M_2) "
                    "remains open beyond cited VBCLNWZ25 Theorem 1.4"),
    ("OPEN-OSEP-5", "does there exist a universal spectral point separating "
                    "Delta_4 and M_2? (equivalent to omega > 2; open, no claim)"),
    ("OPEN-OSEP-6", "which of the 25 SL-unstable 3x3x3 polytopes is realized "
                    "by a given rational 3x3x3 tensor with non-squarefree "
                    "det-cubic? requires the non-squarefree classification "
                    "beyond the declared representatives"),
    ("OPEN-OSEP-7", "M-region determination for 4-party tensors (T_trivial, "
                    "T_pauli, OA_pm, m0, m1): requires a classification of "
                    "4-party 4-dimensional moment polytopes or a certified "
                    "scaling algorithm"),
]

RESIDUAL_RISKS = [
    "All 3x3x3 determination results (OS-2, OS-3, OS-4) are conditional on the "
    "cited Nurmiev orbit classification [Nur00b, DdGM23] as used in "
    "arXiv:2510.08336v1 (Theorems 5.7, 5.13, 5.22, Prop 5.6, Table 5.28) and on "
    "the standard Kempf-Ness equivalence 'SL-semistable <=> uniform point in "
    "Delta_T'; these are not re-proved in-lane.",
    "The 4x4x4 vertex data (OS-5) is 'with high probability' per the source "
    "(arXiv:2510.08336v1 Remark 6.8); the lane verifies the arithmetic "
    "consequences exactly but cannot certify the vertex lists themselves.",
    "The 3x3x3 vertex data are stated to be computed with certainty in the "
    "source (Theorem 3.6 / Section 5.2-5.4); the transcription is verified only "
    "against published vertex counts (Table C.4) and internal consistency "
    "(normality, sortedness, inclusion chain).",
    "Limit-point catalogues are bounded by declared caps and certify finite "
    "facts only; unequal enumerated limit-point sets are evidence, never a "
    "proof of Delta-inequality.",
    "det-cubic factorization certificates are verified for the specific "
    "displayed factorizations only; the lane does not implement a general "
    "ternary-cubic factorizer.",
    "Exact LP certificates use a lane-internal Fraction simplex with cap 4000 "
    "pivots; every returned membership certificate is re-verified exactly, and "
    "infeasibility is reported as 'lp_infeasible' (a cap hit would also be "
    "reported, and is checked not to occur).",
    "No new universal spectral point, no asymptotic restriction separation, no "
    "omega > 2 claim, and no priority/novelty over arXiv:2510.08336v1, "
    "VBCLNWZ25, WDGC13, CVZ17 or committed sibling lanes is claimed.",
]
