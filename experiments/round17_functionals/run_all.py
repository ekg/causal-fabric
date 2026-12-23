"""Deterministic runner for Round-17 lane `functionals`.

Usage (from repo root):
    python3 -m experiments.round17_functionals.run_all

Writes ``data/results.json`` and ``manifest.json`` with exact rational /
integer evidence, theorem statements, source-audit records and caps.
No floating point, randomness, wall clock or sibling-lane imports are used.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

LANE = "round17_functionals"
OWNER = "round17-functionals"
LANE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = LANE_DIR / "manifest.json"
RESULTS_PATH = LANE_DIR / "data" / "results.json"

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "GOAL_SPEC.md",
    "report_round16.md",
    "experiments/round16_invariants/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_competitive_discovery/notes.md",
    "sources/round16_sources.md",
    "sources/lane4_sources.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_functionals/__init__.py",
    "experiments/round17_functionals/core.py",
    "experiments/round17_functionals/run_all.py",
    "experiments/round17_functionals/notes.md",
    "experiments/round17_functionals/claims.tsv",
    "tests/test_round17_functionals.py",
]


def theorem_statements() -> dict:
    return {
        "R17FUNC_Axioms_reconstructed": {
            "label": "independently reproduced",
            "field": "any field k; real Hilbert placement space K; logarithmic prices base 2",
            "statement": (
                "A spectral point F on a fixed finite party set J assigns a nonnegative real "
                "number to every tensor, preserves 0 and 1 (F(0)=0, F(1)=1), is monotone under "
                "restriction (S <= T iff local linear maps send T to S), satisfies "
                "F(X tensor Y)=F(X)F(Y) and F(X direct-sum Y)=F(X)+F(Y); in particular "
                "F(Delta_J(r))=r. The logarithmic price H=log2 F is additive under tensor "
                "products and monotone under restriction; direct-sum additivity on F becomes "
                "H(X direct-sum Y)=log2(2^{H(X)}+2^{H(Y)}) (log-sum-exp) on H. The ordinary-sum "
                "bound is H(sum_i T_i) <= log2 sum_i 2^{H(T_i)}."
            ),
            "source_anchor": (
                "OpenAI Euclidean preprint (Nov 24 2026 edition) prices.tex sec:spectra "
                "definitions; CVZ arXiv:1709.07851v3/ JAMS 2023 axioms (a)-(d); "
                "Wigderson-Zuiddam survey Theorem 4.1 (additivity iff multiplicativity)."
            ),
            "quantifiers": "for every spectral point F and every nonzero tensor / finite list",
        },
        "R17FUNC_Subset_diagonal_normalization": {
            "label": "proved",
            "field": "any field k; party set J, |J|=n>=2",
            "statement": (
                "For a spectral point F on J put f_F(S)=log2 F(Delta_S(2)) for every nonempty "
                "S subset J. Then f_F({i})=0 for every singleton, f_F(J)=1, 0<=f_F(S)<=1, and "
                "for every integer q>=1, F(Delta_S(q))=q^{f_F(S)} (with the convention "
                "q^0=1). Hence every spectral point defines a normalized singleton-zero set "
                "function on hyperedges |S|>=2."
            ),
            "proof_sketch": (
                "Rank-one tensors are mutually restriction-equivalent to the unit 1, so F=1 on "
                "them, giving f_F({i})=0. Delta_S(2) is a restriction of Delta_J(2) (collapse "
                "the trivial legs), giving F(Delta_S(2))<=2 and f_F(S)<=1. For q>=1 compare "
                "powers q^b with powers 2^a and use restriction monotonicity "
                "Delta_S(2^a) <= Delta_S(q^b) <= Delta_S(2^{a+1}) when 2^a <= q^b <= 2^{a+1}, "
                "then take b-th roots with a/b -> log2 q; the case f_F(S)=0 squeezes F=1."
            ),
            "quantifiers": "every spectral point F on every finite party set J and every nonempty S subset J",
            "source_anchor": "OpenAI prices.tex paragraph 'Normalization on subsets': G(Delta_S(q))=q^e, e=delta(S).",
        },
        "R17FUNC_Cut_incidence_rank_reflection_space": {
            "label": "proved",
            "field": "Q-linear algebra on hyperedge set functions (ranks of 0/1 matrices are field-independent here)",
            "statement": (
                "Let M^(n) have rows indexed by the 2^{n-1}-1 unordered nontrivial cuts U|U^c and "
                "columns by the E=2^n-1-n hyperedges S (|S|>=2), with M_{U,S}=1 iff S crosses U. "
                "Then rank M^(n) = 2^{n-1}-1 and dim ker M^(n) = 2^{n-1}-n. The reflection "
                "operator (Tf)(S)=sum_{empty != T subset S} (-1)^{|T|} f(T) satisfies T^2=I on "
                "the hyperedge space; its fixed space has dimension 2^{n-1}-1 and equals the row "
                "space L_C of M^(n). Hence a set function f on hyperedges lies in the cut span "
                "(f(S)=sum_U c_U 1[S crosses U]) iff f satisfies all reflection identities "
                "sum_{empty != T subset S} (-1)^{|T|}f(T)=f(S)."
            ),
            "proof_sketch": (
                "T^2=I follows from sum_{U subset T subset S} (-1)^{|T|}(-1)^{|U|}=delta_{U,S}. "
                "Since T is an involution, dim Fix(T)=(dim+trace(T))/2; trace(T)=#even nonempty "
                "hyperedges - #odd hyperedges = (2^{n-1}-1)-2^{n-1}=-1, dim=2^n-1-n, giving "
                "dim Fix=(2^n-1-n-1)/2=2^{n-1}-1. Every cut indicator c_U satisfies T c_U=c_U "
                "because c_U(S)=1-1[S subset U]-1[S subset U^c] for nonempty S and "
                "(T 1)(S)=-1, (T g_A)(S)=-1[S intersects A]. Cut indicators are linearly "
                "independent: expand 0=sum α_U c_U in the basis g_A(S)=1[S subset A]; "
                "1[S nonempty]=g_J, so 0=(sum α) g_J - sum_U α_U(g_U+g_{U^c}), and maximal-size "
                "triangularity in the g_A basis kills every coefficient. Thus dim L_C=rank M=2^{n-1}-1=dim Fix(T), "
                "and L_C subset Fix(T) implies equality."
            ),
            "quantifiers": "all n>=3 (n=2 is trivial with rank 1 and kernel 0)",
            "caps": "exact rational RREF verification for n=3,4,5,6; proof covers all n>=3",
        },
        "R17FUNC_Determination_dichotomy": {
            "label": "proved",
            "field": "any field for ranks; binary shared-label amplitudes in Q subset R subset C for spectra",
            "statement": (
                "Fix n>=2 and let T_w = tensor_{|S|>=2} Delta_S(2)^{tensor w_S} for integer "
                "weights w_S>=0, with lambda_w = M w. (i) The complete labeled bipartition "
                "spectral profile B(T_w) is determined by lambda_w: across each cut U the "
                "normalized reduced density matrix is flat with rank 2^{lambda_w(U)} and "
                "eigenvalue 1/2^{lambda_w(U)}; thus B(T_w)=B(T_w') iff M w = M w'. "
                "(ii) For every spectral point F on J, F(T_w)=2^{f_F dot w}. Consequently "
                "F(T_w) is a function of B(T_w) on all nonnegative integer weight products iff "
                "f_F is orthogonal to ker M, i.e. iff f_F lies in L_C. More generally an "
                "additive shared-label price H_f(T_w)=sum_S w_S f(S) is determined by B on the "
                "shared-label class iff f in L_C. (iii) If f not in L_C, choose w in ker M with "
                "f dot w != 0; its positive and negative parts p,q are nonzero nonnegative "
                "integer weight vectors with M p=M q, so T_p,T_q have identical complete "
                "labeled bipartition spectra while H_f(T_p)-H_f(T_q)=f dot w != 0; for tensor "
                "powers T_p^{tensor t},T_q^{tensor t} the spectra remain identical (lambda "
                "scales by t) and the additive log gap is t(f dot w)."
            ),
            "proof_sketch": (
                "Flat-spectrum lemma: each shared label crossing U contributes a two-term "
                "entangled factor whose reduced density on either side has eigenvalues (1/2,1/2); "
                "labels wholly on one side contribute rank-one pure factors, so the tensor "
                "product has rank 2^{#crossing labels}=2^{lambda_w(U)} and all nonzero "
                "eigenvalues equal 2^{-lambda_w(U)}. Conversely ranks give lambda_w. "
                "F(T_w)=prod_S F(Delta_S(2))^{w_S}=2^{sum w_S f_F(S)} by multiplicativity and "
                "the subset normalization. The functionals annihilating ker M are exactly "
                "rowspace(M)=(ker M)^perp=L_C. No column of M is zero (every hyperedge "
                "|S|>=2 is separated by some cut), so both p and q are nonzero."
            ),
            "quantifiers": "all n>=2, all nonnegative integer weights; rational positive weights by linear extension",
            "caps": "explicit tensor Gram-matrix verification for n=3,4; profile/signature exact checks n=3,4,5,6",
        },
        "R17FUNC_Undetermined_dimension_count": {
            "label": "proved",
            "field": "Q-linear algebra",
            "statement": (
                "For n>=3 the space of additive shared-label price set functions on hyperedges "
                "has dimension E=2^n-1-n; the subspace determined by the complete labeled "
                "bipartition spectral profile is L_C of dimension 2^{n-1}-1; the quotient of "
                "undetermined additive price directions has dimension 2^{n-1}-n, equal to "
                "dim ker M. Values: n=3:1, n=4:4, n=5:11, n=6:26. For n=2 the quotient is 0."
            ),
            "proof": "Immediate from R17FUNC_Cut_incidence_rank_reflection_space and the rank-nullity theorem.",
            "quantifiers": "all n>=2",
        },
        "R17FUNC_Reflection_defect_n3_tripod": {
            "label": "proved",
            "field": "real/rational set functions on n=3 hyperedges",
            "statement": (
                "For n=3 the quotient space of additive prices modulo cut-determined prices is "
                "one-dimensional, detected by the reflection defect "
                "def(f)=f(AB)+f(AC)+f(BC)-2f(ABC). Exact values: Euclidean half-perimeter on "
                "the 3-4-5 triangle has defect 0; modular singleton weights have defect 0; "
                "triple indicator has defect -2; tripod-contact raw values f(AB)=f(AC)=f(BC)=2, "
                "f(ABC)=8/3 have defect +2/3 (normalized to f(J)=1: pair 3/4, triple 1, defect "
                "+1/4). Thus conditional on the unverified preprint existence of a spectral "
                "point attaining tripod contact D(1,1,1)=8/3, that spectral point lies strictly "
                "outside L_C and necessarily separates the same-B calibration pair "
                "T_1=M_2 (three binary EPR wires) and T_2=Delta(4) (two triple labels) with "
                "log price gap 2/3 per copy; the Euclidean half-perimeter functional is blind "
                "(defect 0)."
            ),
            "assumptions": (
                "The algebraic defect computation is unconditional. The existence of a spectral "
                "point with tripod contact value 8/3 is an unverified preprint claim recorded "
                "in Round 16 and is not assumed as a premise."
            ),
        },
        "R17FUNC_Euclidean_mean_width_determined": {
            "label": "independently reproduced",
            "field": "real Hilbert placements x; rational planar polygon exact certificates",
            "statement": (
                "For every finite placement x of n sites in a real Hilbert space, the normalized "
                "mean width W_x satisfies the Gaussian-reflection identities "
                "W_x(S)=sum_{empty != T subset S} (-1)^{|T|} W_x(T) (so W_x in L_C) and admits "
                "a nonnegative cut decomposition W_x(S)=sum_U lambda_x(U) 1[S crosses U], "
                "lambda_x(U)>=0. Hence the normalized set function f_x(S)=W_x(S)/W_x(J) lies in "
                "L_C, and the Euclidean geometric price H_x(T_w)=sum_S w_S W_x(S) on shared-label "
                "products is determined by the complete labeled bipartition spectral profile B. "
                "Exact rational polygon checks verify half-perimeter values 6 (3-4-5 triangle), "
                "8 (5-5-6 triangle), 21 (13-14-15 triangle) and nonnegative cut coefficients."
            ),
            "source_anchor": (
                "Prior in-repo proofs: round16_competitive_discovery Lemma 2 (reflection identity) "
                "and Lemma 3 (nonnegative cut decomposition); round16_separations cut-collapse "
                "theorem; OpenAI Theorem 1.1 shared-label formula H(Delta_S(q))=W(S)log2 q."
            ),
            "quantifiers": "all finite placements in real Hilbert space; exact polygon certificates finite",
        },
        "R17FUNC_N3_convex_duality_separation": {
            "label": "proved",
            "field": "real plane R^2; exact rational triangles",
            "statement": (
                "For n=3 let K_E = {W_x restricted to hyperedges : x finite planar placement} "
                "and K_+ = {f in L_C : f(S)>=0 for every hyperedge}. Then "
                "K_E = Cone{c_A,c_B,c_C} = {f: f(ABC)=(f(AB)+f(AC)+f(BC))/2 and the three pair "
                "values satisfy the triangle inequalities}; every f in K_E is realized by the "
                "mean width of a planar triangle (possibly degenerate) with side lengths "
                "f(AB),f(AC),f(BC). K_+ is strictly larger than K_E: f0=(f(AB),f(AC),f(BC),f(ABC))"
                "=(1,1,10,6) lies in L_C and is nonnegative on all hyperedges but has cut "
                "coefficients (-4,5,5); the linear functional ell(f)=f(AB)+f(AC)-f(BC) satisfies "
                "ell(c_U)>=0 for every cut indicator (values 2,0,0) and ell(f0)=-8<0, a Farkas "
                "separating hyperplane between K_+ and the Euclidean mean-width cone."
            ),
            "proof_sketch": (
                "Inverting f=c_A c_A+c_B c_B+c_C c_C gives c_A=(f(AB)+f(AC)-f(BC))/2 and cyclic, "
                "so nonnegative cut coefficients are exactly the triangle inequalities. A "
                "3-point metric is realizable in R^2; the planar half-perimeter formula gives "
                "W_2(ABC)=(p+q+r)/2=f(ABC) and matches pair subsets. f0 satisfies reflection "
                "(1+1+10=2*6) and positivity but violates 10<=1+1. Ell is nonnegative on each "
                "cut indicator because each cut indicator itself satisfies the triangle "
                "inequalities; ell(f0)<0 certifies strict separation."
            ),
            "quantifiers": "n=3; realizations all nonnegative triangle-inequality triples; exact rational witnesses",
        },
        "R17FUNC_Log_price_vs_exponentiated_spectral_point": {
            "label": "proved",
            "field": "positive real-valued functionals on a tensor semiring; scale W>0",
            "statement": (
                "Let H be a positive real-valued functional on nonzero tensors in a tensor "
                "semiring with direct sum and tensor product, and let W>0. Then F=2^{H/W} "
                "satisfies F(0)=0, F(1)=1, monotonicity under restriction, tensor "
                "multiplicativity and direct-sum additivity (i.e. is a spectral point) iff H "
                "satisfies: H(1)=0, restriction monotonicity, tensor additivity "
                "H(T tensor T')=H(T)+H(T'), and the direct-sum log-sum-exp law "
                "H(T direct-sum T') = W log2(2^{H(T)/W}+2^{H(T')/W}) (with H(0)=-infinity). "
                "In particular direct-sum additivity is a law on the exponentiated functional "
                "F, not plain linear additivity on the logarithmic price H."
            ),
            "proof": (
                "Take log2 of F(X tensor Y)=F(X)F(Y) and F(X direct-sum Y)=F(X)+F(Y) after "
                "substituting F=2^{H/W}; the equivalence is termwise and holds for all "
                "nonzero X,Y."
            ),
            "quantifiers": "all positive H, W>0, all pairs of tensors",
        },
        "R17FUNC_Direct_sum_counterexamples": {
            "label": "refuted",
            "field": "Q-exact ranks and rational spectra",
            "statement": (
                "Two natural candidate constructions are refuted as spectral points by exact "
                "direct-sum failures. (i) The cut-integral exponentiated functional F=2^{C/W} "
                "with C=sum_i gap_i log2(prefix flattening rank_i) on three collinear sites "
                "and W=2 satisfies normalization, tensor multiplicativity and restriction "
                "monotonicity, but for the exact sparse tensors T (dims 2,2,4; support "
                "(0,0,0),(0,1,1),(1,0,2),(1,1,3)) and T' (dims 4,2,2; support "
                "(0,0,0),(1,0,1),(2,1,0),(3,1,1)) one has 2^{C(T)}=8, 2^{C(T')}=8 and "
                "2^{C(T direct-sum T')}=36, whereas (F(T)+F(T'))^2=4*8=32 != 36. (ii) For the "
                "normalized-marginal entropy candidate F_ent=2^H(Tr_{party2}|T><T|/||T||^2), "
                "T=EPR_2 (H=1,F=2) and T'=2|00> on 1-dimensional local spaces (H=0,F=1) have "
                "direct sum with local marginal spectrum (1/6,1/6,2/3), H=log2 3-1/3, "
                "F_ent^3=27/2 < 27=(F_ent(T)+F_ent(T'))^3."
            ),
            "proof": "Exact integer/rational arithmetic from the explicit tensors and spectra; see results.json log_vs_spectral.",
            "quantifiers": "explicit exact counterexamples; refutes these candidate functionals as spectral points",
        },
        "R17FUNC_Hierarchy_beyond_bipartite": {
            "label": "proved",
            "field": "Q/C tensor spectra and exact Q ranks",
            "statement": (
                "Strict geometric-information hierarchy on shared-label products and general "
                "tensors: (L0) single-party marginal spectra are strictly weaker than (L1) the "
                "complete labeled bipartition spectral profile B: the four-party tensors "
                "EPR_01 tensor EPR_23, EPR_02 tensor EPR_13 and Delta_{0123}(2) all have flat "
                "local spectra (1/2,1/2) at every party (local dims 2) but cut 01|23 ranks "
                "1,4,2 respectively. (L1) B determines exactly the cut-span additive prices "
                "(dimension 2^{n-1}-1) on shared-label products and leaves 2^{n-1}-n independent "
                "undetermined additive-price directions for n>=3 (R17FUNC_Determination_dichotomy). "
                "(L1 does not determine the restriction preorder even with full spectra: M_2 "
                "and Delta(4) have identical complete labeled bipartition spectra, all flat "
                "1/4 with local dims 4, yet rank(M_2)>=5>4=rank(Delta(4)); the slice-space of "
                "M_2 has dimension 4 and contains no nonzero rank-one matrix, so M_2 is not a "
                "restriction of Delta(4)."
            ),
            "quantifiers": "explicit n=4 local-marginal witness; M_2 vs Delta(4) exact n=3; general n determination dimension",
            "caps": "exact rational Gram matrices and slice checks; M_2 rank lower bound 5 self-contained, classical exact rank 7 not used",
        },
        "R17FUNC_Known_spectral_points_cut_determined": {
            "label": "proved",
            "field": "exact rational set functions; complex quantum functionals source definition",
            "statement": (
                "The diagonal set functions f_F(S)=log2 F(Delta_S(2)) of the standard explicit "
                "spectral points lie in L_C: (a) flattening rank across cut U is the cut "
                "indicator c_U; (b) gauge point dim V_i is the singleton cut indicator c_{i}; "
                "(c) a singleton-supported quantum functional with probability weights theta on "
                "[n] has f_theta(S)=sum_{i in S} theta_i = sum_i theta_i c_i(S) (on Delta_S(2) "
                "each singleton marginal on a party in S is maximally mixed of entropy 1 bit, "
                "and local filters cannot exceed the local-dimension entropy bound); (d) any "
                "convex combination of cut indicators lies in L_C. Consequently none of these "
                "functionals can separate two shared-label products with identical complete "
                "labeled bipartition spectra, although they can separate general tensors "
                "outside the shared-label class."
            ),
            "source_anchor": (
                "CVZ arXiv:1709.07851v3 definition F_theta(t)=2^{E_theta(t)}, "
                "E_theta=sup_g sum_i theta(i) H(Tr_i(g t)); Botero et al. arXiv:2604.18283v2 "
                "singleton/laminar weighting discussion."
            ),
            "quantifiers": "exact algebra for cuts/gauge/all cut combinations and singleton quantum weights; source-audited for quantum definition",
        },
        "R17FUNC_Open_equivalence_n3_omega": {
            "label": "proved",
            "field": "complex 3-tensors; 2x2 matrix multiplication tensor M_2; omega over C",
            "statement": (
                "On n=3 parties, T_1=M_2 (locally permutation-equivalent to the three-EPR-wire "
                "product tensor, verified exactly) and T_2=Delta(4) have identical complete "
                "labeled bipartition spectra (flat 1/4, local dims 4). For any universal "
                "spectral point F, F(T_2)=4, and F(T_1)-F(T_2)=f_F(AB)+f_F(AC)+f_F(BC)-2f_F(ABC) "
                "is the reflection defect. Conditional on the classical Strassen facts "
                "Q_asy(M_2)=4, R_asy(M_2)=2^omega and R_asy(T)=max_F F(T), the following are "
                "equivalent: (i) there exists a universal spectral point on 3 parties with "
                "f_F not in L_C; (ii) F(M_2)>4 for some universal spectral point; (iii) "
                "R_asy(M_2)>4; (iv) omega>2. The truth of (i)-(iv) is open: the best general "
                "lower bound is the trivial omega>=2."
            ),
            "assumptions": (
                "Cited classical inputs: Strassen 1987 asymptotic subrank Q_asy(M_n)=n^2 "
                "(Q_asy(M_2)=4), Strassen asymptotic spectral duality R_asy(T)=max_F F(T), "
                "and M_2^{tensor t} isomorphic to M_{2^t}. The equivalence is proved "
                "conditionally on these cited facts; omega>2 is open."
            ),
            "strongest_objection": (
                "If one refuses the classical Strassen duality inputs, only the algebraic "
                "part (B(T_1)=B(T_2), defect=0 iff cut span) is proved here; the reduction to "
                "omega>2 is conditional on those standard results."
            ),
        },
    }


def source_audit() -> list[dict]:
    return [
        {
            "id": "R17FUNC-S01",
            "source": "OpenAI, Euclidean geometry in the asymptotic spectrum of tensors, OpenAI Math Release, November 24, 2026 edition (community-revised December 10, 2026 per Round-16 source audit)",
            "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex ; https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex",
            "version_read": "raw LaTeX build files fetched via fetch_content (intro.tex, prices.tex); PDF not re-read line by line",
            "theorem_numbers": "Theorem 1.1 (Euclidean prices, label thm:main); spectral point definition and placement/normalization paragraphs in prices.tex sec:spectra; ordinary-sum bound eq:price-ordinary-sum; Lemma spectral-closure",
            "hypotheses_verified": "Any field k; any real Hilbert space K; spectral point F preserves 0 and 1, restriction-monotone, multiplicative under tensor products, additive under direct sums; H=log2 F; H(Delta_S(q))=W(S) log2 q; Theorem 1.1(2) gives F_S with H(T;x)=W(S)log2 F_S(T); on subsets padded G(Delta_S(q))=q^e with e=delta(S), G^{1/e} normalized spectral point",
            "status": "unrefereed preprint; exact definitions/statements read from raw LaTeX",
            "used_for": "spectral point / price axioms; subset-diagonal exponent terminology; ordinary-sum log-sum-exp bound; prior in-repo source Theorem 1.1",
        },
        {
            "id": "R17FUNC-S02",
            "source": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851 ; https://arxiv.org/html/1709.07851v3",
            "version_read": "abstract + HTML section 1.1/1.2 definitions fetched",
            "theorem_numbers": "Spectral point axioms (a)-(d) in intro (monotone, multiplicative, direct-sum additive, normalized on unit tensor <n>); quantum functionals F_theta(t)=2^{E_theta(t)}, E_theta(t)=sup_{g_i} sum_i theta(i) H(Tr_i(g_1,...,g_k) t); Theorem 1.1 Spectral theorem; universal spectral points over C",
            "hypotheses_verified": "Complex tensors for quantum functionals; theta a probability distribution on singleton parties in the original definition; E_theta supremum over invertible local maps; entropy von Neumann",
            "status": "peer-reviewed journal version + arXiv; definitions read",
            "used_for": "spectral point axioms; singleton quantum functional diagonal exponent; prior literature positioning",
        },
        {
            "id": "R17FUNC-S03",
            "source": "Alonso Botero, Matthias Christandl, Thomas C. Fraser, Itai Leigh, Harold Nieuwboer, On quantum functionals for higher-order tensors, arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283 ; https://arxiv.org/html/2604.18283v2",
            "version_read": "abstract + HTML section 1.1/1.2 fetched",
            "theorem_numbers": "Theorem 3.1: for every theta in P_lam \\ P_s there exists a tensor psi with F_theta(psi)<F^theta(psi); Theorem 3.14: for every theta in P \\ P_s the lower quantum functional F_theta is not a universal spectral point; Theorem 3.3 Kempf-Ness; Proposition 3.8; new spectral points on sub-semiring T_lq including graph tensors and W_4; extension via Strassen Prop 3.3 / WZ Thm 4.16",
            "hypotheses_verified": "theta probability distribution over bipartitions S|S^c; singleton-supported P_s^3=P_lam^3=P^3 for order 3; laminar supports; non-laminar upper functional defined with implicit ordering (Remark 3.15) and Claim D.3 notes non-normalization for some non-laminar distributions",
            "status": "unrefereed preprint v2; read at abstract/introduction theorem-statement level",
            "used_for": "source-audited novelty: new spectral points extend via Strassen; supports claim that singleton quantum functionals are universal and diagonal cut-span; no claim that these new points separate shared-label products",
        },
        {
            "id": "R17FUNC-S04",
            "source": "Volker Strassen, The asymptotic spectrum of tensors (J. Reine Angew. Math. 384 (1988) 102-152, DOI 10.1515/crll.1988.384.102); FOCS 1986 (DOI 10.1109/SFCS.1986.52); support functionals (1991, DOI 10.1515/crll.1991.413.127); Wigderson-Zuiddam survey, PDF Aug 5 2025, Bull. AMS 63(2) (2026) 199-331, DOI 10.1090/bull/1880",
            "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_2025.pdf",
            "version_read": "Round-16 source audit direct read of Wigderson-Zuiddam survey; Strassen primary texts metadata only (paywalled, not re-fetched)",
            "theorem_numbers": "Wigderson-Zuiddam Theorem 3.22 duality (a<=_e b iff phi(a)<=phi(b) for all spectral points), Theorem 3.44 density, Theorem 4.1 (additivity iff multiplicativity); Strassen 1987 asymptotic subrank MM_n=n^2 recorded in sources/lane4_sources.md p.58 note (MM_2=4)",
            "hypotheses_verified": "Classical asymptotic spectrum duality for fixed-order tensors; asymptotic subrank lower bound for matrix multiplication tensor",
            "status": "Survey direct read in Round 16; Strassen 1987 subrank theorem cited as classical input, not reproved here",
            "used_for": "conditional equivalence non-cut universal spectral point on 3 parties <-> omega>2; literature priority context",
        },
        {
            "id": "R17FUNC-S05",
            "source": "David Bryant, Paul Tupper, Euclidean Tensor Geometry and Diversity Theory, arXiv:2612.34058 (Dec 21 2026); prior in-repo Round-16 B5 notes",
            "url": "https://arxiv.org/abs/2612.34058 ; experiments/round16_competitive_discovery/notes.md",
            "version_read": "abstract/search metadata only for arXiv:2612.34058; full prior reflection identity and cut decomposition read from committed Round-16 notes",
            "theorem_numbers": "Prior in-repo: round16_competitive_discovery Lemmas 1-4 and Theorem (nonnegative cut decomposition / reflection identity); concurrent diversity paper mentions spectral diversities and restatement of OpenAI Theorem 1.1",
            "hypotheses_verified": "Real Hilbert finite placements; Gaussian mean width; finite shared-label products",
            "status": "prior in-repo proofs used; concurrent arXiv source metadata only, not relied on for any new claim",
            "used_for": "reflection identity / cut decomposition prior attribution; Euclidean determination of shared-label prices",
        },
    ]


def build_results() -> dict:
    structural = {f"n_{n}": core.structural_rank_row(n) for n in (2, 3, 4, 5, 6)}
    kernel_data = {f"n_{n}": core.kernel_witness_data(n) for n in (3, 4, 5, 6)}
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 17,
        "title": "New geometric spectral functionals and determination/impossibility beyond bipartite data",
        "evidence_conventions": {
            "exact_arithmetic": "fractions.Fraction for all linear algebra, geometry, ranks and finite spectra; integer weights/local dimensions; no floating point",
            "field": "spectral point axioms and prices over any field for rank statements; binary shared-label tensor amplitudes in {0,1} subset Q subset R subset C for normalized bipartition spectra; quantum functional source statements over C; planar geometry over R with exact rational triangle certificates",
            "log_vs_price": "logarithmic prices use base-2 logarithms; direct-sum law on H is log-sum-exp; all exact diagonal identities checked on integers q=1..8",
            "bounded_scans": "exact RREF/certs for n<=6 and explicit tensors for n<=4 are supporting certificates; the rank formula, determination theorem, dimension count, duality characterization and conditional omega equivalence are proved in notes.md for the stated infinite ranges",
            "source_conditionality": "OpenAI Theorem 1.1 and tripod contact 8/3 are cited source/preprint statements; the omega>2 equivalence is conditional on classical Strassen duality/subrank facts; existence of non-cut universal spectral points is listed as open",
        },
        "theorem_statements": theorem_statements(),
        "structural_ranks": structural,
        "kernel_and_determination_exhibits": kernel_data,
        "reflection_defect_n3": core.reflection_defect_section(),
        "convex_duality_n3": core.convex_duality_n3(),
        "log_vs_spectral": core.log_vs_spectral_section(),
        "hierarchy_beyond_bipartite": core.hierarchy_section(),
        "known_functionals": core.known_functionals_section(),
        "n3_open_equivalence": core.n3_open_equivalence_section(),
        "sources": source_audit(),
        "caps": core.caps(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def build_manifest(results_text: str, results: dict) -> dict:
    source_sha = {
        rel: core.sha256_file(core.ROOT / rel) for rel in OWNED_SOURCE_PATHS
    }
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 17,
        "command": "python3 -m experiments.round17_functionals.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_functionals.py",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_file(RESULTS_PATH),
        "results_bytes": len(results_text.encode("utf-8")),
        "source_sha256": source_sha,
        "parameters": {
            "caps": results["caps"],
            "evidence_conventions": results["evidence_conventions"],
            "claim_prefix": "R17FUNC-",
        },
        "notes": (
            "Round-17 Wave-1 lane functionals: cut-span determination dichotomy for additive "
            "geometric/spectral prices on shared-label products, exact dimension "
            "2^{n-1}-n of undetermined directions, n=3 convex-duality separation, log-price "
            "vs exponentiated spectral-point equivalence and direct-sum counterexamples, "
            "strict information hierarchy beyond bipartite spectra, and conditional "
            "non-cut spectral point <-> omega>2 equivalence."
        ),
    }


def main() -> None:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    results = build_results()
    results_text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(results_text, encoding="utf-8")
    manifest = build_manifest(results_text, results)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {RESULTS_PATH} ({len(results_text.encode('utf-8'))} bytes)")
    print("structural rank formula all ok:",
          all(r["rank_formula_ok"] and r["rowspace_M_equals_reflection_space"]
              for r in results["structural_ranks"].values()))
    print("determination witnesses equal spectra:",
          all(
              w.get("spectral_signature_equal", True)
              for nkey in results["kernel_and_determination_exhibits"].values()
              for w in nkey["canonical_witnesses"].values()
          ))
    print("cut-integral direct-sum mismatch:",
          results["log_vs_spectral"]["cut_integral_counterexample"]["mismatch_values"])
    print("n=3 open equivalence support match:",
          results["n3_open_equivalence"]["M2_support_equals_EPR_triangle_after_local_basis_permutation"])


if __name__ == "__main__":
    main()
