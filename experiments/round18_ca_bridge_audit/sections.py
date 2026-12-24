"""Declared constants, source records, verdict ledger and registers.

Audit lane for Round-18 `round18_ca_spacetime` and `round18_ca_bridge`
(also reads `round17_ca_level5` as prior text-only context).  Claims are
audit findings prefixed ``R18CABA-``.
"""

from __future__ import annotations

LANE = "round18_ca_bridge_audit"
OWNER = "round18-ca-bridge-audit"
PREFIX = "R18CABA-"
ROUND = 18
AUDITED_HEAD = "a4a3a61"
COMMAND = "python3 -m experiments.round18_ca_bridge_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_bridge_audit.py"

TARGET_LANES = ("round18_ca_spacetime", "round18_ca_bridge")
RELEVANT_PRIOR_LANES = ("round17_ca_level5",)
TARGET_EXPECT = {
    "round18_ca_spacetime": {"prefix": "R18CA-", "claims": 11, "checks": 10},
    "round18_ca_bridge": {"prefix": "R18CAB-", "claims": 12, "checks": None},
}

OWNED_SOURCES = (
    "experiments/round18_ca_bridge_audit/__init__.py",
    "experiments/round18_ca_bridge_audit/claims.tsv",
    "experiments/round18_ca_bridge_audit/core.py",
    "experiments/round18_ca_bridge_audit/notes.md",
    "experiments/round18_ca_bridge_audit/run_all.py",
    "experiments/round18_ca_bridge_audit/sections.py",
    "tests/test_round18_ca_bridge_audit.py",
)

# Primary-source records fetched/verified by this audit.
SOURCES = (
    {
        "key": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "version": "published article; University of Salamanca repository copy, 12 pages",
        "response_ids": ["my0t19faw8rtbv", "my0t1f8iuusz8v"],
        "verified_statements": [
            "Theorem 1 (inverse transition dipolynomial D_{b/N}(x^N), CES algorithm)",
            "Theorem 2 (explicit inverse for r <= R)",
            "Theorem 3 (explicit inverse for R <= rbar < N)",
            "Corollary 4 (case r = R, R+1 gives D_k(x^N))",
            "Theorem 4 (Rule 150, (n,3)=1: inverse D_k(x^3)=1+sum_{i=1}^k(x^{3i}+x^{-3i}) mod x^n-1; n=3k+r)",
            "Table 2 (n=4,5 / 7,8 / 10,11 / 16,17) and Example 2 (n=10)",
        ],
        "quotes": [
            "Theorem 4. When ( n , 3 ) = 1 , the transition dipolynomial corresponding to the inverse of a reversible cellular automaton with Rule 150 and periodic boundary conditions is given, mod x n - 1 , by: T~n(x) = D_k(x^3) = 1 + sum_{i=1}^k (x^{3i} + x^{-3i}).",
            "the case R = 1 (see Encinas and del Rey, 2007)",
        ],
        "caveat": (
            "Target lanes attribute Theorem 4 correctly to HSMR2019.  Encinas-del-Rey (2007) "
            "was not independently fetched; only cited as background by HSMR2019."
        ),
    },
    {
        "key": "MOW1984",
        "authors": "O. Martin, A. M. Odlyzko, S. Wolfram",
        "title": "Algebraic Properties of Cellular Automata",
        "venue": "Communications in Mathematical Physics 93(2) (1984) 219-258",
        "doi": "10.1007/BF01223745",
        "url": "https://www-users.cse.umn.edu/~odlyzko/doc/arch/cellular.automata.pdf",
        "version": "published article; author-hosted 43-page PDF (also files.wolframcdn.com)",
        "response_ids": ["my0t19faw8rtbv", "my0t1dnclvt6kp"],
        "verified_statements": [
            "configuration characteristic polynomial and periodic reduction modulo x^N - 1 (Eq. 2.1-2.2)",
            "additive rule representable by multiplication by a fixed dipolynomial (Eq. 2.3-2.5)",
            "Rule 90 dipolynomial T(x)=x+x^{-1} (Sect. 3A, Eq. 3.2)",
            "author list, volume 93, pages 219-258, 1984, DOI 10.1007/BF01223745",
        ],
        "quotes": [
            "Originally published in Communications in Mathematical Physics, volume 93, pages 219-258 (March 1984).",
            "additive cellular automata satisfy an additive superposition principle ... represented by characteristic polynomials",
        ],
        "caveat": (
            "Target lanes record a metadata/search-snippet-only caveat (their PDF fetch exceeded size); "
            "this audit fetched the complete 43-page author-hosted PDF and confirms the background statements. "
            "No theorem number is relied on by either lane for the ring polynomial representation."
        ),
    },
    {
        "key": "HEDLUND1969",
        "authors": "G. A. Hedlund",
        "title": "Endomorphisms and automorphisms of the shift dynamical system",
        "venue": "Mathematical Systems Theory 3(4) (1969) 320-375",
        "doi": "10.1007/BF01691062",
        "url": "https://doi.org/10.1007/BF01691062",
        "version": "published article; metadata/review only (primary PDF not fetched)",
        "response_ids": ["my0t11evuto3tw"],
        "verified_statements": [
            "bibliographic metadata (author, title, journal, volume 3, pages 320-375, 1969, DOI)",
            "Curtis-Hedlund-Lyndon finite-neighbourhood characterisation of shift-commuting maps (metadata/standard name)",
        ],
        "quotes": [
            "Endomorphisms and automorphisms of the shift dynamical system, Mathematical Systems Theory 3 (1969), 320-375, DOI 10.1007/BF01691062",
        ],
        "caveat": (
            "Only metadata/review-level verification; no theorem number quoted.  Both lanes use this "
            "only for terminology, not as a mathematical premise."
        ),
    },
    {
        "key": "PIROLI_CIRAC_2020",
        "authors": "Lorenzo Piroli, J. Ignacio Cirac",
        "title": "Quantum Cellular Automata, Tensor Networks, and Area Laws",
        "venue": "Physical Review Letters 125, 190402 (2020)",
        "doi": "10.1103/PhysRevLett.125.190402",
        "url": "https://arxiv.org/abs/2007.15371v3",
        "version": "arXiv:2007.15371v3 [quant-ph], 13 Oct 2020 (v1 30 Jul 2020, v2 28 Aug 2020); PRL published 2 Nov 2020",
        "response_ids": ["my0t11evuto3tw", "my0t1o5udj5a8o", "my0t1rlra5nnvh"],
        "verified_statements": [
            "exact author list is two authors: Lorenzo Piroli and J. Ignacio Cirac",
            "QCA identified with simple PEPU tensor networks of bond dimension independent of lattice size; area law; non-unitary channel classes",
        ],
        "quotes": [
            "Lorenzo Piroli    J. Ignacio Cirac",
            "We identify them, in any dimension, with simple tensor networks (PEPU) whose bond dimension does not grow with the system size.",
        ],
        "caveat": (
            "DISCREPANCY D9: round18_ca_spacetime lists a third author 'G. Sierra' in its sources record "
            "and notes heading; the actual paper (arXiv v3 / PRL 125, 190402) has only L. Piroli and J. I. Cirac. "
            "round18_ca_bridge records the author list correctly.  Background only; no quantum claim."
        ),
    },
    {
        "key": "KASHYAP2007",
        "authors": "Navin Kashyap",
        "title": "Matroid pathwidth and code trellis complexity",
        "venue": "arXiv:0705.1384v1 (2007); SIAM Journal on Discrete Mathematics (2009), DOI 10.1137/070691152",
        "doi": "10.48550/arXiv.0705.1384",
        "url": "https://arxiv.org/abs/0705.1384",
        "version": "arXiv:0705.1384v1, 10 May 2007; journal version 2009",
        "response_ids": ["my0t11evuto3tw"],
        "verified_statements": [
            "minimum trellis state complexity (trellis-width) equals matroid pathwidth; computing pathwidth of a representable matroid is NP-hard",
        ],
        "quotes": [
            "We relate the notion of matroid pathwidth to the minimum trellis state-complexity (which we term trellis-width) of a linear code, and to the pathwidth of a graph.",
        ],
        "caveat": (
            "Target lanes cite the 2007 arXiv v1 as background only and make no hardness claim; journal "
            "publication is 2009.  Consistent with target usage."
        ),
    },
)

STARTUP_WEB_SEARCH = {
    "queries": [
        "Hernandez Serrano Martin del Rey closed formula inverse reversible cellular automaton (2R+1)-cyclic rule Theorem 4 D_k(x^3)",
        "Applied Mathematics and Computation 357 2019 23-34 10.1016/j.amc.2019.03.060",
        "Martin Odlyzko Wolfram Algebraic properties of cellular automata 1984 Communications in Mathematical Physics 93 219-258",
        "Hedlund 1969 Endomorphisms and automorphisms of the shift dynamical system DOI 10.1007/BF01691062",
        "Piroli Cirac Sierra Quantum Cellular Automata Tensor Networks Area Laws arXiv 2007.15371v3",
        "Kashyap 2007 minimum trellis state complexity matroid pathwidth arXiv 0705.1384",
    ],
    "response_ids": ["my0t19faw8rtbv", "my0t11evuto3tw"],
}

# ---------------------------------------------------------------------------
# Verdict ledger: canonical target claim id -> (verdict, reason)
# ---------------------------------------------------------------------------

VERDICTS = {
    "R18CA-01": (
        "confirmed",
        "Declared model G axioms G1-G7, exact costs and spectra conventions are internally defined; "
        "only a minor G5 boundary blemish: M_cum(C)=n*(tau-1) evaluates to -n for tau=0 (empty identity presentation).",
    ),
    "R18CA-02": (
        "confirmed",
        "Closed-form inverse Q_n=D_k(S^3), support residue set, size 2k+1, rho(P_n)=1, "
        "rho(Q_n)=floor((n-1)/2), P_n != Q_n iff n>=5 and P_4=P_4^{-1} independently proved and "
        "recomputed exactly for all 78 n in [4,200] with 3 not dividing n (0 failures; target cap 38 values also confirmed).",
    ),
    "R18CA-03": (
        "confirmed",
        "Code duality C_{P_n}^perp=C_{Q_n}, lambda equality, flat reduced spectra and B(T_{P_n})=B(T_{Q_n}) "
        "independently proved and recomputed on all 1022 cuts n=5 and 16382 cuts n=7, sampled small-side cuts "
        "n=8,10,11,13,14,16 (272/420/506/702/812/1056), and 172 exact Gram/charpoly cuts; 0 mismatches.",
    ),
    "R18CA-04": (
        "qualified",
        "Causal-cone induction (i)-(iv) is valid for all deterministic model-G presentations and recomputed on "
        "the declared caps.  Statement (v) Omega(C) >= n*(2rho(P)+1) is false for the identity tensor P=1 with the "
        "empty tau=0 presentation allowed by G3/G5: Omega=0 < n; the proof parenthetical 'both sides 0' is wrong "
        "(RHS n*(2*0+1)=n).  Restriction to non-identity P or tau>=1 repairs it.",
    ),
    "R18CA-05": (
        "qualified",
        "A_min(T_P)=rho(P), minimum one-layer radius=rho(P), range-capped depth and the extensive separation "
        "for the distinct n>=5 pair are confirmed (table rows recomputed exactly).  Omega_min(T_P)=n*(2rho+1) "
        "fails at P=1 (true value 0 via empty presentation); the 'matched pair' at n=4 is degenerate because "
        "P_4=Q_4 is self-inverse (all listed values tie), so genuine separation starts at n>=5.",
    ),
    "R18CA-06": (
        "confirmed",
        "Scoped spectral-blindness no-go is immediate from B equality and the exact value gaps; the quantitative "
        "lower/upper bound statements and the cut-determined/fixed-order-bond subclaims are valid.  The CVZ "
        "subclaim is inherited (not independently re-proved here) and remains background/cited.",
    ),
    "R18CA-07": (
        "confirmed",
        "38 declared n in [4,60] with 3 not dividing n independently recomputed exactly; extended to n in [4,200] "
        "(78 values) with inverse convolution identity, residue support, size 2k+1, radii, symmetry and distinctness all passing.",
    ),
    "R18CA-08": (
        "confirmed",
        "Exhaustive lambda equality (1022 cuts n=5, 16382 n=7), sampled small-side cuts for n=8..16 and 172 exact "
        "Gram/flat/charpoly spot cuts independently recomputed with 0 lambda mismatches, 0 flat/rank/charpoly failures.",
    ),
    "R18CA-09": (
        "confirmed",
        "Exact additive radius-one BFS independently recomputed for all 13 declared n in {5,7,8,10,11,13,14,16,17,20,31,32,64}; "
        "depths 2,6,3,5,30,20,13,7,14,11,30,15,31 match; all-deterministic exact pinning at n in {5,8,16,32,64} confirmed.",
    ),
    "R18CA-10": (
        "confirmed",
        "rho(AB)<=rho(A)+rho(B) proof valid; rho(P_n^k)=k and dual code identity Q_n^k independently recomputed "
        "for all declared n and all k<=floor((n-1)/2) with 0 mismatches (rho(Q^k) first powers also confirmed).",
    ),
    "R18CA-11": (
        "confirmed",
        "Honest ties (unconstrained spacetime volume and peak memory), additive-linear BFS scope, bounded caps and "
        "non-claims are accurately stated; the tie statements are exact for the non-identity pair.  No geometric-price "
        "or quantum claim is made.",
    ),
    "R18CAB-01": (
        "qualified",
        "Model K declarations and composition algebra are mostly exact (N=5 example recomputed: tau 2, V 10, W_R 40, "
        "W_a 40, X_A 8; W_R/W_a formulas verified).  But (a) K4's linear reversible characterisation is false "
        "(an invertible linear matrix need not be a permutation matrix; Rule 150 for 3 not dividing N is reversible "
        "and not a permutation matrix); (b) K5's p is ambiguous for multi-layer/offset presentations and results/notes "
        "disagree; (c) K8 wording on fixed-cut X_A invariance is imprecise.",
    ),
    "R18CAB-02": (
        "confirmed",
        "Induction proof of delta(Phi)<=sum R_s and W_R(C)>=2N(delta+tau)>=2N(delta+1) is valid for all Boolean CA; "
        "single radius-delta window layer attains W_R_min=2N(delta+1) for non-identity tensors; W_a>=N(2tau+1) "
        "non-constant non-permutation proof valid.  N=3 (T=1..3) and N=4 (T=1..2) scans independently reproduce "
        "256/457 unique maps, min-depth hists {1:256} and {1:256,2:201}, delta hists {0:76,1:692} and {0:16,1:264,2:232}, 768/768 and 512/512 single-layer reconstructions.",
    ),
    "R18CAB-03": (
        "qualified",
        "delta=rho(P), W_R_min=0 for P=1 and 2N(rho+1) for P!=1, W_R_min(tau)=2N(rho+tau), tau*R>=rho, D_1>=rho, "
        "unit-radius semigroup table N<=13 and Rule-150 D_1/rhop/W_R_min tables all independently confirmed.  "
        "However (iv) is overbroad: X_A=sum 2R_s(R_s+1) and V*X_A>=2N rho(rho+1) hold for full-window presentations "
        "only, not all class-U/A presentations with sparse O_s (exact counterexamples D2).  The claims.tsv summary "
        "'W_R_min = 2N(T+1) for all rows' is also wrong when rho(P^T)!=T (D6).",
    ),
    "R18CAB-04": (
        "qualified",
        "All-m order d=N/2, inverse formula P^{-1}=U+R_j, rho(P^T)=T, full labelled spectrum equality, D_1=1 vs d-1, "
        "W_R_min=4N vs N^2 are independently proved/recomputed for m=3..7 (and formulas checked to m=12).  The "
        "V*X_A lower bound 4N vs N^2(N/2-1) inherits the sparse-offset failure of R18CAB-03(iv): a legal single-layer "
        "presentation O=supp(P^{-1}) on N=8 gives V*X_A=160 < 192.  The notes' '65536 labelled cuts' wording should be 65534 proper cuts.",
    ),
    "R18CAB-05": (
        "confirmed",
        "Exhaustive circulant B-fiber census N=2..7 independently recomputed (classes 4,8,16,27,58,107; histograms "
        "{1:4},{1:8},{1:16},{1:22,2:5},{1:52,2:6},{1:86,2:21}); all size-2 fibers are duality pairs, permutation shift "
        "fibers are singletons, Delta_W=2N Delta_rho, exact pair witnesses {7,26},{11,28},{14,110},{67,91} and all "
        "six N=6 pairs unreachable confirmed; composition closure algebra and N=5 all-pair profiles confirmed.  "
        "General-N fiber rigidity is correctly left conjectural.",
    ),
    "R18CAB-06": (
        "confirmed",
        "Estimator worst-case error >= Delta_c/2 derivation valid; exact gap values (D_1 halves 1,3,7,15,31 and W_R "
        "halves 16,96,448,1920,7936) match the exact pair values.  Affine output-complement coset: 16 affine rules x "
        "31 cuts = 496 charpoly comparisons 0 mismatches, identity/complement B-difference 0 on 7..136 cuts N=2..8.  "
        "Scoped to cut-determined/B-factorizable functionals; auxiliary V*X row inherits D2 qualification.",
    ),
    "R18CAB-07": (
        "qualified",
        "Matrix identity P90^q = S^q P102^{2q}, unlabeled multiset equality, labeled differing counts 32..52 and "
        "rho/D_1=1 vs 2 and 2 vs 4 are independently confirmed for all 12 rows N=8..13,k=0,1.  But the "
        "theorem_statements hypotheses string contains a contradictory/wrong weaker condition '2^{k+1} <= N': the "
        "exact factor-2 depth needs 4*2^k <= N (N>=2^{k+2}); N=6,k=1 refutes the weaker clause.  Also P_102=I+S^{-1} "
        "is ECA rule 60 under the lane's own ECA convention (rule 102 = I+S).",
    ),
    "R18CAB-08": (
        "refuted",
        "REFUTED as stated.  'A GF(2)-linear presentation is reversible iff its transfer matrix is a permutation "
        "matrix' and 'the reversible linear ring-CA class has no static-vs-causal gap' are false for standard "
        "bijective linear CA: e.g. N=8 Rule 150 P=1+S+S^{-1} mask 131 is invertible (rank 8, inverse mask 109), not "
        "a permutation matrix, and T_P, T_{P^{-1}} are distinct matched-spectrum tensors with D_1 1 vs 3 and "
        "W_R_min 32 vs 64 (N=5 mask 19/13 similarly).  R18CAB-04's own pair is in the reversible linear class.  The "
        "true narrow result (singleton fibers and no gap) holds only for permutation-matrix shifts S^s, confirmed for N=5,7,8.",
    ),
    "R18CAB-09": (
        "qualified",
        "Frobenius identity and 32 checks confirmed; P2/P3 realize the same tensor as P1; cost vectors tau,R,V,W_R,W_a "
        "and coordinate-wise minima D_1=q, V_min=N, W_R_min=2N(q+1), W_a_min=4N are exact.  But the p-coordinate is "
        "ambiguous/inconsistent: results.json stores P3 p=q while claims.tsv/notes state p=1, and P1 p=1 is hardcoded "
        "whereas the same composite-map functional used for P2/P3 gives q (D3).",
    ),
    "R18CAB-10": (
        "confirmed",
        "Schmidt-rank lower bound and exact left-nested/residual-automaton contraction argument are valid under the "
        "declared sequential tensor-network/transducer model; M_stream is B-determined because its cell-prefix cuts "
        "are labelled cuts.  15/15 prefix-rank certificates, Rule-150 M_stream=4 for both members N=5,7,8,10,11,13 "
        "(sums 12,20,24,32,36,44), shift N=7 M_stream=2 vs cell-cut max 6/all-leg 7, and strict coarsening counts "
        "1,6,10,25,51,105 (all-leg) / 0,0,8,8,47,91 (cell) all independently reproduced.",
    ),
    "R18CAB-11": (
        "confirmed",
        "Composition laws add tau,V,G,W_R,W_a,X_A and max R; duality closure rev((PQ)^{-1})=rev(P^{-1})rev(Q^{-1}) "
        "verified algebraically for all 249 capped pairs and at profile level for all 225 N=5 invertible pairs; "
        "repeated execution recomputed m=3..6 (D_1=T, rho=T, W_R_min=2N(T+1), N=8 folding mismatches 0).",
    ),
    "R18CAB-12": (
        "qualified",
        "Register mostly preserves honest gaps O4,O5,O6,O7,O8 and provenance is largely accurate, but O3 repeats the "
        "refuted R18CAB-08 reversible-linear no-separation claim; O7's 'N=4 T<=2 re-checked' has no corresponding "
        "complete-spectrum computation in results.json (only depth/delta scans); bridge provenance records are accurate "
        "(the Piroli author error is in the spacetime lane, D9).",
    ),
}

# ---------------------------------------------------------------------------
# Registers
# ---------------------------------------------------------------------------

DISCREPANCIES = [
    {
        "id": "D1",
        "severity": "major",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-01", "R18CAB-08", "R18CAB-12"],
        "summary": (
            "Reversible-linear mischaracterisation: 'linear presentation is reversible iff transfer matrix is a "
            "permutation matrix' and 'no separation inside reversible linear ring CA' are false for bijective "
            "linear CA; an invertible circulant matrix such as Rule 150 mask 131 on N=8 (inverse 109) is reversible "
            "and not a permutation matrix, and T_P vs T_{P^{-1}} is a distinct matched-spectrum pair with D_1 1 vs 3, "
            "W_R_min 32 vs 64 (N=5 masks 19/13: 1 vs 2, 20 vs 30)."
        ),
        "impact": "R18CAB-08 refuted as stated; true only for permutation-matrix shifts S^s (narrow subclass).",
    },
    {
        "id": "D2",
        "severity": "major",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-03", "R18CAB-04"],
        "summary": (
            "R18CAB-03(iv) contiguous-cut formula X_A=sum 2R_s(R_s+1) and lower bound V*X_A>=2N rho(rho+1) silently "
            "assume full-window read sets O_s={-R_s..R_s}.  Model K allows arbitrary nonempty O_s.  Counterexample a: "
            "N=8, P=S^{-1} mask 128, tau=1, O={-1}, R=1,rho=1,m=1 gives X_A=2 (formula 4), V*X_A=16 < 32.  "
            "Counterexample b: N=8, Q=P_150^{-1} mask 109, tau=1, O={0,+-2,+-3}, R=3,rho=3,m=4 gives X_A=20 "
            "(formula 24), V*X_A=160 < 192 (claimed asymptotic Q bound)."
        ),
        "impact": "Qualify R18CAB-03(iv), R18CAB-04 V*X_A lower bound and R18CAB-06 auxiliary V*X column to class-W/full-window presentations.",
    },
    {
        "id": "D3",
        "severity": "moderate",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-01", "R18CAB-09"],
        "summary": (
            "p-coordinate ambiguity/inconsistency.  K5 defines p only as components of the co-dependency graph on input "
            "cells.  On the composite map all three presentations of T_{150,N,q} have p=q; results.json stores P1 p=1 "
            "(hardcoded), P2 p=q, P3 p=q, while claims.tsv and notes table state P3 p=1.  Per-layer declared read-offset "
            "sets give P1=1, P2=q, P3=1, matching notes but not results.json P3."
        ),
        "impact": "Coordinate vectors in claims.tsv not reproducible from results.json; minima unaffected; define p explicitly.",
    },
    {
        "id": "D4",
        "severity": "moderate",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-07"],
        "summary": (
            "R18CAB-07 hypotheses string says 'regime 2^{k+1} <= N ... equivalently N >= 2^{k+2}', which is internally "
            "inconsistent.  Exact factor-2 depths need 4q=2^{k+2} <= N; at N=6,k=1 (2^{k+1}=4<=6 but 4q=8>6) both "
            "rho(P90^2)=2 and rho(P102^4)=2.  Also P_102=I+S^{-1} is ECA rule 60 under the lane's own ECA convention "
            "(rule 102 = c xor h = I+S)."
        ),
        "impact": "Correct hypothesis text to 4*2^k<=N; rename polynomial or rule label.",
    },
    {
        "id": "D5",
        "severity": "minor",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-03"],
        "summary": (
            "notes.md section 4.1 unit-radius reachability table has wrong max_word_length entries for N=2,3,4,6,9,12: "
            "notes list 1,1,1,5,7,7 but correct/results values are 2,2,3,4,11,9.  Semigroup sizes, unit counts and "
            "unreachable counts in the same table are correct."
        ),
        "impact": "Documentation-only; results.json correct.",
    },
    {
        "id": "D6",
        "severity": "moderate",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-03"],
        "summary": (
            "claims.tsv R18CAB-03 says 'D_1 = T and W_R_min = 2N(T+1) for all Rule-150 rows N in {5,7,8,10,11,13}'.  "
            "D_1=T is correct, but W_R_min=2N(rho(P^T)+1) and differs from 2N(T+1) whenever rho(P^T)!=T: e.g. N=7,T=6 "
            "rho=3, W_R_min=56 vs 98; N=11,T=8 rho=3, W_R_min=88 vs 198; N=13,T=7 rho=4, W_R_min=130 vs 208."
        ),
        "impact": "Correct claim summary; results.json and notes table already use 2N(rho+1).",
    },
    {
        "id": "D7",
        "severity": "minor",
        "lane": "round18_ca_spacetime",
        "claims": ["R18CA-01", "R18CA-04", "R18CA-05"],
        "summary": (
            "Identity edge case: model G allows the tau=0 empty identity presentation with Omega=0, while "
            "R18CA-04(v) states Omega(C)>=n(2rho+1)=n for P=1 and R18CA-05 states Omega_min(T_P)=n(2rho+1)=n.  "
            "True Omega_min(T_id)=0.  The proof parenthetical 'for identity rho=0, tau=0, both sides 0' is wrong "
            "since n(2*0+1)=n.  Related G5 boundary formula M_cum(C)=n(tau-1) gives -n at tau=0."
        ),
        "impact": "Restrict Omega statements to non-identity P / tau>=1; define M_cum as n*max(tau-1,0).",
    },
    {
        "id": "D8",
        "severity": "minor",
        "lane": "round18_ca_spacetime",
        "claims": ["R18CA-05"],
        "summary": (
            "R18CA-05 states the matched pair for n>=4; at n=4 P_4=Q_4 is self-inverse (rho=1), so all listed "
            "separation coordinates tie (1 vs 1, 3n=12 vs 12).  Distinct matched tensors begin at n>=5 (as "
            "R18CA-02(iv)/R18CA-03 state)."
        ),
        "impact": "Restrict distinct-pair separation claim to n>=5; formulas still hold as equalities at n=4.",
    },
    {
        "id": "D9",
        "severity": "minor",
        "lane": "round18_ca_spacetime",
        "claims": ["provenance"],
        "summary": (
            "PIROLI2020 source record lists three authors 'L. Piroli, J. I. Cirac, G. Sierra'; the actual paper "
            "arXiv:2007.15371v3 / PRL 125, 190402 (2020) has only Lorenzo Piroli and J. Ignacio Cirac.  The notes "
            "heading 'Piroli-Cirac-Sierra v3' repeats the error; round18_ca_bridge has the correct two-author record."
        ),
        "impact": "Citation-only error (background; no theorem or claim used); correct author list.",
    },
    {
        "id": "D10",
        "severity": "minor",
        "lane": "round18_ca_bridge",
        "claims": ["metadata", "R18CAB-09"],
        "summary": (
            "conventions.caps/partitioned_cases in results.json and manifest lists [[8,1],[8,2],[16,2],[16,3],[12,2]] "
            "but the actual partitioned presentations/checks use (6,1),(10,1),(12,1),(12,2) (Frobenius checks use "
            "(4,1),(6,1),(8,1),(8,2)).  composition_pair_samples=80 whereas actual pairs checked are 9+120+120=249 "
            "(cap 120 per N)."
        ),
        "impact": "Metadata/caps text stale; results computations unaffected.",
    },
    {
        "id": "D11",
        "severity": "minor",
        "lane": "round18_ca_bridge",
        "claims": ["R18CAB-12"],
        "summary": (
            "O7 says 'N=4, T<=2 has no cross-depth matched complete spectrum (inherited, re-checked)'; results.json "
            "contains only N=3,T=1 complete-profile census and N=3/N=4 depth+delta scans, no N=4 complete-spectrum check."
        ),
        "impact": "Unverified inherited subclaim; mark as inherited rather than re-checked unless computed.",
    },
    {
        "id": "D12",
        "severity": "minor",
        "lane": "both",
        "claims": ["schema"],
        "summary": (
            "Both target claims.tsv files use bare numeric ids '01'..'11'/'01'..'12' while manifests declare prefixes "
            "R18CA-/R18CAB- and notes cite prefixed ids.  This audit's ledger maps manifest prefix + row id to the "
            "canonical prefixed id; no id collision or missing claim."
        ),
        "impact": "Convention mismatch only; covered 23/23 claims.",
    },
]

QUALIFICATIONS = [
    {
        "id": "Q1",
        "targets": ["R18CA-04", "R18CA-05"],
        "text": "Omega results require the identity tensor exception (D7); A_min and one-layer-radius formulas are unaffected.",
    },
    {
        "id": "Q2",
        "targets": ["R18CAB-03", "R18CAB-04", "R18CAB-06"],
        "text": "X_A formulas and V*X_A lower bounds must be read for full-window (class W) presentations, not sparse read-offset presentations.",
    },
    {
        "id": "Q3",
        "targets": ["R18CAB-08"],
        "text": "Singleton B-fibers and zero gap are true for permutation-matrix shifts S^s (the narrow subclass); the reversible linear class (all invertible circulant P) has large matched-spectrum gaps (R18CAB-04).",
    },
    {
        "id": "Q4",
        "targets": ["R18CAB-01", "R18CAB-09"],
        "text": "The p coordinate is presentation-level and needs an explicit definition (declared-offset per-layer vs composite functional dependence); reported values differ across notes/claims/results.",
    },
    {
        "id": "Q5",
        "targets": ["R18CAB-10"],
        "text": "M_stream=min_pi max_k lambda(cell prefix) is a bond/state dimension bound under standard sequential exact tensor-network/automaton semantics; delay/width/wire are not claimed B-determined.",
    },
    {
        "id": "Q6",
        "targets": ["R18CA-06", "R18CAB-06"],
        "text": "No-go scope is cut-determined / B-factorizable / leg-permutation-invariant functionals on the declared additive ring-CA class; CVZ identification is inherited, not independently re-proved.",
    },
    {
        "id": "Q7",
        "targets": ["R18CAB-07"],
        "text": "Unlabeled/transport no-go needs the corrected unwrapped regime 4*2^k<=N (N>=2^{k+2}); the P_102 label is rule 60 in the lane's own ECA numbering.",
    },
    {
        "id": "Q8",
        "targets": ["R18CA-09", "R18CAB-03"],
        "text": "Exact additive BFS depths are exact only within additive GF(2)-linear layers (or unit subgroup for unit targets); nonlinear layers are only lower-bounded by rho.",
    },
]

OPEN_RISKS = [
    {
        "id": "R1",
        "text": "General-N circulant B-fiber rigidity (size <=2, duality) remains conjectural beyond the exhaustive N<=7 census and analytic N=2^m/permutation families.",
    },
    {
        "id": "R2",
        "text": "No geometric-price separator is delivered; the no-gos cover cut-determined/unlabeled functionals only and CVZ functional identification is inherited.",
    },
    {
        "id": "R3",
        "text": "Exact all-deterministic radius-one depth is pinned only where additive BFS equals rho (n=5,8,16,32,64); shorter nonlinear presentations above rho are not excluded.",
    },
    {
        "id": "R4",
        "text": "Nonlinear matched complete-spectrum causal separations exist only in the N=3,T=1 affine identity/complement coset; the N=4,T<=2 inherited re-check is absent from artifacts.",
    },
    {
        "id": "R5",
        "text": "Primary-source verification for Hedlund 1969, Encinas-del-Rey 2007 and Morita-Harao/Morita-Imai is metadata/background only; HSMR2019 Theorem 4 and MOW1984 were fetched in full and confirmed.",
    },
    {
        "id": "R6",
        "text": "Bounded exact scans certify only declared caps; no bounded scan is promoted to an asymptotic statement in this audit either.",
    },
    {
        "id": "R7",
        "text": "The sparse-offset X_A/V*X_A counterexamples depend on Model K's arbitrary read-offset sets; under the narrower class-W/window model the target formulas are exact.",
    },
]

NOVELTY_SCOPE = (
    "This audit claims no literature novelty; it independently verifies committed Round-18 claims, identifies "
    "three substantive defects (reversible-linear mischaracterisation, sparse-offset X_A/V*X_A overgenerality, "
    "p-coordinate inconsistency) plus edge-case and provenance discrepancies, and records residual open risks."
)
