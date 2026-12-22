# Source audit and theorem ledger

This is the coordinator index for the source audit. Full structured entries and quotations are in:

- `sources/lane4_findings.md` — primary-source brief with claims, hypotheses, URLs, contradictions and missing evidence.
- `sources/lane4_sources.md` — structured source entries (versions, theorem numbers, scope, corrections, formalization status).
- `sources/lane4_claims.tsv` — source-lane claim rows (merged into `claims.tsv`).

## Core verified sources

### Tripartite stabilizer normal forms
- **Bravyi, Fattal, Gottesman**, *Verifying and quantifying entanglement in stabilizer states*, arXiv:quant-ph/0504208v1; J. Math. Phys. 47, 062106 (2006). **Theorem 3** (m-party GHZ yield for m>=3, qubits), **Theorem 5** (three parties with full local ranks; LCU normal form). Corollary 2/Section V extends GHZ yield to arbitrary local unitaries.
- **Looi, Griffiths**, arXiv:1107.1761v1: Theorem 6 (bipartition), Theorem 7 (tripartition) for squarefree local dimension D; no explicit dimension count formulas. **Wong, Jiang**, arXiv:2507.09416v2, extends to arbitrary integer D with broader local unitaries.
- Counts used in the calibration are the standard consequences `s_A=e_AB+e_AC+g`, `e_AB=(s_A+s_B-s_C-g)/2`, and
  `g = dim L - dim(L_hatA + L_hatB + L_hatC)` **given the full binary stabilizer space L and its party coordinates**. BFG's `d(alpha)=dim S_hat(alpha)` is not the Schmidt rank `s_alpha`; the apparent mismatch is resolved by `d(C)=s_A+s_B-s_C`.
- Four-party classifications do not follow from the tripartite theorem.

### Matroids, codes and cut ranks
- **Oxley**, *Matroid Theory* 2nd ed., Definition 8.1.1: connectivity function
  `lambda_M(U)=r_M(U)+r_M(E\U)-r_M(E)`.
- **Van den Nest, Dür, Vidal, Briegel**, arXiv:quant-ph/0608060: graph-state cut-rank special case.
- Lane 2 proves the general linear-code identity
  `log2 rank(flattening U|V) = dim proj_U C + dim proj_V C - k` and its coset/flat-spectrum refinement. The support code is over GF(2); flattening ranks are over C/Q. General Shannon entropy functions need not be matroid ranks.
- Matroid recovery of `g`: the **full labeled Pauli matroid** (rank oracle on the generator matrix of L with party-coordinate labels) determines L and hence g. **Block ranks alone do not**: `GHZ^2` and the EPR/Bell triangle both have block profile `A=4,B=4,C=4,AB=BC=CA=6,ABC=6`, but g=2 versus 0. Naive inclusion-exclusion over `L_hatP` is identically `dim L`; the three-way defect is `g`. Verified exhaustively on all 135 n=3 and 2295 n=4 pure tripartite Lagrangians.

### OpenAI Euclidean tensor-geometry paper
- URL: https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf
- Preprint (Nov 24 2026), community revision Dec 10 2026 only for diversity-theory attribution/remarks; issue #99 closed; no mathematical correction found.
- **Theorem 1.1**: over any field and any real Hilbert space, compatible spectral prices exist with wire cost = distance and shared-label cost = normalized mean width (half perimeter for a planar triangle). **Theorem 1.2**: spectral flats in every finite dimension over every field. **Theorem 5.3**: the flat law forces shared-label value. **Proposition 5.2**: incremental copying bound and Section 5.1 diagonal extraction.
- Formalization scope: **Lean docs 379** (https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md) formalizes mean width on a finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices; the infinite-dimensional real-Hilbert extension is unformalized. Mathcommunity explicitly states the Lean statements have not been human-checked against the papers.
- Negative control proved locally and in Lean: on EPR/GHZ normal forms the Euclidean price is
  `sum e_ij d_ij + g(d_AB+d_BC+d_CA)/2 = sum d_ij (s_i+s_j-s_k)/2`, a function of cut ranks and distances only; it cannot distinguish the calibration pair. The proof stops for general tensors (only an unspecified spectral point `F_S` is available).

### OpenAI matrix-multiplication `nine fourths` paper and tripod
- URL: https://github.com/openai/math/tree/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026
- The release **claims** `omega_F=9/4` over every field. The **upper bound** has independent expositions (Lü arXiv:2610.18914; Amanov–van den Berg–Zuiddam arXiv:2610.30054; Pass arXiv:2610.28627; Doğan arXiv:2611.09716; ECCC TR26-298). **No independent verification of the lower bound was found**; Lean docs 107 formalize a division-free square exponent 9/4 and related bounds but not the pointwise ceiling bound. Treat `omega=9/4` as an **unverified preprint claim / conditional parameter**, not an established theorem.
- `prop:tripod`: over an algebraically closed field, for pair distances `a_i+a_j`, the lower bound is `D_*(a)=a_1+a_2+a_3-(a_1^{-1}+a_2^{-1}+a_3^{-1})^{-1}`, which is `8/3` at `(1,1,1)`. The **contact value `D=8/3` is produced by contradiction** (`thm:sync` assuming `omega_F<9/4`, `thm:motion`, `sec:boundary`, `sec:contact`); it is not an unconditional Euclidean functional. The Euclidean mean width for the same leaf distances is `3`. The extra structure is a metric tripod with branch point at distance 1 from each tip plus radial price homogeneity; pairwise distances alone do not select it.
- On stabilizer triples, using the reported tripod values gives
  `P=2 sum e_ij + (8/3) g = s_A+s_B+s_C - g/3`, predicting `6t` (Rule 102) vs `16t/3` (Rule 90), or `9t/4` vs `2t` after dividing by `8t/3` normalization. This is a linear function of existing `(s_i,g)` counts: an obstruction/conditional lower bound, not a protocol, physical energy, or independent predictor beyond g.

### Matrix multiplication rank and Alder-Strassen
- Exact rank `M_2 = 7` over C: Strassen 1969 (upper decomposition, verified locally) and Winograd 1971 (lower bound).
- Border rank `M_2 = 7`: Landsberg, JAMS 19 (2006) 447–459, arXiv:math/0407224v3 with expanded erratum. Keep exact, border and asymptotic rank separate; `log2 7` is not omega or a lower bound on omega.
- **Alder-Strassen** (standard; see Zuiddam arXiv:1504.05597, Theorem 13): for a finite-dimensional algebra A with t maximal two-sided ideals, `R(A) >= 2 dim A - t`. For `M_n` this gives `2n^2 - 1` (not `2n^2 - n`, which is a border-rank expression). For `M_2^{direct sum 2^g}` it gives `2^g(2*4^k - 1)`. This corrects a Round-1 lane-3 draft and yields exact rank 28 for `diag_4 tensor M_2` and live bounds for larger witnesses; the theorem itself is cited, not re-proved in Lean.

### Automata, causal states and tensor-network baselines
- **Merbis, Bakker**, *Operator entanglement growth quantifies complexity of cellular automata*, arXiv:2406.04895v1: MPO operator entanglement across the middle bond, open boundaries, 88 unique ECA, empirical.
- **Goles, Meunier, Rapaport, Theyssier**, arXiv:0912.1777v4: intrinsically universal CA has maximal communication complexity; linear CAs (including 90, 102, 170) are not intrinsically universal.
- **Israeli, Goldenfeld**, arXiv:nlin/0508033v1; PRE 73, 026203 (2006): exact coarse-graining `P A^N = B P_3`, 240/256 ECA coarse-grained, 16 failures.
- **Shalizi, Crutchfield**, arXiv:cond-mat/9907176v2: causal states are residual future-equivalence classes; finite-horizon deterministic analog is Myhill-Nerode backward signatures.
- QMF/QMC and network coding sources: Cui et al. arXiv:1508.04644v3; Hastings arXiv:1603.03717v1; Ahlswede et al. 2000; Li-Yeung-Cai 2003; Koetter-Médard 2003.
- Graph tensors: CVZ arXiv:1609.07476; Zhou arXiv:2610.34273v3 (preprint, conic bound). Additive CA Laurent polynomials: Martin-Odlyzko-Wolfram, Comm. Math. Phys. 93 (1984) 219–258 (full text unavailable; theorem numbers unverified).

## Round 3 source and novelty audit

Full entries: `sources/round3_findings.md`, `sources/round3_sources.md`, `sources/round3_claims.tsv`.

- **No standard prior definition of \(C(R\mid E)\) was found.** “Contextual computational complexity” is not an established term; “contextual complexity” collides with string context-pair measures, dialogue/management usage, and cybernetic variety, while \(C(x\mid y)\) is conditional Kolmogorov complexity.
- **Finite-state exact deterministic core is relative Moore/Myhill–Nerode minimization.** Moore 1956 Thms 4–5 (unique reduced form, strong-connectivity hypothesis); Nerode 1958 Lemma 2; Mathlib formalizes left quotients. Monotonicity under nested context refinement is elementary residual-set inclusion, not a new phenomenon.
- **Don't-care/partial observation breaks quotient optimality.** Paull–Unger 1959 and Pfleeger 1973 / Garey–Johnson AL7: incompletely specified Mealy minimization is a minimum closed cover by compatible state sets, compatibility is not transitive, the minimum need not be unique, and the decision problem is NP-hard. Su–Wonham 2004: minimum-state partial-observation supervisor is NP-hard. Valmari–Lehtinen 2008 Lemma 2.3 covers well-behaved partial-transition DFAs (undefined is not don't-care).
- **Interface automata** (de Alfaro–Henzinger 2001, Defs. 1–10, Thms 3/5; later compositionality dispute in Chilton et al. 2014 and Vogler–Lüttgen 2020) model environment assumptions and alternating-simulation refinement, not minimum contextual realization.
- **Cybernetics** gives a capacity inequality (Ashby 1958, Eq. 2) and a deterministic mapping theorem (Conant–Ashby 1970) under entropy minimization; it does not prove minimum state count or isomorphism.
- **Causal states** (Shalizi–Crutchfield 2001, Thms 1–4) minimize statistical complexity \(H[R]\), not number of states, relative to the full future law. Causal abstraction (Beckers–Halpern 2019), effective information (Hoel et al. 2013), and contextual emergence (Bishop–Atmanspacher 2006) are conceptual relatives, not state-count realization costs.
- **Linear context collapses to classical restricted realization.** Kalman 1963 Thms 7–8; Ho–Kalman 1966; Tether 1970 Props. 2–3/Thm 1; Kalman 1971 Main Thm 9.7; for finite sequences minimal partial realization is determined by the incomplete Hankel array, not one finite block rank. Restricted input subspace replaces \(B\) by \(B|_U\); minimal order is restricted Hankel rank. For an unrestricted linear replacement preserving \(W S|_U=W T|_U\), the minimum rank is \(\operatorname{rank}(W T|_U)\) by elementary rank-nullity. Sparse/block/local constraints become partial realization or minrank/matrix-completion problems.
- **Tensor context is restriction/asymptotic rank or minrank.** CVZ restriction/asymptotic restriction and spectral points (CVZ 2017/2023 §1.1, Thm 1.1); QMF/QMC not exact in general; index-coding minrank is the closest exact minimum-rank-with-side-information problem (Bar-Yossef et al.; Effros et al.) and is NP-hard.
- **CA literature** (Israeli–Goldenfeld 2006; Goles et al. 2011 Cor. 3; Merbis–Bakker 2024 Eq. 5) provides exact coarse-graining, intrinsic universality exclusions, and empirical MPO baselines, but no contextual quotient atlas across open/fixed/periodic/heterogeneous/feedback environments was found.
- **Novelty verdict:** exact finite-state quotient, linear contextual rank, and unrestricted tensor rank are repackagings/collapses to classical theories. Plausibly new contributions are the explicit interface/environment theorem with quotient-versus-arbitrary-replacement conditions, composition/feedback inequalities and counterexamples, minimal ordering-reversal witnesses, the finite CA contextual atlas with held-out rules/baselines, and the Lean formalization. Search-based absence of prior work is not proof of novelty.

## Corrections and resolutions after cross-lane verification
- **Six ungrouped legs:** lane 9 computed all 31 bipartitions at t=1. All six single-leg cuts are rank 2 flat for 90, 102 and 170. Rules 90 and 102 have the same unlabeled multiset (6 rank-2, 19 rank-4, 6 rank-8) but differ on 6 labeled 3-vs-3 cuts; smallest witness `{x0,y0,x1}` rank 8 vs 4. Rule 170 has a different multiset and differs from 90/102 on 10 labeled cuts. This closes the source-lane's highest-priority missing check.
- **`g` from matroid data:** resolved by lane 2 (full labeled Pauli matroid yes; party-block ranks no).
- **Rule 15 classification:** Rule 15 is affine linear `1 xor l` (bijective, affine-coset stabilizer, `g=0,e=(1,1,1)`), not nonlinear. Lane 7's "both nonlinear / g undefined" wording was corrected after adversarial Round 2; its Rule15/Rule30 pair is separated by conventional affineness/bijectivity, while the same-dynamics linear sensor-library demo remains a clean counterexample for grouped sensor cost.
- **Alder-Strassen bound:** corrected to `2 dim A - t(A)` (`2n^2-1` for M_n); Round-1 geometry notes used the wrong `2n^2-n` for exact rank (that expression belongs to a border-rank discussion).
- **N=9,t=3 witness:** connected in the original cell dependency graph, but algebraically decomposes under local Clifford/invertible equivalence into bounded t=1 factors; arbitrary port rebundling can collapse/reverse the gap. It is not an extensive irreducible family.
- **OpenAI 9/4 and tripod contact:** conditional/unverified as detailed above; all numerical `9t/4` statements must remain parameterized by `omega` or explicitly labeled conditional.
