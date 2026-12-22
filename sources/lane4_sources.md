# Lane 4 — Structured source ledger

Round 1, lane 4 (source and theorem audit). Snapshot boundary: OpenAI `math` repository `history.md` read through the December 19, 2026 entry; community-revised (`mathcommunity/oai-math-revised`) pages and PDFs read through the December 10, 2026 revision; arXiv versions are named explicitly. URLs were fetched directly except where marked **metadata-only** or **secondary**.

Labels used below:
- **Read primary** — full text / HTML / extracted PDF was read (or the relevant section was searched in the fetched text).
- **Abstract only** — arXiv abstract page or publisher abstract was read; theorem numbers not verified.
- **Metadata only** — bibliographic record or search snippet; full text inaccessible (marked).
- **Secondary** — independent or semi-independent exposition, not the primary source.

---

## Version and correction-status summary

| Source | Version read | Published / identifier | Corrections / status found |
|---|---|---|---|
| Bravyi–Fattal–Gottesman (BFG) | arXiv:quant-ph/0504208v1 (27 Apr 2005) | J. Math. Phys. 47, 062106 (2006), DOI 10.1063/1.2203431 | No erratum found in search; v1 only |
| Looi–Griffiths | arXiv:1107.1761v1 (9 Jul 2011) | Phys. Rev. A 84, 052306 (2011), DOI 10.1103/PhysRevA.84.052306 | No erratum found; v1 only |
| Wong–Jiang | arXiv:2507.09416v2 (26 Sep 2025) | preprint | Extends to arbitrary D using non-Clifford unitaries; not an erratum |
| Oxley, *Matroid Theory* | 2nd ed. (2011) | OUP; Definition 8.1.1, p. 306 | Standard text |
| Van den Nest–Dür–Vidal–Briegel | arXiv:quant-ph/0608060v1 | Phys. Rev. A 75, 012337 (2007) | No correction found |
| OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors* | Nov 24, 2026; community-revised Dec 10, 2026 | OpenAI Math Release; 87 pp. in revised PDF | Community revision added diversity citations/remarks; issue #99 closed; no mathematical correction found |
| OpenAI, *The matrix multiplication exponent is nine fourths* | Nov 24, 2026 | OpenAI Math Release | No community revision/notes found; lower bound not independently verified |
| OpenAI, *An Upper Bound of 9/4 for the Matrix Multiplication Exponent* | Oct 2, 2026 | OpenAI Math Release | Upper bound only; basis of the Nov 24 upper-bound citation |
| OpenAI, *Arithmetic tensor geometry* | Dec 11, 2026 | OpenAI Math Release, family 382 | No independent check found; Lean scope 382 |
| OpenAI, *Simultaneous adelic comparison and arithmetic tensor geometry* | Dec 14, 2026 | OpenAI Math Release, family 385; Theorem 1.3 | No independent check found; Lean scope 385 |
| OpenAI `lean/docs/379.md` and `lean/docs/107.md` | current `main` | OpenAI Math Release | Scope documents; mathcommunity warns Lean statements not human-checked against papers |
| Strassen 1986 / 1987 / 1988 / 1991 | metadata | FOCS 1986 pp. 49–54; J. reine angew. Math. 375–376 (1987) 406–443; 384 (1988) 102–152; 413 (1991) 127–180 | Standard references |
| Christandl–Vrana–Zuiddam (universal points) | arXiv:1709.07851v3 (26 May 2018) | J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996 | No correction found |
| Christandl–Vrana–Zuiddam (graph tensors) | arXiv:1609.07476v2 (10 Sep 2019) | J. Comput. Complex. 28:57 (2019), DOI 10.1007/s00037-018-0172-8 | No correction found |
| Christandl–Vrana–Zuiddam (irreversibility) | arXiv:1812.06952v4 (5 Mar 2022) | Theory of Computing 17(2) (2021) 1–32, DOI 10.4086/toc.2021.v017a002 | Updated Example 13 in v4 |
| Winograd 1971 | metadata | Linear Algebra Appl. 4(4) (1971) 381–388, DOI 10.1016/0024-3795(71)90009-7 | Classic rank-7 result |
| Landsberg 2006 | arXiv:math/0407224v3 (5 Apr 2006) | J. Amer. Math. Soc. 19(2) (2006) 447–459 | arXiv comment: “version published in JAMS plus expanded erratum” |
| Zuiddam 2018 (border support rank) | arXiv:1705.09652v1 | Chicago J. Theoret. Comput. Sci. 2018, article 5 | No correction found |
| Amanov–van den Berg–Zuiddam | arXiv:2610.30054v1 (21 Oct 2026) | preprint | Upper-bound exposition + barriers; independent of lower bound |
| Houxi Lü | arXiv:2610.18914v1 (12 Oct 2026) | preprint | Upper bound over arbitrary characteristic |
| Rafael Pass | arXiv:2610.28627v2 (30 Oct 2026) | preprint | Constructive elementary upper bound |
| Mahmut Levent Doğan | arXiv:2611.09716v1 (6 Nov 2026) | preprint | Tensor-value exposition of upper bound |
| Martin–Odlyzko–Wolfram | metadata + search snippet; full PDF >20 MB, not fetched | Comm. Math. Phys. 93 (1984) 219–258, DOI 10.1007/BF01223745 | Theorem numbers unverified |
| Israeli–Goldenfeld | arXiv:nlin/0508033v1 (24 Aug 2005) | Phys. Rev. E 73, 026203 (2006), DOI 10.1103/PhysRevE.73.026203 | No correction found |
| Goles–Meunier–Rapaport–Theyssier | arXiv:0912.1777v4 (16 Sep 2010) | Theoret. Comput. Sci. 412(1–2) (2011) 2–21, DOI 10.1016/j.tcs.2010.10.005 | No correction found |
| Briceño–Rapaport | metadata | Theoret. Comput. Sci. 468 (2013) 1–11, DOI 10.1016/j.tcs.2012.11.011 | Follow-up |
| Merbis–Bakker | arXiv:2406.04895v1 (7 Jun 2024) | ICCS 2024, LNCS 14832, pp. 33–47, DOI 10.1007/978-3-031-63749-0_3 | No correction found; numerical/empirical |
| Schlingemann–Vogts–Werner | arXiv:0804.4447v1 | J. Math. Phys. 49, 112104 (2008), DOI 10.1063/1.3005565 | No correction found |
| Gütschow–Uphoff–Werner–Zimborás | arXiv:0906.3195v2 (1 Feb 2010) | J. Math. Phys. 51, 015203 (2010), DOI 10.1063/1.3278513 | v2 corrected Lemma 4.9/typos |
| Shalizi–Crutchfield | arXiv:cond-mat/9907176v2 (19 Jun 2000) | J. Stat. Phys. 104 (2001) 817–879, DOI 10.1023/A:1010388907793 | No correction found |
| Crutchfield–Young 1989 | metadata | Phys. Rev. Lett. 63(2) (1989) 105–108, DOI 10.1103/PhysRevLett.63.105 | Classic |
| Cui–Freedman–Sattath–Stong–Vazirani | arXiv:1508.04644v3 (30 Jun 2016) | J. Math. Phys. 57, 062206 (2016), DOI 10.1063/1.4954231 | v3 added motivations/refs |
| Hastings | arXiv:1603.03717v1 | Comm. Math. Phys. (2016), DOI 10.1007/s00220-016-2791-8 | No correction found |
| Zhou (weighted graph tensors) | arXiv:2610.34273v3 (11 Nov 2026) | preprint, 82 pp. | New preprint; not peer reviewed |
| Wigderson–Zuiddam survey | 2025 PDF; Bull. AMS published 2026-02-18 | DOI 10.1090/bull/1880 | Independent exposition |

---

## A. Tripartite stabilizer normal forms and counts

### S1. Bravyi, Fattal, Gottesman — GHZ extraction yield
- **Citation:** S. Bravyi, D. Fattal, D. Gottesman, “GHZ extraction yield for multipartite stabilizer states,” J. Math. Phys. **47**, 062106 (2006); arXiv:quant-ph/0504208v1 (27 Apr 2005); DOI 10.1063/1.2203431.
- **URL:** https://arxiv.org/abs/quant-ph/0504208 ; PDF read via https://arxiv.org/pdf/quant-ph/0504208 (v1).
- **Field / hypotheses:** qubits; stabilizer group is a binary self-dual subspace \(S \subset G^n\) with phases ignored; \(m=|M|\) parties; Theorem 3 requires \(m\ge 3\); Theorem 5 assumes full local ranks \(S_\alpha=0\) for all parties \(\alpha\), where \(S_\alpha=\{g\in S:g_\beta=0\ \forall \beta\ne\alpha\}\). The paper notes (remark after Theorem 1) that the full-local-ranks assumption in Theorem 1 can be dropped with more work.
- **Definitions (verbatim structure):** Definition 2: \(S_{\hat\alpha}=\{g\in S:g_\alpha=0\}\) (co-local: acts trivially on \(\alpha\)); \(S_\alpha=\{g\in S:g_\beta=0\ \forall \beta\ne\alpha\}\) (local). Definition 3: full local ranks iff all \(S_\alpha=0\). In general, if \(\operatorname{Rk}(\rho_\alpha)=2^k\), then \(\dim(S_\alpha)=n_\alpha-k\).
- **Theorem 1 (LCU equivalence), Theorem 2 (extractability):** LCU-equivalence criterion via linear injective/symplectic map preserving local commutation; extraction criterion includes condition (ii) \((T\cdot S')_{\hat\alpha}=T\cdot(S'_{\hat\alpha})\).
- **Theorem 3 (GHZ yield):** for \(m\ge3\), maximal number of \(m\)-party GHZ states extractable by local Clifford unitaries is
  \[
  p=\dim(S)-\dim(S_{\rm loc}),\qquad S_{\rm loc}=\sum_{\alpha\in M}S_{\hat\alpha}.
  \]
  Equations (12) and (13): \(S_{\rm loc}=\sum_{\alpha\in M}S_{\hat\alpha}\), \(\Delta(\Psi)=n-\dim(S_{\rm loc})=\dim(S)-\dim(S_{\rm loc})\). For bipartite systems, \(p=\frac12(\dim(S)-\dim(S_{\rm loc}))\).
- **Theorem 4 / Corollary 2:** \(\Omega(\Psi)=\dim(S)-\dim(S_{\rm loc})\) equals the Linden–Popescu–Wootters multipartite-correlation measure; Corollary 2 states Theorem 3 gives the GHZ extraction yield for arbitrary local unitary operations, not only Clifford.
- **Theorem 5 (tripartite normal form, full local ranks):** with \(p=\dim(S)-\dim(S_{\rm loc})\) and \(d(\alpha)=\dim(S_{\hat\alpha})\), \(|\Psi\rangle\) is LCU-equivalent to
  - \((d(A)-p)/2\) copies of \(|\Psi^+\rangle\) shared by \(B,C\);
  - \((d(B)-p)/2\) copies shared by \(C,A\);
  - \((d(C)-p)/2\) copies shared by \(A,B\);
  - \(p\) copies of the GHZ state.
- **Four-party limit:** Section VIII constructs a six-qubit graph state \(|G\rangle\) on graph \(G\) (Figure 2) shared by \(A=\{1,4\}, B=\{3,6\}, C=\{2\}, D=\{5\}\); the partial trace over any three qubits is maximally mixed; Lemma 3 proves \(|G\rangle\) is irreducible (no EPR/GHZ extractable); it is not LCU-equivalent to any collection from \(E_4\). The authors state that whether a finite entanglement generating set exists for four-party stabilizer states is unknown.
- **Corrections:** no erratum found; v1 only. The PDF text has a compile stamp “Dated: August 3, 2018” which is not a new version.
- **Relevance / confidence:** high; primary text read. This is the authoritative source for the \(g\) formula and the tripartite normal form.

### S2. Looi, Griffiths — qudit tripartite stabilizer states
- **Citation:** S. Y. Looi, R. B. Griffiths, “Tripartite Entanglement in Qudit Stabilizer States and Application in Quantum Error Correction,” Phys. Rev. A **84**, 052306 (2011); arXiv:1107.1761v1 (9 Jul 2011); DOI 10.1103/PhysRevA.84.052306.
- **URL:** https://arxiv.org/abs/1107.1761 (PDF v1 read).
- **Field / hypotheses:** qudits of local dimension \(D\) with \(D\) prime or squarefree; the abstract says “prime or a squarefree integer”; Theorem 7 is stated for squarefree \(D\) (primes are squarefree). Local Clifford unitaries \(U_A,U_B,U_C\).
- **Theorem 6 (bipartition):** for squarefree \(D\), any bipartite stabilizer state is, up to local Cliffords, EPR pairs times unentangled single-qudit states.
- **Theorem 7 (tripartition):** for squarefree \(D\), any tripartite stabilizer state is, up to local Cliffords,
  \[
  |GHZ\rangle^{\otimes m_{ABC}}\otimes |EPR\rangle^{\otimes m_{AB}}\otimes |EPR\rangle^{\otimes m_{BC}}\otimes |EPR\rangle^{\otimes m_{AC}}\otimes |+\rangle^{\otimes m_A}\otimes |+\rangle^{\otimes m_B}\otimes |+\rangle^{\otimes m_C},
  \]
  with nonnegative integers \(m\). The paper does **not** state explicit dimension formulas for the \(m\)'s (unlike BFG's qubit Theorems 3 and 5). Proof reduces squarefree \(D\) to prime \(D\) via Corollary 5 (decomposition into prime factors).
- **Extension (not an erratum):** Y. Wong, L. Jiang, “Local unitary decomposition of tripartite arbitrary leveled qudit stabilizer states into \(p\)-level-qudit EPR and GHZ state,” arXiv:2507.09416v2 (26 Sep 2025), extends the normal form to arbitrary integer \(D\) by allowing local unitaries beyond the Clifford group. It notes that for prime-power \(D=p^n\), stabilizer-group dimensions can be up to \(2N\), unlike squarefree \(D\); hence the Clifford-only proof does not cover \(D=4\).
- **Corrections:** none found.
- **Relevance / confidence:** high for the existence normal form; medium for scope wording (“prime or squarefree” vs Theorem 7 squarefree).

### S3. BFG formula rewritten in terms of Schmidt ranks
- **Derivation (researcher inference, elementary):** In the tripartite normal form, let \(s_A=\log_2\) Schmidt rank across \(A|BC\). Each EPR touching \(A\) and each GHZ contributes one bit, so
  \[
  s_A=e_{AB}+e_{AC}+g,\quad s_B=e_{AB}+e_{BC}+g,\quad s_C=e_{AC}+e_{BC}+g.
  \]
  Solving:
  \[
  e_{AB}=\frac{s_A+s_B-s_C-g}{2},\quad
  e_{AC}=\frac{s_A+s_C-s_B-g}{2},\quad
  e_{BC}=\frac{s_B+s_C-s_A-g}{2}.
  \]
  Comparing with BFG Theorem 5, \(e_{AB}=(d(C)-g)/2\), gives \(d(C)=s_A+s_B-s_C\) (and cyclic). Thus BFG's \(d(\alpha)=\dim S_{\hat\alpha}\) is **not** the Schmidt rank \(s_\alpha\); the two agree in the calibration examples but differ in general (e.g. a local \(|0\rangle_A\otimes|\mathrm{EPR}\rangle_{BC}\) has \(s_A=0\) but \(d(A)=2\)). Under full local ranks \(n=s_A+s_B+s_C\) and \(d(\alpha)=n-2s_\alpha\).
- **Given-data audit:** \(g=\dim L-\dim(\sum_\alpha \hat L_\alpha)\) (BFG's \(S\), \(S_{\hat\alpha}\)) is a subspace-sum dimension. It is not determined by block ranks \(s_A,s_B,s_C\): \(GHZ^{\otimes2}\) has \(s=(2,2,2), g=2\), while the EPR triangle (\(\mathrm{EPR}_{AB}\otimes\mathrm{EPR}_{AC}\otimes\mathrm{EPR}_{BC}\)) has \(s=(2,2,2), g=0\). Naive inclusion-exclusion of dimensions also fails: for GHZ, \(d(A)=d(B)=d(C)=1\), all pairwise co-local intersections are 0, yet \(\dim(\sum S_{\hat\alpha})=2\), not 3. Whether the full labeled coordinate matroid of a generator matrix of \(S\) (or of the graph-code matrix \([\mathrm I;F]\)) determines \(g\) is **not answered in the sources read**; see Missing evidence.

---

## B. Matroids, linear graph tensors, connectivity

### S4. Oxley — matroid connectivity function
- **Citation:** J. Oxley, *Matroid Theory*, 2nd ed., Oxford University Press, 2011; Definition 8.1.1, p. 306 (search-verified; chapter 8 “Higher Connectivity”).
- **Definition:** \(\lambda_M(X)=r_M(X)+r_M(E-X)-r_M(E)\), \(X\subseteq E\).
- **URL checked via search:** https://www.math.ens.psl.eu/~benoist/refs/Oxley.pdf (p. 306); publisher chapter page https://academic.oup.com/book/34846/chapter-abstract/297842683.
- **Relevance:** identifies the linear flattening formula below with matroid connectivity.

### S5. Van den Nest, Dür, Vidal, Briegel — graph-state Schmidt-rank width
- **Citation:** M. Van den Nest, W. Dür, G. Vidal, H. J. Briegel, “Classical simulation versus universality in measurement-based quantum computation,” Phys. Rev. A **75**, 012337 (2007); arXiv:quant-ph/0608060v1.
- **URL:** https://arxiv.org/abs/quant-ph/0608060
- **Key statement (as reported on p. 3 of the paper; secondary verification by search snippet):** for a graph state with bipartition \(V=A\sqcup B\), the Schmidt rank across the cut is \(2^{\operatorname{rank}_{\mathbb F_2}(\Gamma_{AB})}\), where \(\Gamma_{AB}\) is the cross-cut block of the adjacency matrix. The paper develops Schmidt-rank width and tree-tensor-network descriptions.
- **Relevance:** special case of the linear-subspace flattening formula; graph-state language.

### S6. Linear flattening formula (derived here)
- **Statement:** Let \(C\le \mathbb F_2^{U}\oplus\mathbb F_2^{V}\) be a linear subspace of dimension \(k\), and let \(T_C=\sum_{x\in C}|x\rangle\) (unnormalized). Then
  \[
  \log_2 \operatorname{rank}\bigl(T_{C,U|V}\bigr)
  = \dim \operatorname{proj}_U C+\dim\operatorname{proj}_V C-k
  =\lambda_{M}(U),
  \]
  where \(M\) is the binary matroid represented by the columns of a generator matrix of \(C\) on the coordinate set \(U\sqcup V\).
- **Proof sketch:** put \(a=\dim\operatorname{proj}_U C\), \(b=\dim\operatorname{proj}_V C\), \(K=C\cap\mathbb F_2^U\) (\(k-b\)), \(L=C\cap\mathbb F_2^V\) (\(k-a\)). Then \(C/(K\oplus L)\) is the graph of an isomorphism between \(A/K\) and \(B/L\) (both dimension \(a+b-k\)). The 0/1 flattening matrix has one rank-one block per matched coset pair, hence rank \(2^{a+b-k}\). For a graph code \(C=\{(x,Fx)\}\), a generator matrix is \([\mathrm I\mid F]\); the column matroid rank of a leg set \(U\) is \(\dim\operatorname{proj}_U C\), so \(\log_2\) flattening rank \(=\lambda_M(U)\).
- **Fields:** support code over \(\mathbb F_2\); scalar amplitudes are complex (the matrix rank is over \(\mathbb C\)); do not conflate the two fields. The paper/claim only concerns the rank of the 0/1 flattening; for other amplitudes a phase/weighted version needs a separate argument.
- **Confidence:** high (elementary); primary source for the matroid interpretation (Oxley) and special graph-state case (Van den Nest et al.).

### S7. Entropy/rank and polymatroids
- **Standard fact:** for uniform independent \(X\in\mathbb F_2^m\) and \(Y=AX\) over \(\mathbb F_2\), \(H(Y)=\operatorname{rank}_{\mathbb F_2}(A)\) bits. For a subset of linear observations, the joint entropy is the rank of the corresponding row subset; this is a representable binary matroid. Grouping coordinates gives a polymatroid rank function.
- **Caveat:** general entropy functions are monotone and submodular but need not be matroid rank functions; exchange must be checked. Network-coding literature uses matroidal entropy functions and Ingleton inequalities for representable matroids (see S32/S33). No source read claims that entropy submodularity implies a matroid.

---

## C. OpenAI 2026 tensor geometry and matrix multiplication release

### S8. OpenAI — Euclidean geometry in the asymptotic spectrum of tensors
- **Citation:** OpenAI (with community contributions), “Euclidean geometry in the asymptotic spectrum of tensors,” OpenAI Math Release, November 24, 2026; community-revised December 10, 2026; 87 pp. in revised PDF.
- **URLs:**
  - https://github.com/openai/math/tree/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026
  - https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/
  - revised PDF: https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf
  - source: https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/main.tex (and `intro.tex`, `prices.tex`, `width.tex`, `hilbert.tex`, etc.)
- **Field / hypotheses:** Theorem 1.1: “Let \(k\) be any field and \(K\) any real Hilbert space.” Theorem 1.2: over every field, spectral flats of every positive finite dimension.
- **Theorem 1.1 (Euclidean prices), verbatim content:**
  1. a binary wire between \(u\) and \(v\) costs \(\|u-v\|\); more generally \(H(\Delta_S(q))=W(S)\log_2 q\) for every nonempty finite \(S\subset K\) and integer \(q\ge1\);
  2. for each finite \(S\subset K\) of positive diameter there is a spectral point \(F_S\) such that \(H(T;x)=W(S)\log_2 F_S(T)\) for every tensor placed in \(S\); compatibility means enlarging \(S\) leaves \(H(T;x)\) unchanged;
  3. for each nonzero \(T\), the price depends on \(x\) only through the labeled distances \(\|x_i-x_j\|\), and \(H(T;tx)=tH(T;x)\) for \(t\ge0\).
- **Mean width:** \(W(S)=\sqrt{2\pi}\,\mathbb E\max_{s\in S}\langle g,s\rangle\) for a standard Gaussian \(g\) in the finite-dimensional span of \(S\); for planar sites whose convex hull is a polygon it is half the perimeter; a segment has its length; a singleton has width 0.
- **Other numbered results read:** Theorem 1.2 (Existence of spectral flats); Theorem 3.1 (insertion/extension); Theorem 4.3 (nonpositive curvature); Theorem 5.3 (flat law: every compatible spectral system realizing wire distances on a whole Euclidean flat gives the same value for \(\Delta_S(q)\)); Proposition 5.2 (incremental/copying bound: appending a copy at \(z\) costs at most \((W(S\cup\{z\})-W(S))\log_2 q\)).
- **Triangle/diagonal construction (Section 5.1 proof of Prop. 5.2):** three identity wires of dimension \(n\) around a triangle supply a diagonal of size \(n^{2-o(1)}\) by retaining, at the three sites, coordinate pairs with \(j-i\in B\), \(k-j\in B\), \(k-i\in 2B\) for a 3-AP-free \(B\subseteq[\lfloor n/3\rfloor]\) of size \(n^{1-o(1)}\). This is the asymptotic-subrank construction matching the Euclidean price.
- **Proof strategy:** spectral flats of every dimension are constructed by contradiction (assume a largest flat dimension; cube exclusion; port graphs; tag-permutation gates; compression; diagonal argument). Theorem 1.1's existence of price on an arbitrary Hilbert space uses concentration on high-dimensional frames.
- **Corrections:** community revision December 10, 2026 added citations to Bryant–Tupper diversity theory and Jozefiak–Shepherd, and two unnumbered remarks; issue #99 closed December 17, 2026 (PR #100). No mathematical correction found. The revised page states: “Nobody has checked whether the Lean statements say what the paper claims.”
- **Independent expositions:** Baitian Li diaries (Dec 13 and Dec 16, 2026); lowrank.github.io seminar notes (Fall 2026); mathcommunity changelog; David Bryant slides.
- **Relevance / confidence:** high as a faithful report of the preprint; theorem validity not independently verified by this lane. The shared-label mean-width theorem is the key input for the Euclidean negative control.

### S9. OpenAI — The matrix multiplication exponent is nine fourths
- **Citation:** OpenAI, “The matrix multiplication exponent is nine fourths,” OpenAI Math Release, November 24, 2026.
- **URLs:** https://github.com/openai/math/tree/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026 ; source files `build/intro.tex`, `build/boundary.tex`, `build/motion.tex`, `build/sync.tex`, `build/contact.tex`, `build/values.tex` (as fetched); mathcommunity page https://mathcommunity.github.io/oai-math-revised/papers/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/ (no revision notes).
- **Main theorem (intro, labelled `thm:square`; referred to as Theorem 1.1 by the independent seminar exposition):** Over every field \(F\), the exponent of square matrix multiplication is \(\omega_F=9/4\). Model: formal arithmetic circuits; inputs independent variables; constants in \(F\); gates add, subtract, multiply, or divide by a nonzero rational function; outputs must agree as identities of rational functions, including over finite fields.
- **Upper/lower distinction (verbatim from intro):** “The \(9/4\) upper bound was established over \(\mathbb C\) by OpenAI [nine] and over every field by Amanov, van den Berg and Zuiddam [abvz], following Lü’s extension to arbitrary characteristic [lu]. We prove the matching lower bound.” For every \(n\ge2\), a circuit requires at least \(\lceil n^{9/4}/2\rceil\) multiplication or division gates. Upper bound gives \(O_{F,\varepsilon}(n^{9/4+\varepsilon})\) circuits for each \(\varepsilon>0\).
- **Corollaries:** geometric border rank of \(T_n\) (the \(n\times n\) matrix multiplication tensor) is at least \(n^{9/4}\); asymptotic rank of \(T_n\) over \(F\) equals \(n^{9/4}\); every formal arithmetic circuit has at least \(\lceil n^{9/4}/2\rceil\) nonscalar multiplication or division gates; exact bilinear algorithm at side \(n\) uses at least \(\lceil n^{9/4}\rceil\) products. Rectangular: border/asymptotic rank of \(T_{a,b,c}\) at least \(\max\{ab,bc,ca,(abc)^{3/4}\}\); \(1/2\le\alpha_F\le2/3\).
- **Proposition `prop:tripod` (Tripod principle), verbatim content:** Over an algebraically closed field, place three sites at pairwise distances \(a_i+a_j\) for \(i\ne j\), \(a_i\ge0\). Their common-label rate \(D(a)\) satisfies
  \[
  D(a)\ \ge\ D_*(a):=a_1+a_2+a_3-\bigl(a_1^{-1}+a_2^{-1}+a_3^{-1}\bigr)^{-1},
  \]
  with the reciprocal term zero when any \(a_i=0\). If three infinite rays in a spectral space form a metric tripod with origin \(O\) and prices are homogeneous under radial dilation, then placing site \(i\) at distance \(a_i\) on ray \(i\): if \(D(a)-D_*(a)\) vanishes at one positive triple, it vanishes at every positive triple; same if the defect tends to zero as one arm tends to infinity with the other two fixed positive.
- **Boundary / rank comparison (Section `sec:boundary`):** “three tips of a tripod with three unit arms”; each of the three matrix indices is shared by two tips at distance 2, so the product tensor has price \(6\log n\). A rank-\(r\) decomposition supplies that tensor from a label with \(r\) values shared by all three tips; if the rate is \(8/3\), its price is \((8/3)\log r\), and price monotonicity gives \(r\ge n^{9/4}\).
- **Contact (Section `sec:contact`):** “a homogeneous tripod with contact in either regime has \(D(1,1,1)=3-1/3=8/3\), the equal-arm value used in Section `sec:boundary`.”
- **Conditionality / proof architecture:** Theorem `thm:sync` assumes \(\omega_F<9/4\) and concludes synchronization (equal generic parameters for products) on an algebraically closed field; Theorem `thm:motion` says a nonconstant moving family satisfying disk comparisons forces exact rank at least \(n^{9/4}\) for each \(n\); the boundary/tripod argument then yields the contradiction. Thus the equality \(D(1,1,1)=8/3\) is produced inside the contradiction proof (from contact at infinity under \(\omega_F<9/4\)); after Theorem 1.1 it is an unconditional value in the constructed spectral space.
- **Corrections/status:** no community revision found; lower bound not independently verified in the sources searched. Upper bound independently exposited (S18–S22).
- **Relevance / confidence:** high for exact statements and normalization; the lower bound is a preprint claim, not an independently established theorem as of this snapshot.

### S10. OpenAI — An Upper Bound of 9/4 for the Matrix Multiplication Exponent (October 2, 2026)
- **URL:** https://github.com/openai/math/tree/main/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026
- **Status:** upper bound only over \(\mathbb C\); source of the \(9/4\) upper-bound claim; citation [nine] in the Nov 24 paper.
- **Independent expositions:** S18–S22.

### S11. OpenAI — Arithmetic tensor geometry (December 11, 2026)
- **Citation:** OpenAI, “Arithmetic tensor geometry,” OpenAI Math Release, December 11, 2026; family 382 (“Arithmetic tensor geometry, periods and transcendence”).
- **URLs:** https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026 ; community page https://mathcommunity.github.io/oai-math-revised/papers/Arithmetic-tensor-geometry-December-11-2026/
- **Abstract content:** place tensor factors at points of a plane; cost of a shared index is half the perimeter of the convex hull of its points times \(\log_2\) of the number of possible values; a wire between two points costs their distance; costs add under tensor product. Let \(Y\) be a product of shared indices of total cost \(w\). Approximate \(Y^{\otimes n}\) by a dyadic tensor that is a sum of subexponentially many images of wire products under local linear maps. Allow two errors: one tending to zero in relative Euclidean norm, one with entries divisible by \(2^q\) for integer \(q\ge1\). If the dyadic tensor has \(o(q)\) binary fractional places, some wire product costs at least \(nw-o(n)\). In particular, sharing \(n\) bits among the vertices of a unit equilateral triangle requires at least \(3n/2-o(n)\) bits of wire capacity in some summand.
- **Lean scope:** docs 382; no independent check found.
- **Relevance:** extends the Euclidean shared-label bound to simultaneous approximation errors; **not** used by the Boolean CA calibration (no such mixed approximation model). Marked conditional/out-of-scope.

### S12. OpenAI — Simultaneous adelic comparison and arithmetic tensor geometry (December 14, 2026)
- **Citation:** OpenAI, “Simultaneous adelic comparison and arithmetic tensor geometry,” OpenAI Math Release, December 14, 2026; family 385 (“Beal’s conjecture and powerful progressions”).
- **URLs:** https://github.com/openai/math/tree/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026 ; community page https://mathcommunity.github.io/oai-math-revised/papers/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/
- **Abstract content:** compares geometric and local values of nonzero tensors with algebraic integer entries and indices in the plane. “One geometric functional and one probability law per prime work for every tensor at every positive scale. The sum of the expected losses is bounded by the scale times the average logarithmic Frobenius norm at infinity.” Theorem 1.3 makes the comparison simultaneously for every nonzero tensor with algebraic integer entries and every positive scale. Limit of finite rings gives measurements on frequency intervals.
- **Lean scope:** docs 385; no independent check found.
- **Relevance:** out of scope for Boolean CA (no adelic/mixed approximation model); keep only as source-audit coverage.

### S13. OpenAI Lean formalization scope — `lean/docs/379.md`
- **URL:** https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md
- **Family 379:** “Euclidean tensor geometry and its applications to complexity and combinatorics,” seven manuscripts (Euclidean geometry; Paths, trees and grids; Hamiltonian cycle/permanent; finite Fourier transforms; integer multiplication on tapes; matrix multiplication nine fourths; sunflowers). The number 379 is a catalogue family number, not a theorem number.
- **Formalized Euclidean geometry (paraphrase of scope):** over every field, Lean constructs prices for tensors whose indices lie at sites in Euclidean space of any finite dimension; a bit shared by two sites costs their distance; on a finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices, Lean proves that a bit shared among a nonempty finite set of sites costs the normalized mean width of their convex hull (half the perimeter for three sites). The paper's extension to infinite-dimensional real Hilbert spaces remains unformalized.
- **Formalized matrix multiplication (paraphrase):** over every field \(F\), \(\omega_{\rm MM}=\omega(F;1,1,1)=9/4\); dual exponent \(\alpha(F)=1/2\); rectangular formula
  \[
  \omega(F;a,b,c)=x+y+\frac{\bigl[\max(0,(x+y)z-xy)\bigr]^2}{4xyz}
  \]
  for \(x\ge y\ge z>0\); Lean proves allowing division preserves the square exponent; in any circuit for matrix multiplication, total mult+div gates is at least half the tensor rank over the algebraic closure of \(F\). **Unformalized:** the paper's pointwise lower bound \(\lceil n^{9/4}/2\rceil\) on nonscalar mult/div gates at each side \(n\ge2\).
- **Other unformalized items noted:** explicit \(n^{\Omega((\log n)^{1/12})}\) grid lower bound; stronger Hamiltonian/permanent bound; etc.
- **Caveat:** mathcommunity page states “Nobody has checked whether the Lean statements say what the paper claims.” This lane did not run Lean.

### S14. OpenAI Lean formalization scope — `lean/docs/107.md`
- **URL:** https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md
- **Title:** “Exact square and rectangular matrix multiplication exponents over every field.”
- **Scope:** formalizes \(\omega(F;1,1,1)=9/4\), dual \(\alpha(F)=1/2\), and the rectangular formula; model is **division-free programs** counting additions, subtractions, multiplications and requiring formal polynomial identities even over finite fields. Lists Comparator statements for square, dual, rectangular exponents.
- **Caveat:** formalization is narrower than the paper's model (division allowed); paper's pointwise gate count unformalized.

### S15. OpenAI repository caveats and history
- **URLs:** https://github.com/openai/math/blob/main/README.md ; https://raw.githubusercontent.com/openai/math/main/history.md ; https://github.com/mathcommunity/oai-math-revised/issues/99
- **Content:** repo contains mathematical manuscripts/supporting artifacts “at different stages of verification”; “Not all have accompanying Lean formalizations”; “Some of the unformalized results could have issues.” Current catalogue: 756 manuscripts, 381 families; ~42% top-line results formalized. History entries: Nov 24, 2026 family 379 release; Dec 10, 2026 community revision of Euclidean paper; Dec 11, 2026 arithmetic tensor geometry; Dec 14, 2026 Beal/adelic; no correction to family 379 mathematics found.
- **Issue #99:** Bryant/Tupper complained of missing citations to diversity theory; closed Dec 17, 2026 after PR #100 added citations/remarks. Not a mathematical error.

---

## D. Independent expositions / status of the 9/4 claim

### S16. Wigderson–Zuiddam survey
- **Citation:** A. Wigderson, J. Zuiddam, “Asymptotic spectra: Theory, applications, and extensions,” Bulletin of the AMS, published online 2026-02-18, DOI 10.1090/bull/1880; PDF dated August 5, 2025.
- **URL:** https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_2025.pdf
- **Relevant statement (p. 58, as indexed):** Strassen's theorem gives asymptotic subrank \(\widetilde Q(MM_n)=n^2\), the maximum possible (local dimension \(n^2\)); for \(MM_2\), \(\widetilde Q=4\). This is subrank, not rank or \(\omega\).
- **Relevance:** independent exposition of Strassen theory and the subrank side of the irreversibility gap.

### S17. Christandl–Vrana–Zuiddam — Universal points
- **Citation:** M. Christandl, P. Vrana, J. Zuiddam, “Universal points in the asymptotic spectrum of tensors,” arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI 10.1090/jams/996.
- **URL:** https://arxiv.org/abs/1709.07851 ; HTML https://arxiv.org/html/1709.07851v3
- **Read statements:** Theorem 1.1 (Spectral theorem; citing Strassen [Str86,Str88]): for any semiring \(\mathcal X\subseteq\mathcal T\) there are a compact space \(\Delta\) and a semiring homomorphism \(\phi:\mathcal X\to C^+(\Delta)\) separating points such that \(a\lesssim b\) iff \(\phi(a)\le\phi(b)\). Proposition 1.6: \(\widetilde Q(a)=\min_{\xi\in\Delta}\phi(a)(\xi)\), \(\widetilde R(a)=\max_{\xi\in\Delta}\phi(a)(\xi)\) (citing Strassen 1988, Theorem 3.8). The quantum functionals \(F_\theta(t)=2^{E_\theta(t)}\), \(E_\theta(t)=\sup_{g_i}\sum_i\theta(i)H(\operatorname{Tr}_i(g_1,\dots,g_k)\cdot t)\), are universal spectral points over \(\mathbb C\) (Theorem 3.35); they characterize asymptotic slice rank for complex tensors.
- **Relevance:** authoritative modern statement of Strassen's spectral theorem and the quantum functionals; independent of OpenAI.

### S18. Amanov–van den Berg–Zuiddam — expository proof of \(\omega\le9/4\)
- **Citation:** Amanov, van den Berg, Zuiddam, “Multiplying matrices via polynomials: exposition and barriers,” arXiv:2610.30054v1 (21 Oct 2026).
- **URL:** https://arxiv.org/abs/2610.30054
- **Abstract claims:** exposition of OpenAI's proof over \(\mathbb C\); gives \(\omega_{\mathbb F}\le9/4\) over every field; rectangular bounds; operational barrier showing current degeneration ingredients cannot improve bounds. This is an **upper-bound** exposition, not a lower-bound verification.

### S19. Houxi Lü — characteristic-free separation step
- **Citation:** H. Lü, “Polynomial Separation of a Shared Tensor Leg and Matrix Multiplication in Arbitrary Characteristic,” arXiv:2610.18914v1 (12 Oct 2026).
- **URL:** https://arxiv.org/abs/2610.18914
- **Abstract claims:** improves shared-leg separation in Proposition 3.1 of OpenAI's October 2 preprint; works over every field with enough distinct elements; verifies remaining arguments independent of characteristic; over an algebraic closure gives \(\omega\le9/4\) in every characteristic. **Upper bound only.**

### S20. Rafael Pass — constructive elementary upper bound
- **Citation:** R. Pass, “Matrix Multiplication from Polynomial Packings: A Constructive and Elementary Proof of \(\omega\le9/4\),” arXiv:2610.28627v2 (30 Oct 2026).
- **URL:** https://arxiv.org/abs/2610.28627
- **Claims:** self-contained constructive proof \(\omega\le9/4\); explicit Strassen-style identity and block recursion; \(O(n^{9/4+\gamma})\) integer arithmetic operations. **Upper bound only.**

### S21. Mahmut Levent Doğan — tensor-value exposition
- **Citation:** M. L. Doğan, “Tensor value and the 9/4 bound for matrix multiplication,” arXiv:2611.09716v1 (6 Nov 2026).
- **URL:** https://arxiv.org/abs/2611.09716
- **Claims:** exposition of OpenAI's result \(\omega\le9/4\) over every field via a fractional symmetrized tensor value. **Upper bound only.**

### S22. Baitian Li — ECCC report and diaries
- **Citation:** B. Li, “Semidirect sums of tensors and the matrix multiplication exponent,” ECCC TR26-298 (Nov 3, 2026): https://eccc.weizmann.ac.il/report/2026/298/ ; diaries: https://www.cs.columbia.edu/~baitian/writing/asymptotic-spectrum/2026-12-13-diary-00.html and .../2026-12-16-diary-01.html
- **Content:** exposition of the upper bound \(\omega\le9/4\) (ECCC 298); diary 0 says the Euclidean geometry family yields, among other things, a proof that \(\omega\ge9/4\), and notes “establishing the Euclidean geometry alone is not enough to prove this lower bound; more nontrivial work is needed.” Diary 1 explains spectral points, flattening ranks, Strassen duality. **Does not independently verify the lower bound.**

### S23. lowrank.github.io seminar notes — independent technical exposition
- **URL:** https://lowrank.github.io/latent-seminar/2026-Fall/on-Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors
- **Relevant content (read):**
  - Euclidean flat: equilateral triangle side 2: three independent binary wires cost 6; common-label counterpart costs 3.
  - Tripod equality: “At equality in the companion paper's tripod bound, those prices are 6 and 8/3. The distances agree, but the two configurations extend into different spectral spaces.”
  - Prop. 8.1 of the MM companion gives \(D(a)\ge\sum a_i-(\sum a_i^{-1})^{-1}\); at unit arms \(8/3\); rigidity on a homogeneous spectral tripod propagates contact to unit arms; rectangular argument supplies contact in the proof by contradiction; ratio \(6/(8/3)=9/4\).
  - Triangle → GHZ extraction: Euclidean price gives rate 2; sharp via 3-AP-free construction (geometry manuscript §5.1). “In reverse, preparing the triangle from GHZ bits costs asymptotically [9/4] bits per triangle by the matrix multiplication rank result. The gap between the extraction rate and the preparation cost measures irreversibility in this conversion model.”
  - Lean scope summary: mean width chart theorem in CAT(0) with jointly convex diagonal prices; infinite-dimensional extension assigned to manuscript.
- **Status:** secondary independent exposition, not peer-reviewed; corroborates primary text. Used only where quoted primary text agrees.

---

## E. Tensor rank, border rank, graph tensors, irreversibility, network coding

### S24. Winograd 1971 — rank of 2×2 matrix multiplication
- **Citation:** S. Winograd, “On multiplication of 2 × 2 matrices,” Linear Algebra and its Applications **4**(4) (1971) 381–388; DOI 10.1016/0024-3795(71)90009-7.
- **URL:** https://www.sciencedirect.com/science/article/pii/0024379571900097 (metadata/search snippet; not full text).
- **Result:** multiplicative complexity/rank of \(2\times2\) matrix multiplication is exactly 7 (Strassen gives upper bound 7; Winograd proves lower bound). **Metadata-only** for this lane; classic result.

### S25. Landsberg — border rank of 2×2 matrix multiplication is seven
- **Citation:** J. M. Landsberg, “The border rank of the multiplication of two by two matrices is seven,” J. Amer. Math. Soc. **19**(2) (2006) 447–459; arXiv:math/0407224v3 (5 Apr 2006), comment “version published in JAMS plus expanded erratum.”
- **URL:** https://arxiv.org/abs/math/0407224
- **Result:** border rank \(\underline R(M_{\langle2,2,2\rangle})=7\) over \(\mathbb C\); not in sixth secant variety of Segre product of three \(\mathbf P^3\)'s. The arXiv v3 includes an expanded erratum; the main result stands (abstract states it).
- **Relevance:** exact vs border rank at t=1.

### S26. Zuiddam — border support rank of 2×2 matrix multiplication
- **Citation:** J. Zuiddam, “The border support rank of two-by-two matrix multiplication is seven,” Chicago J. Theoret. Comput. Sci. 2018, article 5, pp. 1–16; arXiv:1705.09652v1.
- **URL:** https://arxiv.org/abs/1705.09652
- **Result:** border support rank 7 over \(\mathbb C\); support rank 7 over any field; answers a Cohn–Umans question. Relevant to distinction of rank notions.

### S27. Christandl–Vrana–Zuiddam — asymptotic rank of graph tensors
- **Citation:** M. Christandl, P. Vrana, J. Zuiddam, “Asymptotic tensor rank of graph tensors: beyond matrix multiplication,” J. Comput. Complex. **28**:57 (2019); arXiv:1609.07476v2 (10 Sep 2019); DOI 10.1007/s00037-018-0172-8.
- **URL:** https://arxiv.org/abs/1609.07476
- **Abstract claims:** for complete graph on \(k\ge4\) vertices, exponent of asymptotic tensor rank per edge is at most 0.77, beating the matrix-multiplication bound ~0.79 (\(k=3\)); asks whether some \(k\) gives exponent below 2/3. Generalizes Strassen's asymptotic subrank of tight tensors and Coppersmith–Winograd's asymptotic rank. Applications in entanglement theory and communication complexity.
- **Relevance:** graph-tensor asymptotic rank antecedent; triangle is K_3 and corresponds to matrix multiplication.

### S28. Zhou — weighted graph tensor asymptotic rank (2026 preprint)
- **Citation:** H. Zhou, “Asymptotic Rank of Weighted Graph Tensors via Completely Positive Bounds,” arXiv:2610.34273v3 (11 Nov 2026), 82 pp., cs.CC; affiliation Tsinghua University (search metadata).
- **URL:** https://arxiv.org/abs/2610.34273
- **Abstract claims:** conic upper bound \(\operatorname{MaxCut}(W)\le\log_2\widetilde R_{\mathbb F}(\mathsf{WT}(Q))\le U_{\rm CP}^\Delta(W)\) with \(U_{\rm CP}^\Delta\) maximizing \(\sum_{i<j}W_{i,j}P_{i,j}\) over nonnegative symmetric zero-diagonal \(P\) with \(J-2P\) copositive and triangle constraints. For complete graph tensors \(\mathsf{GT}_2(K_n)\): \(\lfloor n^2/4\rfloor\le\log_2\widetilde R_{\mathbb F}(\mathsf{GT}_2(K_n))\le n^2/4\); edge exponent at most \(n/(2(n-1))\to1/2\); bounds coincide for even \(n\); answers Question 1.3.1 of CVZ. CP/SDP programs have value \(9/4\) on the unweighted triangle.
- **Caveat:** search summaries earlier titled this “Asymptotic Rank of Complete Graph Tensors”; the actual title is as above. Preprint; not peer reviewed. **Upper-bound/conic** result, not a lower bound.

### S29. Christandl–Vrana–Zuiddam — irreversibility barriers
- **Citation:** M. Christandl, P. Vrana, J. Zuiddam, “Barriers for fast matrix multiplication from irreversibility,” Theory of Computing **17**(2) (2021) 1–32; arXiv:1812.06952v4 (5 Mar 2022); DOI 10.4086/toc.2021.v017a002.
- **URL:** https://arxiv.org/abs/1812.06952
- **Abstract claims:** introduces irreversibility of a tensor; any approach using an irreversible tensor in an intermediate step cannot give \(\omega=2\); best achievable upper bound is at least twice the irreversibility; quantum functionals and Strassen support functionals lower-bound irreversibility; applies to Coppersmith–Winograd tensors and group-theoretic approach. **Relevance:** formalizes the asymptotic subrank/rank gap (irreversibility) that the triangle-vs-GHZ example exhibits.

### S30. Quantum max-flow/min-cut
- **Citation:** S. X. Cui, M. H. Freedman, O. Sattath, R. Stong, U. Vazirani, “Quantum Max-flow/Min-cut,” J. Math. Phys. **57**, 062206 (2016); arXiv:1508.04644v3; DOI 10.1063/1.4954231.
- **URL:** https://arxiv.org/abs/1508.04644
- **Read statements:** Theorem 1.1 (informal): QMF ≤ QMC; examples strict, examples equal. Theorem 3.8: if all edge capacities are powers of a common integer \(d\), QMF = QMC. Examples where equality fails (e.g. 2 and 3 mixed; QMF=7 < QMC=8). Theorem 5.2 relates MEE to QMC under common-power condition.
- **Relevance:** cut upper bounds are not generally tight for tensor networks; contrast with network coding.

### S31. Hastings — asymptotics of quantum max-flow/min-cut
- **Citation:** M. B. Hastings, “The Asymptotics of Quantum Max-Flow Min-Cut,” Comm. Math. Phys. (2016); arXiv:1603.03717v1; DOI 10.1007/s00220-016-2791-8.
- **URL:** https://arxiv.org/abs/1603.03717
- **Abstract claims:** QMF/QMC ratio converges to 1 as edge dimension \(N\to\infty\); estimates via moments of singular values; numeric study shows rank deficit depends on \(N\bmod4\).
- **Relevance:** asymptotic tightness of cut bounds in a random/tensor-network limit; not exact at finite dimensions.

### S32. Network coding
- **Citations:**
  - R. Ahlswede, N. Cai, S.-Y. R. Li, R. W. Yeung, “Network information flow,” IEEE Trans. Inform. Theory **46**(4) (2000) 1204–1216.
  - S.-Y. R. Li, R. W. Yeung, N. Cai, “Linear network coding,” IEEE Trans. Inform. Theory **49**(2) (2003) 371–381; DOI 10.1109/TIT.2002.807285.
  - R. Koetter, M. Médard, “An algebraic approach to network coding,” IEEE/ACM Trans. Networking **11**(5) (2003) 782–795.
- **URLs:** https://pdos.csail.mit.edu/archive/decouto/papers/ahlswede00.pdf ; https://pdos.csail.mit.edu/archive/decouto/papers/li03.pdf ; https://www.mit.edu/~medard/mpapers/aaatnetworkcoding.pdf
- **Claims read (abstract/search):** single-source multicast rate equals min cut; linear network coding achieves it; algebraic framework for linear codes. Ingleton inequality holds for representable matroids (and linear network codes), not for all entropy functions; matroidal entropy functions link matroid rank and network coding rate regions.
- **Relevance:** precedent where a cut/min-cut bound is exact (single-source multicast) under linear coding; contrast with general tensor networks (S30).

---

## F. Cellular automata, stabilizer dynamics, computational mechanics, observability

### S33. Martin, Odlyzko, Wolfram — algebraic properties of cellular automata
- **Citation:** O. Martin, A. M. Odlyzko, S. Wolfram, “Algebraic properties of cellular automata,” Comm. Math. Phys. **93** (1984) 219–258; DOI 10.1007/BF01223745.
- **URLs:** https://content.wolfram.com/sw-publications/2020/07/algebraic-properties-cellular-automata.pdf (too large to fetch: >20 MB); https://www-users.cse.umn.edu/~odlyzko/doc/arch/cellular.automata.pdf (fetch aborted).
- **Verified from search snippet (secondary):** additive cellular automata represented by polynomial \(A(x)=\sum a_i x^i\), update \(A_t(x)\equiv T(x)^t A_0(x)\pmod{x^N-1}\) over the alphabet field; Rule 90 uses \(T(x)=x+x^{-1}\); paper analyzes cycles, transients, reachability. A search snippet attributes a cycle-structure theorem to Theorem 4.3; **not verified from full text**. Mark theorem numbers unverified.
- **Relevance:** prior work for additive CA and Laurent-polynomial/Frobenius iteration; core classical input for the \(t=2^k\) factorization.

### S34. Israeli, Goldenfeld — coarse-graining of CA
- **Citation:** N. Israeli, N. Goldenfeld, “Coarse-graining of cellular automata, emergence, and the predictability of complex systems,” Phys. Rev. E **73**, 026203 (2006); arXiv:nlin/0508033v1 (24 Aug 2005); DOI 10.1103/PhysRevE.73.026203. Also “Computational irreducibility and the predictability of complex physical systems,” Phys. Rev. Lett. **92**, 074105 (2004) (metadata).
- **URL:** https://arxiv.org/abs/nlin/0508033 ; HTML read.
- **Exact conditions:** projection \(P\) from supercell alphabet to coarse alphabet; Eq. (1)/(2) commutativity: projecting after evolution equals evolving the coarse CA after projection; Eq. (3) \(f_B[P(x_1),P(x_2),P(x_3)]=P(f_{A^N}[x_1,x_2,x_3])\); Eq. (4) single-valuedness; Eq. (5) matrix form \(P\cdot A^N=B\cdot P_3\). Supercell size \(N\) and time scale \(T=N\). Only exact solutions required.
- **Results:** coarse-grained 240 of 256 elementary CA (supercells up to \(N\le4\)); 16 not coarse-grained: rules 30, 45, 106, 154 and symmetries; authors do not know if this is a computational limit. Rule 110 coarse-grained to a 63-color CA (only proven undecidable elementary CA). They also identify the eight additive rules 0, 60, 90, 102, 150, 170, 204, 240.
- **Relevance:** prior work on exact coarse-graining/replacement; exact homomorphism condition; not a boundary-transducer result.

### S35. Goles, Meunier, Rapaport, Theyssier — communication complexity and intrinsic universality
- **Citation:** E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier, “Communication complexity and intrinsic universality in cellular automata,” Theoret. Comput. Sci. **412**(1–2) (2011) 2–21; DOI 10.1016/j.tcs.2010.10.005; arXiv:0912.1777v4 (16 Sep 2010).
- **URL:** https://arxiv.org/abs/0912.1777 ; ar5iv HTML read.
- **Key statements:** meaning of intrinsic universality via uniform space-time rescaling (Definition 6). Corollary 2: if \(F\) is intrinsically universal, then its canonical problems Inv\(_F^u\), Pred\(_F\), Cycle\(_F^k\) have communication complexity \(\Omega(n)\) (maximal). Corollary 3: an intrinsically universal CA cannot be expansive, linear, or reversible. Concrete: Rule 218, Rule 94, Rule 33 are not intrinsically universal (Corollaries 4–5 and Section 6). Follow-up: R. Briceño, I. Rapaport, “Letting Alice and Bob choose which problem to solve: Implications to the study of cellular automata,” Theoret. Comput. Sci. **468** (2013) 1–11, DOI 10.1016/j.tcs.2012.11.011.
- **Relevance:** rules 90, 102, 170 are additive/linear, so excluded from intrinsic universality by Corollary 3; no universality claim should be attached to the calibration.

### S36. Merbis, Bakker — operator entanglement growth
- **Citation:** W. Merbis, C. C. Bakker, “Operator entanglement growth quantifies complexity of cellular automata,” ICCS 2024, LNCS **14832**, pp. 33–47, DOI 10.1007/978-3-031-63749-0_3; arXiv:2406.04895v1 (7 Jun 2024).
- **URL:** https://arxiv.org/abs/2406.04895 ; HTML read.
- **Definition:** transition matrix \(\hat{\mathcal T}\) on \(2^L\) configurations represented as MPO; open boundary conditions (boundary cells not updated); one-step MPO bond dimension ≤4; repeated contraction \(\hat{\mathcal T}^t\) alternates with SVD compression. Operator entanglement
  \[
  S_{L/2}(t)=-\sum_i s_i^2\log_2(s_i^2),
  \]
  across the middle bond; equivalently entanglement entropy of \(\hat\rho(t)=(\hat{\mathcal T}^t)^T\hat{\mathcal T}^t\) across half the cells. Maximal growth \(S(t)=2t\) when singular spectrum uniform and bond dimension grows as \(4^t\).
- **Results:** computed for all 88 unique ECA rules; halted when bond dimension \(D\sim1000\); four empirical growth types (constant/zero, constant finite, oscillating, growing/peak; further subtypes); numerical/empirical, no theorem; open boundaries. Rule classes used as complement to Wolfram classes.
- **Relevance:** a cut-based compressibility baseline for classic simulation; do not treat as a theorem or as a multipartite invariant. It is algebraically related to flattening ranks of the transition matrix.

### S37. Schlingemann, Vogts, Werner — Clifford quantum CA structure
- **Citation:** D.-M. Schlingemann, H. Vogts, R. F. Werner, “On the structure of Clifford quantum cellular automata,” J. Math. Phys. **49**, 112104 (2008); arXiv:0804.4447v1; DOI 10.1063/1.3005565. (Search initially suggested 2009; journal record is 2008.)
- **URL:** https://arxiv.org/abs/0804.4447
- **Abstract claims:** reversible QCA that are Clifford operations; induced by symplectic CA in phase space; characterization of local rules; 1D: every uniquely determined translationally invariant stabilizer state can be prepared from product state by one Clifford QCA step; all 1D CQCAs generated by elementary operations; periodic boundary correspondence.
- **Relevance:** stabilizer/Clifford dynamics antecedent; polynomial/symplectic representation.

### S38. Gütschow, Uphoff, Werner, Zimborás — Clifford QCA time asymptotics
- **Citation:** J. Gütschow, S. Uphoff, R. F. Werner, Z. Zimborás, “Time Asymptotics and Entanglement Generation of Clifford Quantum Cellular Automata,” J. Math. Phys. **51**, 015203 (2010); arXiv:0906.3195v2 (1 Feb 2010); DOI 10.1063/1.3278513.
- **URL:** https://arxiv.org/abs/0906.3195
- **Abstract claims:** CQCAs are simple QCA yet show complex asymptotics and can be a basic ingredient for universal quantum computation; distinguish periodic, fractal, and glider CQCAs; invariant states; convergence of stabilizer/quasifree states; analytic/numerical entanglement generation. **v2** published version, proof edits (Lemma 4.9) and typos.
- **Relevance:** prior work on stabilizer dynamics; periodic/fractal/glider classification; not a transducer-cost result.

### S39. Shalizi, Crutchfield — computational mechanics / causal states
- **Citation:** C. R. Shalizi, J. P. Crutchfield, “Computational Mechanics: Pattern and Prediction, Structure and Simplicity,” J. Stat. Phys. **104** (2001) 817–879; arXiv:cond-mat/9907176v2 (19 Jun 2000); DOI 10.1023/A:1010388907793. Also J. P. Crutchfield, K. Young, “Inferring statistical complexity,” Phys. Rev. Lett. **63**(2) (1989) 105–108.
- **URL:** https://arxiv.org/abs/cond-mat/9907176 ; HTML read.
- **Key statements:** causal states are equivalence classes of pasts with identical conditional distribution of futures; \(\epsilon\)-machine is the causal-state transition model; Theorem 1 (Causal States are Maximally Prescient): for all rivals \(\mathcal R\) and \(L\), \(H[S_{\to}^L|\mathcal R]\ge H[S_{\to}^L|\mathcal S]\); Theorem 2 (Minimal): \(C_\mu(\hat{\mathcal R})\ge C_\mu(\mathcal S)\) for all prescient rivals; Theorem 3 (Unique) if equality. Statistical complexity \(C_\mu\) is minimal memory.
- **Relevance:** theoretical foundation for exact minimal predictive state; deterministic finite-horizon analog is Myhill–Nerode/backward signatures. No source applies it to a boundary-port spacetime transducer.

### S40. Exact transducer minimization
- **Citation:** S. Mihov, K. U. Schulz, *Finite-State Techniques: Automata, Transducers and Bimachines*, Cambridge University Press, 2019, Chapter 5, §§5.4–5.5 (pp. 102–137); M. Mohri, “Finite-State Transducers in Language and Speech Processing,” Computational Linguistics **23**(2) (1997) 269–311.
- **URLs:** https://lml.bas.bg/~stoyan/finite-state-techniques.pdf ; https://aclanthology.org/J97-2003/
- **Result:** Myhill–Nerode-style equivalence for deterministic subsequential transducers: prefixes equivalent if same continuation domain and residual outputs equal up to fixed output prefixes; trimmed canonical transducer minimal iff no distinct equivalent states. Weighted/subsequential minimization via weight pushing + ordinary automaton minimization.
- **Relevance:** exact minimal-state baseline for transducers; supports the finite-horizon causal quotient; not tensor-specific.

### S41. Plénet, El Yacoubi, Raïevsky, Lefèvre — CA observability
- **Citation:** T. Plénet, S. El Yacoubi, C. Raïevsky, L. Lefèvre, “Observability and reconstructibility of bounded cellular automata,” International Journal of Systems Science **53**(14) (2022) 2901–2917; DOI 10.1080/00207721.2022.2064556.
- **URL:** https://www.tandfonline.com/doi/abs/10.1080/00207721.2022.2064556 (page returned HTTP 403; metadata from search).
- **Claims (metadata):** criteria for observability and reconstructibility in linear, affine, and nonlinear CA, including fixed or mobile sensors.
- **Relevance:** prior work for sensor placement/observability baseline; no tensor-price connection.

### S42. Spacetime duality (context)
- **Citation:** K. Klobas, T. Prosen, “Space-like dynamics in a reversible cellular automaton,” SciPost Phys. Core **2**, 010 (2020); arXiv:2004.01671. G. Theyssier, AUTOMATA 2011 talk on selfsimilarity/spacetime symmetries.
- **URLs:** https://arxiv.org/abs/2004.01671 ; https://theyssier.perso.math.cnrs.fr/data/automata11_talk.pdf
- **Relevance:** spacetime duality as context; not used as evidence for the calibration.

---

## G. Rejected / deprioritized / flagged

- **Search-result summaries / MathWorld / blog aggregators** — discovery aids only; not used as evidence. In particular, a search summary titled arXiv:2610.34273 “Asymptotic Rank of Complete Graph Tensors”; the actual title is “Asymptotic Rank of Weighted Graph Tensors via Completely Positive Bounds” (flagged).
- **quantumresearch.center education pages** — not primary; no clear authorship/review; used only as a lead for the GHZ/triangle irreversibility explanation; primary sources S16, S17, S29, S8 used instead.
- **OpenAI Arithmetic tensor geometry / Simultaneous adelic comparison** — deprioritized for Boolean CA: no mixed approximation/adelic model arises; recorded for coverage and marked conditional.
- **Martin–Odlyzko–Wolfram full text** — inaccessible at this snapshot (PDF >20 MB or aborted); theorem numbers unverified; bibliographic details only.
- **Joint Services / Taylor & Francis page** — HTTP 403; CA observability citation only.
- **Mathcommunity community revisions** — used for attribution/correction status only; not treated as mathematical verification.

---

## H. Items that would change confidence if independently verified

1. Independent proof check of OpenAI Theorem 1.1 (Euclidean prices) and Theorem 1.2 (spectral flats).
2. Independent proof check of OpenAI Nov 24 lower bound \(\omega\ge9/4\) (and the tripod/contact construction). The upper bound is independently exposited; the lower bound is the decision-critical unverified claim.
3. Human audit of Lean `lean/docs/379.md` and `107.md` statements versus the papers (mathcommunity explicitly says not done).
4. Test of all six ungrouped-leg cut profiles for Rule 90 vs Rule 102; and all bipartite cuts of the 6t legs at t>1.
5. Whether \(g\) is determined by the labeled coordinate matroid of the stabilizer generator matrix or by the row matroid of \([\mathrm I;F]\).
6. A causal/prediction/simulation/observation/control benchmark where the multipartite invariant beats MPO bond dimension, causal-state quotient, or observability rank.
7. Full-text verification of Martin–Odlyzko–Wolfram theorem numbers and of Oxley's exact edition/pagination.

---

## I. Source-to-claim map (quick index)

| Claim in findings | Sources |
|---|---|
| BFG \(g\) formula | S1 (Thm 3, Eq. 12–13) |
| BFG tripartite normal form | S1 (Thm 5) |
| \(e=(s_i+s_j-s_k-g)/2\) rewrite | S1 + derivation |
| Looi–Griffiths normal form | S2 (Thm 7); S3 extension |
| Four-party obstruction | S1 §VIII Lemma 3 |
| Linear flattening = connectivity | S4 Def 8.1.1; S5; S6 derivation |
| Euclidean prices Theorem 1.1/1.2 | S8 |
| Flat law / mean width | S8 (Thm 5.3, Prop 5.2) |
| Euclidean negative control | S8 + derivation |
| Tripod principle \(D_*\), 8/3 | S9 (`prop:tripod`, `sec:boundary`, `sec:contact`), S23 |
| \(\omega=9/4\) claim and status | S9, S10, S18–S22 |
| Exact/border/asymptotic ranks | S24–S26, S27–S29, S16 |
| Triangle/GHZ irreversibility | S8 §5.1; S16; S29; S23 |
| Merbis–Bakker OE | S36 |
| Goles et al. universality test | S35 |
| Israeli–Goldenfeld coarse-graining | S34 |
| Causal states | S39; S40 |
| CA observability | S41 |
| QMF/QMC | S30, S31 |
| Graph-tensor asymptotic rank | S27, S28 |
| Network coding | S32 |
| Additive CA Laurent polynomials | S33 |
| Clifford QCA | S37, S38 |
| Lean scope | S13, S14, S15 |
| Corrections/versions | S1, S2, S8, S9, S15, S25 |
