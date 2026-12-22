# Lane 4 — Source and theorem audit (findings)

Round 1, lane 4. Primary-source audit with exact versions, theorem numbers, fields, hypotheses, URLs, correction status, independent expositions, and formalization scope. The structured source ledger is in `sources/lane4_sources.md`; the claim ledger is in `sources/lane4_claims.tsv`.

**Reading convention.** “Direct evidence” means a quotation or theorem statement read in the primary text; “interpretation” means a source-based reading that is not itself stated as a theorem; “researcher inference” means a derivation done in this lane (flagged as such). “Conditional” means the conclusion depends on an unverified preprint theorem or on an untested modeling choice.

---

## Summary

1. **Tripartite stabilizer theory is solid and directly applicable.** Bravyi–Fattal–Gottesman (BFG) prove (qubits, \(m\ge3\)) the maximal \(m\)-party GHZ yield \(p=\dim S-\dim S_{\rm loc}\) with \(S_{\rm loc}=\sum_\alpha S_{\hat\alpha}\) (Theorem 3; Eqs. (12)–(13)), and (three parties, full local ranks) the LCU normal form with \((d(A)-p)/2\) EPRs on \(BC\), etc., and \(p\) GHZs (Theorem 5), where \(d(\alpha)=\dim S_{\hat\alpha}\). Rewritten in terms of Schmidt ranks \(s_A=\log_2\operatorname{rank}\rho_A\), this is exactly
   \[
   e_{AB}=\frac{s_A+s_B-s_C-g}{2},\quad g=\dim S-\dim(S_{\hat A}+S_{\hat B}+S_{\hat C}).
   \]
   Looi–Griffiths prove the existence normal form for squarefree qudit dimension \(D\) (Theorem 7) but do not give dimension formulas for the counts; Wong–Jiang (2025) extend to arbitrary \(D\) using local unitaries beyond Clifford. BFG Section VIII gives a four-party 6-qubit graph-state counterexample to a finite \(E_4\) generating set; the general finite-EGS question is open.
2. **The \(g\) formula cannot be recovered from block ranks, and naive dimension inclusion–exclusion fails.** \(GHZ^{\otimes2}\) and the EPR triangle both have \(s=(2,2,2)\) but \(g=2\) vs \(0\). For GHZ, \(d(A)=d(B)=d(C)=1\) and all pairwise co-local intersections are zero, yet \(\dim(S_{\hat A}+S_{\hat B}+S_{\hat C})=2\), not 3. Whether the full labeled coordinate matroid of a stabilizer generator matrix (or of the graph-code matrix \([\mathrm I;F]\)) determines \(g\) is not answered by the sources read.
3. **The linear flattening formula is the matroid connectivity function.** For \(C\le\mathbb F_2^n\) of dimension \(k\), \(\log_2\operatorname{rank}(T_{C,U|V})=\dim\operatorname{proj}_U C+\dim\operatorname{proj}_V C-k=\lambda_M(U)\) (Oxley Definition 8.1.1). For a graph code \(C=\{(x,Fx)\}\), the columns of \([\mathrm I\mid F]\) give the matroid. This is elementary; the graph-state special case is in Van den Nest–Dür–Vidal–Briegel (2007).
4. **OpenAI Euclidean geometry (preprint, community-revised only for attribution):** Theorem 1.1 constructs, over **any field** and **any real Hilbert space**, compatible spectral prices with wire cost \(\|u-v\|\) and shared-label cost \(H(\Delta_S(q))=W(S)\log_2 q\), where \(W(S)\) is the normalized mean width of the convex hull (half the perimeter for a planar triangle). Theorem 1.2 constructs spectral flats of every finite dimension. The flat law is Theorem 5.3; the incremental/copying bound is Proposition 5.2. Lean formalizes the mean-width chart theorem only on a convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices; the infinite-dimensional extension is unformalized.
5. **Euclidean prices cannot distinguish the calibration pair.** On the EPR/GHZ normal form,
   \[
   H_{\rm Euclid}=\sum_{i<j}e_{ij}d_{ij}+g\,W(\{A,B,C\})
   =\sum_{i<j}d_{ij}\frac{s_i+s_j-s_k}{2},
   \]
   a function of the party cut ranks \(s_i\) and distances only. For the equilateral side-2 triangle it equals \(s_A+s_B+s_C=6t\) for both rules. The proof stops for arbitrary tensors: for general \(T\), \(H(T;x)=W(S)\log_2 F_S(T)\) for an unspecified spectral point \(F_S\); only diagonal tensors (and tensor products of wires/shared labels) have explicit wire formulas. The square direct-sum example in the introduction shows averaged log flattening ranks are not additive.
6. **The tripod \(2\) and \(8/3\) claims are verified, with a conditionality caveat.** In the matrix multiplication paper, Proposition `prop:tripod` proves over an algebraically closed field
   \[
   D(a)\ge D_*(a):=a_1+a_2+a_3-\bigl(a_1^{-1}+a_2^{-1}+a_3^{-1}\bigr)^{-1},
   \]
   for three sites at pairwise distances \(a_i+a_j\). At the unit tripod \((1,1,1)\), \(D_*=3-1/3=8/3\). The “pair price \(2\)” is the distance between tips (each of the three matrix indices is shared by two tips at distance 2); the tensor price is \(6\log n\). **Caveat:** the equality \(D(1,1,1)=8/3\) is obtained from contact (defect zero, or defect tending to zero along one long arm) and is produced inside the proof by contradiction under the hypothesis \(\omega_F<9/4\) (`thm:sync`/`thm:motion`); it is not an independent Euclidean functional and not determined by the three pairwise distances alone (the Euclidean flat has \(D=3\)). After Theorem 1.1 it is an unconditional value in the constructed spectral space.
7. **The tripod price reduces to existing counts on stabilizer triples.** On the normal form it gives
   \[
   H_{\rm tripod}=2\sum_{i<j}e_{ij}+\frac83 g=s_A+s_B+s_C-\frac{g}{3},
   \]
   predicting \(6t\) (EPR triangle / Rule 102) vs \(16t/3\) (GHZ\(^{2t}\) / Rule 90); dividing by \(8/3\) gives \(9t/4\) vs \(2t\) shared-bit lower bounds. This adds no new invariant beyond \((s_i,g)\) on stabilizer triples, but it does convert a shared-label decomposition into the rank lower bound \(r\ge n^{9/4}\).
8. **Calibration pair (static, grouped parties).** At \(t=1\): Rule 90 \(\sim G^{\otimes2}\) has \(s=(2,2,2), g=2, e=0\), exact rank 4, border rank 4, asymptotic rank 4. Rule 102 \(\sim T_2\) has \(s=(2,2,2), g=0, e_{ij}=1\), exact rank 7 (Winograd), border rank 7 (Landsberg), asymptotic rank \(2^{9/4}\) if the OpenAI theorem holds (generally \(2^\omega\)). For \(t=2^k\), the maps factor as \(t\) independent copies: \(s_i=2t\), all three party cuts flat rank \(2^{2t}=4^t\), and output entropy \(2t\) for Rules 90 and 102. The exact comparison is \(2\) vs \(\log_2 7\) at \(t=1\), and \(2\) vs \(\omega\) per triple asymptotically.
9. **The closest existing answer to the central question is a static asymptotic irreversibility gap, not a causal advantage.** OpenAI Euclidean §5.1 constructs a diagonal of size \(n^{2-o(1)}\) from the triangle (3-AP-free restriction), showing the triangle’s asymptotic subrank is maximal \(n^2\) (consistent with Strassen and CVZ’s irreversibility work). Thus \(t\) triangles extract \(2t\) GHZ bits, while preparing the triangle from GHZ costs \(\omega t\) GHZ bits (\(9t/4\) if \(\omega=9/4\)). This is a genuine restriction-monotone separation between two tripartite tensors with identical party-cut spectra, *conditional on the value/claim of \(\omega\)*. It is equivalent to the matrix multiplication exponent in disguise; it is not a prediction/simulation/observation/control gain and not an indecomposable extensive family.
10. **The output-shift objection is decisive for the calibration.** On the ring \(N=3t\), \(S^{3t}=I\), and over \(\mathbb F_2\) with \(t=2^k\),
    \[
    \text{Rule 90}^t:\ (S^{-1}+S)^t=S^{-t}+S^t=S^t(I+S^{-2t})=S^t(I+S^t),
    \]
    so Rule 90 equals an output block shift \(S^t\) applied to Rule 102. This shift is **not** local on the grouped parties (it moves output ports between parties). If output translations are free, the two maps/tensors become equivalent and the gap disappears; if the lab frame is fixed and wiring is charged, the gap survives. All “all cuts identical” claims must specify the port grouping and the frame.
11. **Prior CA/automata work provides baselines, not an answer.** Merbis–Bakker define a cut-based MPO operator entanglement (numerical, 88 ECA, open boundary, bond dimension cutoff ~1000). Goles et al. rule out intrinsic universality for linear CAs (Rules 90/102/170 are linear). Israeli–Goldenfeld give an exact coarse-graining condition \(P A^N=B P_3\) and coarse-grain 240/256 ECA. Shalizi–Crutchfield give the minimal/unique causal-state (\(\epsilon\)-machine) predictor; exact transducer minimization is Myhill–Nerode for subsequential transducers. Plénet et al. give CA observability criteria. QMF/QMC shows cut bounds can be strict for tensor networks; network coding shows a cut bound can be exact for single-source multicast. None links tensor prices to a causal task.
12. **Verification status.** OpenAI family 379 is a very recent preprint release (Nov 24, 2026; community revision Dec 10, 2026 only added diversity citations/remarks). The \(9/4\) **upper** bound is independently exposited by Lü, Amanov–van den Berg–Zuiddam, Pass, Doğan, and ECCC TR26-298. The \(9/4\) **lower** bound has no independent verification found; Lean formalizes only the division-free square exponent and not the pointwise \(\lceil n^{9/4}/2\rceil\) gate bound; mathcommunity explicitly states nobody has checked whether Lean statements say what the papers claim. Treat the lower bound and the tripod contact as conditional/preprint.

---

## Findings (numbered, with claim/source/support/confidence)

### F1. BFG GHZ yield and tripartite normal form
- **Claim.** For an \(M\)-party qubit stabilizer state with \(|M|=m\ge3\) and stabilizer subspace \(S\), the maximal number of \(m\)-party GHZ states extractable by local Clifford unitaries is \(p=\dim S-\dim S_{\rm loc}\), where \(S_{\rm loc}=\sum_{\alpha\in M}S_{\hat\alpha}\) and \(S_{\hat\alpha}=\{g\in S:g_\alpha=0\}\). For \(m=3\) with full local ranks \(S_\alpha=0\), the state is LCU-equivalent to \((d(A)-p)/2\) EPR pairs on \(BC\), \((d(B)-p)/2\) on \(CA\), \((d(C)-p)/2\) on \(AB\), and \(p\) GHZs, where \(d(\alpha)=\dim S_{\hat\alpha}\).
- **Sources.** [BFG, arXiv:quant-ph/0504208v1](https://arxiv.org/abs/quant-ph/0504208), Definition 2, Definition 3, Theorem 1, Theorem 2, Theorem 3 and Eqs. (12)–(13), Theorem 5; published J. Math. Phys. 47, 062106 (2006), DOI 10.1063/1.2203431.
- **Support.** Direct evidence (primary text read; quotes above).
- **Confidence.** High.
- **Hypothesis audit.** Theorem 3 requires \(m\ge3\); for \(m=2\), \(p=\frac12(\dim S-\dim S_{\rm loc})\). Theorem 5 assumes full local ranks; the paper remarks after Theorem 1 that the full-rank assumption can be dropped with more work, and the general case is handled by first extracting local \(|0\rangle\) states. Theorem 3 is stated for local Clifford unitaries; Section V/Theorem 4 and Corollary 2 show the GHZ yield is the same for arbitrary local unitaries.

### F2. Rewrite of the counts in Schmidt-rank variables
- **Claim.** In the tripartite normal form, writing \(s_A=\log_2\operatorname{rank}\rho_A\) (Schmidt rank across \(A|BC\)),
  \[
  s_A=e_{AB}+e_{AC}+g,\quad s_B=e_{AB}+e_{BC}+g,\quad s_C=e_{AC}+e_{BC}+g,
  \]
  hence \(e_{AB}=(s_A+s_B-s_C-g)/2\) (cyclic). Comparing with BFG's \(e_{AB}=(d(C)-g)/2\) gives \(d(C)=s_A+s_B-s_C\).
- **Sources.** BFG Theorem 5; elementary algebra.
- **Support.** Researcher inference from direct evidence.
- **Confidence.** High.
- **Warning.** BFG's \(d(\alpha)=\dim S_{\hat\alpha}\) is **not** the Schmidt rank \(s_\alpha\) in general (local \(|0\rangle\) states contribute to \(d\) but not to \(s\)). Under full local ranks, \(n=s_A+s_B+s_C\) and \(d(\alpha)=n-2s_\alpha\).

### F3. What determines \(g\): block ranks insufficient; naive inclusion–exclusion fails
- **Claim.** Given only the three party cut ranks (even with flat spectra), \(g\) is not determined. \(GHZ^{\otimes2}\) and the EPR triangle \(EPR_{AB}\otimes EPR_{AC}\otimes EPR_{BC}\) both have \(s_A=s_B=s_C=2\), but \(g=2\) and \(g=0\) respectively. The dimension of \(S_{\rm loc}=\sum_\alpha S_{\hat\alpha}\) is not obtainable by inclusion–exclusion of the dimensions \(d(\alpha)\): for GHZ, \(d(A)=d(B)=d(C)=1\) and all pairwise intersections are 0, yet \(\dim S_{\rm loc}=2\).
- **Sources.** BFG Theorem 3 and Theorem 5; direct computation; this lane.
- **Support.** Direct evidence + researcher derivation.
- **Confidence.** High.
- **Precise “what is given.”** Given the stabilizer subspace \(S\le\mathbb F_2^{2n}\) with its party-coordinate labels, \(g=\dim S-\dim(\sum_\alpha S_{\hat\alpha})\) is a subspace-sum dimension computable by Gaussian elimination. Given only \(s_A,s_B,s_C\) (or only the party-cut spectra), \(g\) is not determined. Whether the **full labeled coordinate matroid** of a generator matrix of \(S\) determines \(g\) is not answered by the sources read: the matroid rank function does determine \(\dim S_{\hat\alpha}=n-r_S(\alpha)\) and even \(\dim(S_{\hat A}+S_{\hat B})=n-r_S(A)-r_S(B)+r_S(A\cup B)\) (derived here), but the triple sum involves an intersection not expressible by the same two-term formula; test small matroids. The separate row matroid of \([\mathrm I;F]\) determines only coordinate-flattening ranks (party/cut profiles), not the stabilizer subspace directly.

### F4. Looi–Griffiths and qudit extensions
- **Claim.** Looi–Griffiths prove (Theorem 6 bipartition, Theorem 7 tripartition) that for squarefree \(D\) a stabilizer state on \(n\) qudits has, up to local Clifford unitaries on the three parts, the normal form with nonnegative integers \(m_{ABC},m_{AB},m_{BC},m_{AC},m_A,m_B,m_C\). They do not state the dimension formulas for the \(m\)'s. Corollary 5 reduces composite squarefree \(D\) to prime factors. Wong–Jiang (2025) extend the decomposition to arbitrary integer \(D\) using local unitaries beyond the Clifford group.
- **Sources.** [Looi–Griffiths, arXiv:1107.1761v1](https://arxiv.org/abs/1107.1761), Theorem 6, Theorem 7, Eq. (27), Corollary 5; published Phys. Rev. A 84, 052306 (2011); [Wong–Jiang, arXiv:2507.09416v2](https://arxiv.org/abs/2507.09416).
- **Support.** Direct evidence for Looi–Griffiths; abstract/scope for Wong–Jiang.
- **Confidence.** High for the normal form; medium for exact scope wording (“prime or squarefree” in abstract, Theorem 7 squarefree; primes are squarefree).
- **Caveat.** For prime-power \(D\) (e.g. \(D=4\)), the Clifford-only Looi–Griffiths proof does not cover; Wong–Jiang note stabilizer group dimensions can be up to \(2N\) in that case and require non-Clifford local unitaries. No erratum found for either paper.

### F5. Four-party limitation
- **Claim.** The three-party normal-form classification does not extend unchanged to four parties. BFG Section VIII gives a six-qubit graph state shared by \(A=\{1,4\}, B=\{3,6\}, C=\{2\}, D=\{5\}\) whose partial trace over any three qubits is maximally mixed, proves it is irreducible (Lemma 3), and shows it is not LCU-equivalent to any collection from \(E_4=\{|0\rangle,|\Psi^+\rangle,|\Psi^+_3\rangle,|\Psi^+_4\rangle,|C_4\rangle\}\). The authors state that whether a finite entanglement generating set exists for four-party stabilizer states is unknown.
- **Source.** BFG Section VIII, Figure 2, Lemma 3.
- **Support.** Direct evidence.
- **Confidence.** High.

### F6. Linear flattening = connectivity function
- **Claim.** For a linear subspace \(C\le\mathbb F_2^n\), \(\dim C=k\), and its uniform superposition tensor \(T_C=\sum_{x\in C}|x\rangle\), the rank of the flattening across a coordinate bipartition \(U|V\) satisfies
  \[
  \log_2\operatorname{rank}(T_{C,U|V})
  =\dim\operatorname{proj}_U C+\dim\operatorname{proj}_V C-k
  =\lambda_M(U),
  \]
  where \(M\) is the binary matroid represented by the columns of a generator matrix of \(C\). For a graph code \(C=\{(x,Fx)\}\), \(M\) is represented by \([\mathrm I\mid F]\).
- **Sources.** [Oxley, Definition 8.1.1](https://www.math.ens.psl.eu/~benoist/refs/Oxley.pdf#page=306); [Van den Nest–Dür–Vidal–Briegel, PRA 75, 012337 (2007)](https://arxiv.org/abs/quant-ph/0608060), graph-state cut-rank special case; derivation in this lane.
- **Support.** Direct evidence for Oxley and the graph-state formula; researcher derivation for the general linear case (proof sketch in `lane4_sources.md` S6).
- **Confidence.** High.
- **Field warning.** The support code and matroid are over \(\mathbb F_2\); the flattening matrix rank and tensor amplitudes are over \(\mathbb C\) (or another scalar field). Do not conflate ranks over the two fields. For a general complex-amplitude tensor supported on \(C\), the formula for the 0/1 tensor does not automatically apply; the brief's calibration uses unnormalized amplitudes 1 and integer Hadamards.

### F7. Uniform linear observations, entropy, and exchange
- **Claim.** If \(X\) is uniform on \(\mathbb F_2^m\) and \(Y=AX\), then \(H(Y)=\operatorname{rank}_{\mathbb F_2}(A)\) bits. Individual linear observations form a representable binary matroid; multi-bit ports give a polymatroid. Entropy is submodular, but general entropy functions need not be matroid ranks; test exchange before invoking greedy matroid optimization.
- **Sources.** Standard linear algebra/information theory; network-coding/matroidal entropy literature (see S32); Oxley.
- **Support.** Standard direct results.
- **Confidence.** High.
- **Caveat.** For nonlinear CA rules, replace this by deterministic closure/preimage counts, entropy, local Boolean derivatives, and exact global dependence; do not use matroid exchange without checking it.

### F8. OpenAI Euclidean prices: exact statement and scope
- **Claim.** Over any field \(k\) and any real Hilbert space \(K\), there is a compatible assignment \(H(T;x)\) to every tensor over \(k\) and every placement of its indices in \(K\) such that:
  1. a binary wire between \(u,v\) costs \(\|u-v\|\), and \(H(\Delta_S(q))=W(S)\log_2 q\) for every nonempty finite \(S\subset K\) and integer \(q\ge1\);
  2. for every finite \(S\subset K\) of positive diameter there is a spectral point \(F_S\) with \(H(T;x)=W(S)\log_2 F_S(T)\) for every tensor placed in \(S\) (grouping indices at each site and adjoining 1-dimensional factors at unused sites);
  3. for each nonzero \(T\), the price depends on \(x\) only through the labeled distances \(\|x_i-x_j\|\) and \(H(T;tx)=tH(T;x)\).
  Here \(W(S)=\sqrt{2\pi}\,\mathbb E\max_{s\in S}\langle g,s\rangle\) is the normalized mean width; for a planar polygon it is half the perimeter. Theorem 1.2: a spectral flat exists in every positive finite dimension over every field. Theorem 5.3: the flat law forces the value on \(\Delta_S(q)\) for any compatible spectral system realizing wire distances on a whole Euclidean flat.
- **Sources.** [OpenAI Euclidean geometry, revised PDF](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf), Theorem 1.1, Theorem 1.2, Theorem 5.3, Proposition 5.2, Theorem 3.1, Theorem 4.3; [source](https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex).
- **Support.** Direct evidence.
- **Confidence.** High for the text; theorem validity not independently checked by this lane (preprint; community revision only for attribution).
- **Lean scope.** [docs/379.md](https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md): Lean constructs prices in finite-dimensional Euclidean space over every field; on a convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices it identifies the shared-bit price with normalized mean width; the extension to infinite-dimensional real Hilbert spaces is unformalized. [Mathcommunity](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/) warns the Lean statements have not been checked by people against the paper.

### F9. Euclidean negative control: prices depend only on cut ranks
- **Claim.** On the EPR/GHZ normal form (after local invertible maps), the Euclidean price is
  \[
  H=\sum_{i<j} e_{ij}d_{ij}+g\,W(\{A,B,C\})
   =\sum_{i<j}d_{ij}\frac{s_i+s_j-s_k}{2}.
  \]
  Hence, for fixed positions, it is a function of the three party cut ranks \(s_i\) only. In particular, any EPR/GHZ normal form with the same cut ranks has the same Euclidean price for every placement; the calibration pair (both \(s_i=2t\), side distances 2) has \(H=6t\) for both.
- **Derivation.** Additivity of price under tensor products: each EPR on edge \(ij\) costs \(d_{ij}\); each GHZ costs \(W=\frac12(d_{AB}+d_{BC}+d_{CA})\) for a planar triangle. Substitute \(s_A=e_{AB}+e_{AC}+g\), etc.; the identity follows. (Researcher derivation from F8 and F2.)
- **Support.** Derived from direct evidence.
- **Confidence.** High (given Theorem 1.1).
- **Where a proof stops for general tensors.** The explicit mean-width formula is proved for \(\Delta_S(q)\) (and hence for tensor products of wires and shared labels by additivity). For a general tensor \(T\), Theorem 1.1 only gives \(H(T;x)=W(S)\log_2 F_S(T)\) with an unspecified spectral point \(F_S\). The cut-integral heuristic (average log ranks over hyperplane cuts) proves the mean width for diagonal tensors, but fails additivity for general tensors: the square example in the introduction has two cuts with log-ranks (1,2) and geometric mean \(\sqrt2\) each, while their direct sum has \(\sqrt{3\cdot3}=3\ne2\sqrt2\). No cut-integral formula for arbitrary tensors is given; the construction of \(F_S\) is nonconstructive (spectral flats, CAT(0), concentration). Thus no wire/geometry formula for an arbitrary nonlinear tensor follows from this source.

### F10. Tripod principle, pair price 2, triple price 8/3
- **Claim.** Over an algebraically closed field, for three sites at pairwise distances \(a_i+a_j\), the common-label rate satisfies
  \[
  D(a)\ge D_*(a)=a_1+a_2+a_3-\bigl(a_1^{-1}+a_2^{-1}+a_3^{-1}\bigr)^{-1},
  \]
  with the reciprocal term zero if some \(a_i=0\) (Proposition `prop:tripod`, first assertion). On a metric tripod with origin \(O\) and radially homogeneous prices, equality at one positive triple (or a zero defect limit along one arm) propagates to all positive triples (second assertion). At \((1,1,1)\), \(D_*=3-\frac13=8/3\).
- **Normalization.** In the matrix multiplication paper's Section `sec:boundary`, three tips of a unit-arm tripod are at pairwise distance 2; each of the three matrix indices is shared by two tips, so \(T_n\) has price \(6\log n\). A rank-\(r\) decomposition supplies it from a shared label of rate \(8/3\), giving rank \(r\ge n^{9/4}\).
- **Sources.** [OpenAI MM paper](https://github.com/openai/math/tree/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026), intro, `prop:tripod`, `sec:boundary`, `sec:contact`; independent exposition [lowrank seminar](https://lowrank.github.io/latent-seminar/2026-Fall/on-Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors).
- **Support.** Direct evidence (quotes in `lane4_sources.md` S9).
- **Confidence.** High for the statements; **conditional** for the use of \(D(1,1,1)=8/3\) as an unconditional spectral point.
- **Conditionality audit.** The lower bound \(D\ge D_*\) alone is an **upper** bound on the rank obstruction (if \(D\ge8/3\), then \(r\ge n^{6/D}\) is weaker than \(n^{9/4}\)). To obtain \(r\ge n^{9/4}\) one needs a spectral point with \(D\le8/3\), i.e. contact. Contact is proved from the rectangular matrix multiplication decoder in the proof by contradiction: `thm:sync` assumes \(\omega_F<9/4\); `thm:motion` says a nonconstant moving family forces exact rank \(\ge n^{9/4}\); `sec:boundary`/`sec:contact` carry contact to the unit tripod and give \(D(1,1,1)=8/3\); the rank comparison contradicts \(\omega_F<9/4\). After Theorem 1.1 (if accepted), the spectral space with contact exists unconditionally. The \(8/3\) is not the Euclidean mean width (which is 3 for the same pairwise distances).
- **Extra structure.** A metric tripod with branch point \(O\) and radial homogeneity is required. In the Euclidean plane, three points at pairwise distance 2 form an equilateral triangle whose circumradius is \(2/\sqrt3>1\); there is no point at distance 1 from all three. The Euclidean flat and the tripod have the same three leaf distances but different spectral extensions, hence \(D=3\) vs \(D=8/3\). Without the branch point/homogeneity, only the universal lower bound \(D\ge D_*\) is available; pairwise distances alone do not select the functional.
- **Does it apply to arbitrary tensors?** No. It is a price comparison for a tensor that is a product of edge wires and a shared triple label (in practice the EPR/GHZ normal form or the matrix multiplication tensor). The brief's warning stands: do not assign a price to an arbitrary nonlinear tensor from a picture of its wires.

### F11. Tripod price on the normal form and the calibration numbers
- **Claim.** For an EPR/GHZ normal form evaluated on the unit-arm contact tripod (edge distances 2, \(D=8/3\)),
  \[
  H_{\rm tripod}=2\sum_{i<j} e_{ij}+\frac83 g
  =s_A+s_B+s_C-\frac{g}{3}.
  \]
  For the calibration pair this gives: Rule 102 (EPR triangle, \(g=0\), \(\sum s=6t\)): \(H=6t\), so \(H/D=9t/4\); Rule 90 (GHZ\(^{2t}\), \(g=2t\), \(\sum s=6t\)): \(H=6t-2t/3=16t/3\), so \(H/D=2t\).
- **Sources.** The identity follows from F2 and the \(2\sum e+(8/3)g\) assignment in `sec:boundary`; arithmetic here.
- **Support.** Researcher derivation.
- **Confidence.** High conditional on F10.
- **What new operational conclusion does it supply?** On tripartite stabilizer states, \(H_{\rm tripod}\) is a linear function of the existing counts \(s_i,g\); it is **not** a new invariant. What it supplies is a *restriction-monotone* lower bound: if \(T\) is obtained from a shared \(r\)-valued label, then \(H(T)\le D\log_2 r\), so \(\log_2 r\ge H(T)/D\). For Rule 102 this is the claimed \(\log_2 r\ge9t/4\); for Rule 90 it is \(\log_2 r\ge2t\) (which is already the flattening/asymptotic-subrank bound). It is a lower bound, not an algorithm, protocol, or physical energy.

### F12. Exact, border, and asymptotic ranks at \(t=1\) and general \(t\)
- **Claim.** At \(t=1\):
  - Rule 90 normal form \(G^{\otimes2}=\Delta_{ABC}(4)\): exact rank 4, border rank 4, asymptotic rank 4.
  - Rule 102 normal form \(T_2=\sum_{i,j,k=1}^2 e_{ij}\otimes e_{jk}\otimes e_{ki}\): exact rank 7 (Winograd), border rank 7 (Landsberg), border support rank 7, asymptotic rank \(2^{\omega}\) (which equals \(2^{9/4}\) if the OpenAI lower bound holds).
  For \(t=2^k\): Rule 90 is \(G^{\otimes2t}\), rank \(2^{2t}\); Rule 102 is \(T_2^{\otimes t}\simeq T_{2^t}\), exact rank at least \((2^t)^{9/4}=2^{9t/4}\) if the lower bound holds, border rank at least \(2^{9t/4}\), asymptotic rank over \(F\) equal to \(2^{9t/4}\) by the claimed Corollary.
- **Sources.** Winograd 1971 (S24); Landsberg JAMS 2006 / arXiv:math/0407224v3 (S25, expanded erratum); Zuiddam CJTCS 2018 (S26); OpenAI MM intro and corollaries (S9). For the asymptotic rank of \(T_n\), the grouping identity \(T_n^{\otimes j}\simeq T_{n^j}\) is in the MM intro; the sharper subrank \(n^2\) is Strassen's (S16).
- **Support.** Direct evidence for exact/border rank; source statement for the claimed \(9/4\) asymptotic rank; \(\omega\) parameterization is standard.
- **Confidence.** High for exact/border rank; conditional for the \(9/4\) asymptotic rank.
- **Distinction.** Exact and border ranks at \(t=1\) are 7, while the claimed asymptotic rank is \(2^{9/4}\approx4.7568<7\). Thus border/asymptotic rank can be much smaller than exact rank; the \(t=1\) comparison “4 vs 7” is exact rank, while “2 vs \(\omega\)” is logarithmic asymptotic rank per triple.

### F13. OpenAI MM theorem: what is claimed over what field, and what is verified
- **Claim.** The Nov 24, 2026 paper states (Theorem 1.1, label `thm:square`): over every field \(F\), the exponent of square matrix multiplication is \(\omega_F=9/4\), where \(\omega_F\) is the infimum of \(s\) for which two \(n\times n\) matrices can be multiplied in \(O_{F,s}(n^s)\) scalar operations in formal arithmetic circuits with addition, subtraction, multiplication, and division by nonzero rational functions. It claims the matching lower bound: for every \(n\ge2\), at least \(\lceil n^{9/4}/2\rceil\) multiplication or division gates are required, even if linear operations are free. The upper bound \(O_{F,\varepsilon}(n^{9/4+\varepsilon})\) was prior (OpenAI Oct 2 over \(\mathbb C\); Amanov–van den Berg–Zuiddam over every field; Lü's characteristic-free separation step).
- **Sources.** OpenAI MM intro and `build/history.tex`; S18–S22; S9.
- **Support.** Direct evidence for the claim; independent expositions confirm the upper bound only.
- **Confidence.** **Preprint claim (unverified)** for the lower bound; high confidence that the paper makes the stated claim and that the upper bound has independent expositions.
- **Lean scope.** [docs/107.md](https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md): formalizes \(\omega(F;1,1,1)=9/4\), \(\alpha(F)=1/2\), and the rectangular formula for the division-free model; [docs/379.md](https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md) adds that Lean proves division preserves the square exponent and that any circuit has at least half the tensor rank in mult+div gates, while the pointwise \(\lceil n^{9/4}/2\rceil\) bound is unformalized. Mathcommunity: Lean statements not human-checked.
- **Practical meaning.** No practical \(O(n^{9/4})\) algorithm is asserted; the result is an asymptotic exponent in a formal arithmetic circuit model.

### F14. Prior work that answers the central question in the static model: asymptotic irreversibility
- **Claim.** The triangle \(T_n\) has asymptotic subrank \(n^2\) (maximal; Strassen; CVZ barriers) and asymptotic rank \(n^\omega\). The conversion triangle \(\to\) GHZ yields \(n^{2-o(1)}\) diagonal labels (OpenAI Euclidean §5.1 construction retaining \(j-i\in B\), \(k-j\in B\), \(k-i\in2B\) for a 3-AP-free \(B\)); in the many-copy limit this extracts \(2t\) GHZ bits from \(t\) triangles. Preparing a triangle from GHZ requires \(\omega t\) GHZ bits (\(9t/4\) if \(\omega=9/4\)) by tensor rank/asymptotic rank. Thus the two tensors with identical party-cut spectra are separated in the static asymptotic restriction model by \(2\) vs \(\omega\).
- **Sources.** OpenAI Euclidean §5.1 / Proposition 5.2 proof; Strassen 1987/1988 and Wigderson–Zuiddam survey p. 58; CVZ barriers paper; MM paper; lowrank exposition.
- **Support.** Direct evidence for the construction and rank identities; interpretation for the “irreversibility” reading (also stated by lowrank: “The gap between the extraction rate and the preparation cost measures irreversibility in this conversion model”).
- **Confidence.** High for the construction and the rank identities; **conditional** on \(\omega=9/4\) for the numerical \(9/4\) value; if \(\omega\) is left symbolic, the gap is \(2\) vs \(\omega>2\).
- **Scope limit.** This is exactly the matrix multiplication exponent expressed in GHZ/EPR units. It is a static/asymptotic restriction statement, not a causal, compositional, predictive, or simulation advantage. It also uses the tuned three-site/tensor-power family. It is the closest existing answer to the central question and must be cited before claiming novelty.

### F15. Output-shift collapse and port bundling
- **Claim.** For \(N=3t\), \(t=2^k\), with \(S\) the shift:
  - Rule 102\(^t\): \(y=(I+S)^t x=(I+S^t)x\).
  - Rule 90\(^t\): \(y=(S^{-1}+S)^t x=(S^{-t}+S^t)x=S^t(I+S^{-2t})x=S^t(I+S^t)x\) since \(S^{3t}=I\Rightarrow S^{-2t}=S^t\).
  Hence Rule 90\(^t\) and Rule 102\(^t\) differ by an output block shift \(S^t\), a cyclic permutation of the three output blocks across parties. This shift is not a product of local maps on the grouped parties. If output translations are declared free, the two maps become equivalent and the static rank/price gap disappears; if a lab frame is fixed and cross-party wiring is charged, it survives.
- **Sources.** Direct algebra from the brief's rule convention and \(S^{3t}=I\); not a theorem in the sources read. Corroborated conceptually by the brief's warning and by the Euclidean price being site-label dependent.
- **Support.** Researcher derivation.
- **Confidence.** High (elementary algebra).
- **Consequence.** The calibration is not invariant under “free output translations.” The strongest objection—distinction may come from port bundling/frame—is live. On the six ungrouped legs, the allowed GL(4) maps at a party mix \(x_i\) and \(y_i\) and are not local on the ungrouped legs; therefore the six-leg cut profiles are not invariant under the stated equivalence. No source establishes that all six-leg cuts match; this must be tested (see Missing evidence).

### F16. Grouped-party cut profiles and output entropy
- **Claim.** For both Rule 90 and Rule 102 at \(t=2^k\):
  - each of the three grouped party cuts has \(\log_2\) flattening rank \(2t\) and a flat squared Schmidt spectrum (each of the \(2^{2t}\) nonzero squared coefficients equals \(1/2^{2t}\));
  - under uniform independent inputs, the output entropy is \(2t\) bits (the linear map has \(\mathbb F_2\)-rank \(2t\)); Rule 170 has output entropy \(3t\) (invertible shift).
- **Sources.** BFG normal form F1/F2; direct linear algebra; rule convention.
- **Support.** Researcher derivation.
- **Confidence.** High for the grouped-party cuts; no claim for ungrouped cuts.
- **Check.** Rule 90 \(\sim G^{\otimes2t}\): each party has \(2t\) qubits, each GHZ gives one maximally entangled bit across the party cut; reduced state maximally mixed on \(2^{2t}\) dimensions. Rule 102 \(\sim T_2^{\otimes t}\): each party has \(2t\) qubits, \(t\) EPRs with each of the two other parties; reduced state maximally mixed. Rank of \(I+S^t\) on \(\mathbb F_2^{3t}\) is \(2t\) (kernel = block-constant vectors), so output distribution is uniform on a \(2t\)-dimensional subspace.

### F17. Merbis–Bakker operator entanglement is a cut-based empirical baseline
- **Claim.** Merbis–Bakker define the operator entanglement of a CA transition matrix as the Shannon entropy of squared singular values across the middle bond of its MPO, \(S_{L/2}(t)=-\sum_i s_i^2\log_2(s_i^2)\), with open boundary conditions. Maximal growth is \(S(t)=2t\) when the singular spectrum is uniform and bond dimension grows as \(4^t\). They compute it for all 88 unique ECA rules, halting at bond dimension \(D\sim1000\), and classify four empirical growth types. It is numerical/empirical, not a theorem; being a middle-bond (bipartite cut) quantity, it is a baseline that cut invariants cannot beat for that fixed ordering.
- **Source.** [arXiv:2406.04895v1](https://arxiv.org/abs/2406.04895), Sections 2–3, Eq. (5); ICCS 2024.
- **Support.** Direct evidence.
- **Confidence.** High.

### F18. Communication complexity and intrinsic universality
- **Claim.** Goles–Meunier–Rapaport–Theyssier prove that intrinsic universality implies maximal communication complexity for canonical dynamical problems (Corollary 2), and hence an intrinsically universal CA cannot be expansive, linear, or reversible (Corollary 3). Concrete rules 218, 94, 33 are not intrinsically universal. Since Rules 90, 102, 170 are additive/linear, they are not intrinsically universal by Corollary 3. Follow-up Briceño–Rapaport (2013) studies the problem-choice variant.
- **Source.** [arXiv:0912.1777v4](https://arxiv.org/abs/0912.1777), Corollaries 2–3; published TCS 412(1–2) (2011) 2–21.
- **Support.** Direct evidence + direct application.
- **Confidence.** High.

### F19. Israeli–Goldenfeld exact coarse-graining
- **Claim.** Israeli–Goldenfeld define a coarse-graining by a supercell size \(N\), a projection \(P\), and a requirement of exact commutation: \(P\) after evolution equals evolution of the coarse CA after projection, equivalently \(f_B[P(x_1),P(x_2),P(x_3)]=P(f_{A^N}[x_1,x_2,x_3])\) with single-valuedness, matrix form \(P A^N=B P_3\); time scale \(T=N\). They coarse-grain 240 of 256 elementary CA; the 16 failures are rules 30, 45, 106, 154 and symmetries, and they do not know if this is computational. Rule 110 is coarse-grained to a 63-color CA. The eight additive rules are 0, 60, 90, 102, 150, 170, 204, 240.
- **Source.** [arXiv:nlin/0508033v1](https://arxiv.org/nlin/0508033), Eqs. (1)–(5), Section IV, Section III.1; PRE 73, 026203 (2006).
- **Support.** Direct evidence.
- **Confidence.** High.

### F20. Computational mechanics, causal states, and exact transducers
- **Claim.** Causal states are equivalence classes of pasts with the same conditional distribution of futures; the \(\epsilon\)-machine is the minimal predictive model. Shalizi–Crutchfield prove Theorem 1 (maximally prescient), Theorem 2 (minimal statistical complexity \(C_\mu\)), Theorem 3 (unique up to almost-everywhere invertible map). The deterministic finite-horizon analog is the Myhill–Nerode/backward-signature partition; for deterministic subsequential transducers, minimality is characterized by equivalence of prefixes up to fixed output prefixes (Mihov–Schulz, Mohri).
- **Source.** [arXiv:cond-mat/9907176v2](https://arxiv.org/abs/cond-mat/9907176), Theorems 1–3; Crutchfield–Young PRL 63, 105 (1989); Mihov–Schulz (2019) Chapter 5; Mohri (1997).
- **Support.** Direct evidence for the theorems; standard analogy for deterministic case.
- **Confidence.** High for the source theorems; the boundary-transducer application is not in the sources (Missing evidence).

### F21. CA observability
- **Claim.** Plénet–El Yacoubi–Raïevsky–Lefèvre give criteria for observability and reconstructibility of bounded CA (linear, affine, nonlinear), including fixed or mobile sensors. No source read connects this to tensor prices.
- **Source.** Metadata: Int. J. Systems Science 53(14) (2022) 2901–2917; DOI 10.1080/00207721.2022.2064556.
- **Support.** Metadata only (publisher page 403).
- **Confidence.** Medium.

### F22. Tensor network max-flow/min-cut
- **Claim.** For tensor networks, QMF ≤ QMC always, but equality is not general: explicit networks have QMF < QMC; equality holds when all edge capacities are powers of a common integer \(d\) (Theorem 3.8). Hastings shows the ratio QMF/QMC tends to 1 as edge dimension grows. Thus a min-cut bound is an upper bound on transfer rank but not generally exact.
- **Source.** [arXiv:1508.04644v3](https://arxiv.org/abs/1508.04644), Theorem 1.1, Theorem 3.8; J. Math. Phys. 57, 062206 (2016). [arXiv:1603.03717v1](https://arxiv.org/abs/1603.03717).
- **Support.** Direct evidence.
- **Confidence.** High.

### F23. Graph-tensor asymptotic rank
- **Claim.** CVZ (2019) give an upper bound 0.77 per edge for complete-graph tensors \(k\ge4\) and ask whether some \(k\) achieves below \(2/3\). Zhou (2026 preprint) gives a conic bound \(\operatorname{MaxCut}(W)\le\log_2\widetilde R_{\mathbb F}(\mathsf{WT}(Q))\le U_{\rm CP}^\Delta(W)\); for \(\mathsf{GT}_2(K_n)\), \(\lfloor n^2/4\rfloor\le\log_2\widetilde R_{\mathbb F}(\mathsf{GT}_2(K_n))\le n^2/4\), so the edge exponent tends to \(1/2\) and the bounds coincide for even \(n\); CP/SDP programs give value \(9/4\) on the unweighted triangle. Zhou's result is an upper-bound/conic result; preprint, not peer-reviewed.
- **Source.** [arXiv:1609.07476v2](https://arxiv.org/abs/1609.07476), J. Comput. Complex. 28:57 (2019); [arXiv:2610.34273v3](https://arxiv.org/abs/2610.34273).
- **Support.** Direct evidence (abstracts).
- **Confidence.** High for CVZ; medium/conditional for Zhou (new preprint).

### F24. Network coding
- **Claim.** Single-source multicast network coding achieves the min-cut rate (Ahlswede et al.); linear network codes suffice (Li–Yeung–Cai); Koetter–Médard give the algebraic framework. Linear network codes yield representable matroids, so their entropy/rank functions satisfy Ingleton inequalities; general entropy functions need not. This is a setting where a cut bound is exact for multicast, in contrast to QMF/QMC for general tensor networks.
- **Source.** Ahlswede et al. 2000; Li et al. 2003; Koetter–Médard 2003; matroidal entropy/Ingleton literature.
- **Support.** Direct evidence from abstracts/search; standard.
- **Confidence.** High.

### F25. Arithmetic tensor geometry and simultaneous adelic comparison
- **Claim.** OpenAI *Arithmetic tensor geometry* (Dec 11, 2026) extends the half-perimeter shared-index cost to simultaneous Euclidean and divisibility approximation errors: if a dyadic sum of subexponentially many local-linear images approximates \(Y^{\otimes n}\) with one small relative Euclidean error and one error divisible by \(2^q\), and the dyadic tensor has \(o(q)\) binary fractional places, some wire product costs at least \(nw-o(n)\); for \(n\) bits shared among an equilateral unit triangle this is at least \(3n/2-o(n)\) bits. *Simultaneous adelic comparison* (Dec 14, 2026) Theorem 1.3 compares the archimedean geometric value with local measurements at all finite places for every nonzero algebraic-integer tensor and every positive scale; the sum of expected losses is bounded by the scale times the average logarithmic Frobenius norm at infinity.
- **Source.** OpenAI preprints (S11, S12), community pages, Lean scopes 382/385.
- **Support.** Abstract/scope evidence.
- **Confidence.** High for claims-as-preprint; applicability to Boolean CA is **absent** (no adelic/mixed approximation model arises). Do not invoke adelic machinery for a Boolean CA.

### F26. Version and correction audit
- **Claim.** BFG and Looi–Griffiths have no errata found; BFG only v1, Looi only v1. Landsberg's arXiv v3 contains an expanded erratum (main result stands). OpenAI's Euclidean paper received a community revision on Dec 10, 2026 that added diversity-theory citations and two unnumbered remarks in response to issue #99; no mathematical error/correction was found. The MM paper has no community revision notes. The OpenAI README warns results are at different verification stages, not all formalized, and some unformalized results could have issues; mathcommunity says Lean statements are not human-checked against the papers.
- **Sources.** S1, S2, S8, S9, S15, S25.
- **Support.** Direct evidence from pages/history/issue.
- **Confidence.** High.

---

## Contradictions and disputes

1. **No mathematical contradiction among BFG, Looi–Griffiths, Wong–Jiang.** Looi–Griffiths extend BFG's existence normal form from qubits to squarefree qudits; Wong–Jiang extend to arbitrary qudits using broader local unitaries. Looi's abstract says “prime or squarefree” while Theorem 7 is stated for squarefree; primes are squarefree, so this is wording, not contradiction. No erratum found.
2. **No contradiction between BFG's \(d\)-formula and the brief's \(s\)-formula**, once \(d(\alpha)=\dim S_{\hat\alpha}\) is distinguished from \(s_\alpha=\log_2\) Schmidt rank. Conflating them would make the formulas appear inconsistent; they are related by \(d(C)=s_A+s_B-s_C\) in the tripartite normal form (and \(d(\alpha)=n-2s_\alpha\) under full local ranks).
3. **The Euclidean mean width (3) vs tripod rate (8/3) is not a contradiction.** They are prices in different spectral spaces over the same three pairwise distances: the Euclidean flat has no branch point at distance 1 from all three tips; the tripod is non-Euclidean (CAT(0) spectral space). The lowrank exposition states: “The distances agree, but the two configurations extend into different spectral spaces.” Both are consistent with the universal lower bound \(D\ge D_*\) (3 ≥ 8/3).
4. **OpenAI's claimed \(\omega=9/4\) is in tension with the pre-2026 state of the art** (previously \(\omega\) upper bounds ~2.371 and trivial lower bound 2). This is not a contradiction in the sources: the Oct 2026 upper bound \(9/4\) is independently exposited; the Nov 24 lower bound is a new preprint claim without independent verification. Record as **unverified/disputed**, not refuted.
5. **Search-result metadata error:** an early search result titled arXiv:2610.34273 “Asymptotic Rank of Complete Graph Tensors”; the actual paper is “Asymptotic Rank of Weighted Graph Tensors via Completely Positive Bounds.” Flagged; primary page used.
6. **Attribution dispute (resolved):** issue #99 alleged missing citations to diversity theory; the Dec 10 community revision added citations/remarks. No mathematical disagreement.
7. **Merbis–Bakker’s empirical operator entanglement is not contradicted by our cut results**; it is a numerical/empirical middle-bond measure for open-boundary ECA, not a theorem about all cuts or multipartite invariants. Avoid treating its “complexity” as a proven complexity class.

---

## Missing evidence and unresolved questions

1. **Six ungrouped-leg cut profiles.** No source computes all bipartitions of the six ungrouped legs for Rule 90 vs Rule 102, nor the \(6t\)-leg cuts at \(t>1\). The grouped-party GL(4) maps mix \(x_i\) and \(y_i\); they do not act locally on the six legs, so equality of all ungrouped cut profiles is not implied. Because the brief's central bet and strongest objection hinge on port bundling, this is the first computation to run.
2. **Independent verification of \(\omega_F\ge9/4\) and of the tripod contact.** The upper bound is independently exposited; the lower bound is only the Nov 24 preprint. The Lean formalization does not cover the pointwise \(\lceil n^{9/4}/2\rceil\) bound; mathcommunity says Lean statements are not human-checked. Treat all \(9/4\)-specific numerical claims (including \(D(1,1,1)=8/3\) as an unconditional spectral point and the \(9t/4\) preparation cost) as conditional.
3. **Whether \(g\) is recoverable from a full labeled matroid.** The BFG formula needs the actual subspaces \(S_{\hat\alpha}\) and their sum. Block ranks are insufficient (GHZ vs EPR triangle); naive inclusion–exclusion fails (GHZ). Whether the coordinate matroid rank function of a generator matrix of \(S\) (or of \([\mathrm I;F]\)) determines the triple subspace-sum dimension is not answered in the sources; lane 2 should test small binary matroids/counterexamples.
4. **Causal/operational advantage.** No source found ties tensor prices, GHZ yield, or graph-tensor asymptotic rank to prediction, simulation, sensor placement, or control at fixed correctness. Merbis–Bakker is an empirical MPO baseline, Goles et al. a universality exclusion, Israeli–Goldenfeld an exact coarse-graining, Shalizi–Crutchfield an abstract minimal predictor, Plénet et al. observability criteria, QMF/QMC a network bound. Whether the multipartite gap survives composition and changes a concrete decision remains open.
5. **Indecomposable extensive family.** The \(t=2^k\) family factorizes into \(t\) independent copies of the 3-site tensor. No source found constructs an extensive gap with no decomposition into repeated bounded-size triples in the original dependency graph, or one surviving optimization over translations/reflections.
6. **Full-text verification of some secondary/older sources.** Martin–Odlyzko–Wolfram full text was inaccessible (PDF >20 MB or aborted); theorem numbers (e.g. cycle-structure Theorem 4.3) are from a search snippet only. Oxley's definition was verified from search snippets/page indices, not a full fetched book. Plénet et al. page returned HTTP 403. These are bibliographic/context sources, not decision-critical.
7. **Qudit count formulas.** Looi–Griffiths do not state dimension formulas for the EPR/GHZ counts; BFG's formulas are for qubits. Whether the \(g/e\) formulas extend verbatim to squarefree/arbitrary qudits with subgroup dimensions is not explicitly stated (likely derivable, but not sourced).
8. **Exact statement alignment of Lean family 379.** The scope doc states what Lean claims to formalize, but this lane did not inspect or run the Lean proof; mathcommunity explicitly warns no human check of statement alignment.

---

## Strongest objections (source-based)

1. **Port bundling / frame dependence.** Rule 90 and Rule 102 differ by an output block shift \(S^t\) (F15). If output translations are free, they are equivalent and the gap disappears. The “all cuts identical” statement is only for the grouped parties \(A=(x_0,y_0)\) etc., and only for party-cut ranks/spectra; ungrouped cuts are untested and not invariant under the grouped GL(4) equivalence.
2. **The gap is the matrix multiplication exponent in disguise.** The static asymptotic separation \(2\) vs \(\omega\) is equivalent to \(\widetilde R(T_2)=2^\omega\) and \(\widetilde Q(T_2)=4\). The claimed \(9/4\) value and the \(8/3\) tripod contact are conditional on the unverified lower-bound preprint. Without it, the classical statement is \(2\) vs \(\omega\) with \(\omega\in[2,9/2]\) and no new algorithm/lower bound on CA runtime.
3. **Tuned, factorized family.** \(t=2^k\), \(N=3t\), three contiguous blocks: the tensor is \(t\) copies of a 3-site tensor. It provides no generic complexity, no indecomposable extensive gap, and no evidence for arbitrary spacetime dependency graphs.
4. **No causal/prediction advantage.** All operational baselines in the sources are cut-based or exact-minimization baselines; no source shows the invariant changes a decision or beats MPO bond dimension/causal states/observability rank.
5. **Verification and formalization gaps.** OpenAI family 379 is a recent preprint release with a community revision only for attribution; Lean is partial and not human-checked; lower bound unverified. Do not present the \(9/4\) theorem or the tripod contact as settled in the report without that caveat.

---

## Sources (kept/rejected summary; full ledger in `lane4_sources.md`)

**Kept (core):**
- BFG, [arXiv:quant-ph/0504208v1](https://arxiv.org/abs/quant-ph/0504208) — qubit GHZ yield and tripartite normal form (Theorem 3, Theorem 5, Section VIII).
- Looi–Griffiths, [arXiv:1107.1761v1](https://arxiv.org/abs/1107.1761) — squarefree qudit normal form (Theorem 7).
- Wong–Jiang, [arXiv:2507.09416v2](https://arxiv.org/abs/2507.09416) — arbitrary-D extension.
- Oxley, *Matroid Theory* 2nd ed., Definition 8.1.1 — connectivity function.
- Van den Nest–Dür–Vidal–Briegel, [arXiv:quant-ph/0608060](https://arxiv.org/abs/quant-ph/0608060) — graph-state cut rank.
- OpenAI Euclidean geometry, [revised PDF](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) — Theorem 1.1, 1.2, 5.3, Prop 5.2; §5.1.
- OpenAI MM nine fourths, [repo](https://github.com/openai/math/tree/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026) — Theorem 1.1, `prop:tripod`, `sec:boundary`, `sec:contact`.
- OpenAI Lean scopes [379](https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md), [107](https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md); [README/history](https://github.com/openai/math/blob/main/README.md), [issue #99](https://github.com/mathcommunity/oai-math-revised/issues/99).
- Amanov–van den Berg–Zuiddam [arXiv:2610.30054](https://arxiv.org/abs/2610.30054), Lü [arXiv:2610.18914](https://arxiv.org/abs/2610.18914), Pass [arXiv:2610.28627](https://arxiv.org/abs/2610.28627), Doğan [arXiv:2611.09716](https://arxiv.org/abs/2611.09716), ECCC TR26-298 — independent upper-bound expositions.
- CVZ universal points [arXiv:1709.07851](https://arxiv.org/abs/1709.07851) — Strassen spectral theorem, quantum functionals; CVZ graph tensors [arXiv:1609.07476](https://arxiv.org/abs/1609.07476); CVZ irreversibility [arXiv:1812.06952](https://arxiv.org/abs/1812.06952); Wigderson–Zuiddam survey.
- Winograd 1971; Landsberg [arXiv:math/0407224](https://arxiv.org/math/0407224) (expanded erratum); Zuiddam [arXiv:1705.09652](https://arxiv.org/abs/1705.09652).
- Cui et al. [arXiv:1508.04644](https://arxiv.org/abs/1508.04644); Hastings [arXiv:1603.03717](https://arxiv.org/abs/1603.03717).
- Ahlswede et al. 2000; Li et al. 2003; Koetter–Médard 2003.
- Merbis–Bakker [arXiv:2406.04895](https://arxiv.org/abs/2406.04895); Goles et al. [arXiv:0912.1777](https://arxiv.org/abs/0912.1777); Briceño–Rapaport TCS 468 (2013); Israeli–Goldenfeld [arXiv:nlin/0508033](https://arxiv.org/nlin/0508033); Shalizi–Crutchfield [arXiv:cond-mat/9907176](https://arxiv.org/cond-mat/9907176); Crutchfield–Young 1989; Mihov–Schulz (2019); Mohri (1997); Plénet et al. (2022); Schlingemann–Vogts–Werner [arXiv:0804.4447](https://arxiv.org/abs/0804.4447); Gütschow et al. [arXiv:0906.3195](https://arxiv.org/abs/0906.3195).
- OpenAI arithmetic tensor geometry / simultaneous adelic comparison — kept for coverage, marked conditional/out-of-scope.

**Rejected/deprioritized:**
- Search summaries, MathWorld, aggregator pages — discovery only.
- quantumresearch.center education pages — secondary, no clear review; used only as lead.
- OpenAI arithmetic tensor geometry/adelic for Boolean CA — no mixed approximation model; conditional.
- Martin–Odlyzko–Wolfram full text — inaccessible; bibliographic only.
- Publisher pages returning 403 — metadata only.

---

## Next steps (most useful follow-ups)

1. **Compute the full cut atlas of the 6-leg (and \(6t\)-leg) tensors** for Rules 90 and 102; test whether any ungrouped cut distinguishes them. If yes, quantify the smallest cut and settle the port-bundling objection. This is lane 1/2 work but is the highest-value audit follow-up.
2. **Independent proof check of the OpenAI lower bound / tripod contact.** Focus on `thm:sync` → `thm:motion` → `prop:tripod` → `thm:square`, and on the family/analytic continuation (Gauss valuation, CAT(0) spectral space). At minimum, verify the chain of hypotheses and whether any step secretly assumes \(\omega<9/4\) beyond the intended contradiction.
3. **Human-check Lean `docs/379.md` and `docs/107.md` against the papers**, especially (a) mean-width chart hypotheses (CAT(0), jointly convex diagonal prices), (b) division vs division-free models, (c) pointwise gate lower bound absent.
4. **Test the matroid question for \(g\):** enumerate small tripartite stabilizer states / binary subspaces; see whether the coordinate matroid rank function determines \(\dim(S_{\hat A}+S_{\hat B}+S_{\hat C})\), and whether the row matroid of \([\mathrm I;F]\) can differ while party cut ranks match.
5. **Operational benchmark:** compare tensor-price/tripod invariants with exact MPO bond dimension, causal-state quotient, and observability rank on small open-boundary transducers; report only if there is a measured decision improvement. Keep the calibrated 3-site pair as a fixture, not as evidence of generic advantage.
6. **Search for independent verification / errata** of the OpenAI lower bound before final report; monitor mathcommunity issues and arXiv comments/expositions (none found at this snapshot).

---

## Appendix: exact quotations used

- BFG Theorem 3: “Let \(|\Psi\rangle\in\mathcal B^n\) be an \(M\)-party stabilizer state with a stabilizer group \(S\). Suppose that \(m=|M|\ge3\). The maximal number of states \(|\Psi^+_m\rangle\) extractable from \(|\Psi\rangle\) by local Clifford unitaries is equal to \(\Delta(\Psi)\).” (Eq. (13): \(\Delta(\Psi)=n-\dim(S_{\rm loc})=\dim(S)-\dim(S_{\rm loc})\).)
- BFG Theorem 5: “The state \(|\Psi\rangle\) is LCU-equivalent to a collection of \((d(A)-p)/2\) copies of \(|\Psi^+\rangle\) shared by \(B\) and \(C\), \((d(B)-p)/2\) copies ... shared by \(C\) and \(A\), \((d(C)-p)/2\) copies ... shared by \(A\) and \(B\), \(p\) copies of the GHZ state.”
- BFG Section VIII: “We give an example of a state that is not LCU-equivalent to any collection of states from \(E_4\)... To the authors' best knowledge, the answer [whether a finite EGS exists] is unknown.”
- Looi–Griffiths Theorem 7: “For squarefree \(D\), let \(|S\rangle\) be a stabilizer state with \(n\ge3\) qudits. For any tripartition ... there exists Clifford unitaries \(U_A,U_B,U_C\) ... \(U_AU_BU_C|S\rangle=|GHZ\rangle^{\otimes m_{ABC}}\otimes|EPR\rangle^{\otimes m_{AB}}\otimes\cdots\).”
- OpenAI Euclidean Theorem 1.1: “Let \(k\) be any field and \(K\) any real Hilbert space. There is a compatible assignment \(H(T;x)\) ... A binary wire between \(u\) and \(v\) costs \(\|u-v\|\). More generally, \(H(\Delta_S(q))=W(S)\log_2 q\)... For each finite set \(S\subset K\) of positive diameter there is a spectral point \(F_S\) such that \(H(T;x)=W(S)\log_2 F_S(T)\)...”
- OpenAI Euclidean intro: “For planar sites whose convex hull is a polygon this value per bit is half the hull’s perimeter.”
- OpenAI MM Theorem: “Over every field \(F\), the exponent of square matrix multiplication is \(\omega_F=9/4\).”
- OpenAI MM intro: “The \(9/4\) upper bound was established over \(\mathbb C\) by OpenAI ... and over every field by Amanov, van den Berg and Zuiddam ..., following Lü’s extension to arbitrary characteristic. We prove the matching lower bound.”
- OpenAI MM intro: “The critical ratio occurs at three tips of a tripod with unit arms. The distances between tips are all two. If the shared-label rate is \(8/3\), the ratio is \(6/(8/3)=9/4\).”
- OpenAI MM `prop:tripod`: “Their common-label rate \(D(a)\) satisfies \(D(a)\ge D_*(a):=a_1+a_2+a_3-(a_1^{-1}+a_2^{-1}+a_3^{-1})^{-1}\)... If \(D(a)-D_*(a)\) vanishes at one positive triple, it vanishes at every positive triple.”
- OpenAI MM `sec:contact`: “In particular a homogeneous tripod with contact in either regime has \(D(1,1,1)=3-1/3=8/3\), the equal-arm value used in Section `sec:boundary`.”
- OpenAI MM `sec:boundary`: “Consider a square matrix product of side \(n\), with its two inputs and its output at the tips of a tripod with three unit arms. Each of the three matrix indices is shared by two tips at distance 2, so the product tensor has price \(6\log n\). A rank-\(r\) decomposition supplies that tensor from a label with \(r\) values shared by all three tips. If the rate of this shared label is \(8/3\), its price is \((8/3)\log r\), and price monotonicity gives \(r\ge n^{9/4}\).”
- lowrank exposition: “On the Euclidean flat the three independent binary wires cost \(6\) and their common-label counterpart costs \(3\). At equality in the companion paper’s tripod bound, those prices are \(6\) and \(8/3\). The distances agree, but the two configurations extend into different spectral spaces.”
- OpenAI Lean docs 379: “On a finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices, Lean proves that a bit shared among a nonempty finite set of sites costs the normalized mean width of their convex hull... The paper’s extension to infinite-dimensional real Hilbert spaces remains unformalized.” “The paper’s lower bound of \(\lceil n^{9/4}/2\rceil\) ... remains unformalized.”
- mathcommunity issue #99 contribution note: “Claude: Added citations to the diversity theory ... Reported by @PaulFredTupper in issue #99...” and page statement: “Nobody has checked whether the Lean statements say what the paper claims.”
- Merbis–Bakker Eq. (5): \(S_{L/2}(t)=-\sum_i s_i^2\log_2(s_i^2)\); “This theoretically maximal growth occurs when the singular value spectrum is uniform and the bond dimension grows as \(4^t\), such that \(S(t)=2t\).”
- Goles et al. Corollary 3: “Let \(F\) be an intrinsically universal CA, then \(F\) cannot be: neither expansive nor linear nor reversible.”
- Israeli–Goldenfeld Eq. (5): “\(P\cdot A^N=B\cdot P_3\).”
- Shalizi–Crutchfield Theorem 2: “For all prescient rivals \(\hat{\mathcal R}\), \(C_\mu(\hat{\mathcal R})\ge C_\mu(\mathcal S)\).”

---

## Residual risks for the coordinator

- The \(9/4\) lower bound and the exact \(8/3\) tripod contact are **not independently verified**; do not treat them as settled in cross-lane conclusions. Keep formulas parameterized by \(\omega\) wherever possible.
- The “all cuts identical” claim is **only** for the grouped three-party cuts and party-cut ranks/spectra. Six-leg cuts are untested and the output shift between Rules 90 and 102 is not a local map.
- Family 379 Lean coverage is partial and human-unchecked; family 379 is a catalogue family number, not a theorem number.
- The calibrated family is factorized/tuned; it does not establish generic complexity or a CA runtime lower bound.
- No operational (prediction/simulation/observation/control) gain is sourced; all operational baselines remain the comparison standard.
