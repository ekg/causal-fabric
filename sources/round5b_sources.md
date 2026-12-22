# Lane 10 — Round 5B structured source ledger

Round-5B targeted primary-source audit for the secondary nodes: compact predictors/feature summaries; port-partition/treewidth optimization; approximate minimization/lumping/rate-distortion; robust/adaptive environment identification; communication/branching-program/OBDD/streaming lower bounds; causal states/statistical complexity/stochastic bisimulation; program-library/caching economics; grammar inference/RePair/SLP/compressed query; and incompressibility/hardness of minimal grammar/DAG representation.

Narrative: `sources/round5b_findings.md`; claim rows: `sources/round5b_claims.tsv`.

Labels:
- **Read primary** — PDF/HTML/abstract page inspected in this lane.
- **Abstract/metadata** — abstract or bibliographic record read; theorem numbering not verified.
- **Reported** — statement accepted from an inspected source that explicitly cites the original.
- **Secondary** — lecture notes, survey, or textbook exposition, not the primary paper.
- **Researcher inference** — derivation/audit judgement by this lane.
- **Formalization scope** — Lean/Isabelle/CSLib coverage found. “None found” is a search result, not a proof of non-existence.

Searches run this lane: Grammar/RePair/SLP/2D SLP; treewidth/k-cut/bisection; lumping/probabilistic automata/HMM; causal states; communication complexity/OBDD/branching programs; rate-distortion/bisimulation metrics; adaptive vs non-adaptive; caching/facility location/decision trees; incompressibility/random DFAs; tensor-network contraction. Two `source_check` calls (Charikar hardness; Paz/Tzeng + treewidth) returned **unclear (confidence 0.30)** because automated semantic-support assessment was unavailable; returned passages were manually checked against the primary texts read here (recorded as a validation-tool limitation).

---

## Version and correction-status summary (compact)

| ID | Source | Version/identifier read | Reading depth | Corrections/caveats |
|---|---|---|---|---|
| R5B-S1 | Charikar et al. 2005, smallest grammar | IEEE Trans. Inf. Theory 51(7):2554–2576, DOI 10.1109/TIT.2005.850116; UCLA PDF | Read primary | Theorem 1 & 2, Thms 10–13, Lemma 1; displayed formulas for Thms 12/13 and Lemma 1 lost in text extraction; use abstract/analysis. |
| R5B-S2 | Hucke, Lohrey & Reh 2016/2019 | SPIRE 2016 pp. 35–49, DOI 10.1007/978-3-319-46049-9_4; arXiv:1908.06428v1 | Abstract/metadata | LZ78 Θ((n/log n)^(2/3)), BISECTION Θ(sqrt(n/log n)); RePair improved to Ω(log n/log log n). |
| R5B-S3 | Storer & Szymanski 1982 | J. ACM 29(4):928–951 | Reported (via R5B-S1) | Macro schemes; many variants NP-hard; not the same formulation as modern smallest SLP. |
| R5B-S4 | Bille et al. 2015, random access SLP | SIAM J. Comput. 44(3):513–539, DOI 10.1137/130936889; DTU PDF | Read primary | Thms 1.1–1.3 verified; DAG-vs-SLP line-tree separation on p.515. |
| R5B-S5 | Carfagna et al. 2024, 2D repetitiveness | SPIRE 2024 postprint; DOI 10.1007/978-3-031-72200-4_5; journal TCS 2025 DOI 10.1007/s00224-025-10244-9 | Read primary (postprint) | Def. 4; Props 3–9. 2D SLP NP-complete; δ/γ vs g incomparable. |
| R5B-S6 | Wolpert? no — Wolfram 2019 CA compression study | wpmedia.wolfram.com/sites/13/2019/03/19-1-1.pdf | Abstract/snippet only | Title/authors not fully recovered; empirical LZ rule-30 discussion; not used for any theorem. |
| R5B-S7 | Arnborg, Corneil & Proskurowski 1987 | SIAM J. Alg. Disc. Meth. 8(2):277–284, DOI 10.1137/0608024 | Abstract/metadata (scan has no text layer) | NP-complete when k is part of input; O(n^{k+2}) fixed k. A search summary saying “for each fixed k>=2” is WRONG. |
| R5B-S8 | Bodlaender 1996 | SIAM J. Comput. 25(6):1305–1317, DOI 10.1137/S0097539793251219; STOC 1993 | Abstract/metadata | Linear time for each fixed k (constant depends on k). |
| R5B-S9 | Bonnet 2024/2025, treewidth inapproximability | arXiv:2406.11628v2 (23 Jun 2025); STOC 2025 reported | Read primary PDF + arXiv metadata | Thms 1–3 read; arXiv v2 abstract gives 2^{Ω(n/log^c n)} while fetched PDF Theorem 3 says 2^{n^{1-o(1)}} — version discrepancy recorded. |
| R5B-S10 | Goldschmidt & Hochbaum, k-cut | Math. Oper. Res. 19(1):24–37 (1994); metadata via search | Abstract/metadata | Poly for fixed k; NP-hard when k part of input. Theorem numbering not inspected. |
| R5B-S11 | Garey–Johnson ND17; Garey–Johnson–Stockmeyer 1976 | Garey & Johnson 1979; TCS 1(3):237–267 | Standard/reported | Minimum bisection NP-complete (ND17). |
| R5B-S12 | Markov & Shi 2008 | SIAM J. Comput. 38(3):963–981, DOI 10.1137/050644756; arXiv:quant-ph/0511069v7 | Read primary | Def. 4.1; Prop. 4.2 cc(G)=tw(G*); explicitly says NP-hardness for line graphs G* unknown (2009). |
| R5B-S13 | Kemeny & Snell 1976 | Finite Markov Chains, Ch. 6 §6.3, Def. 6.3.1, Thm 6.3.2 | Primary (Round 3) | Strong/ordinary lumpability partition condition. |
| R5B-S14 | Derisavi, Hermanns & Sanders 2003 | Inf. Process. Lett. 87(6):309–315, DOI 10.1016/S0020-0190(03)00343-0; UIUC preprint | Read primary | Thm 1 O(m log^2 n) balanced BST; Thm 3 O(m log n) splay; abstract: coarsest ordinary lumping O(m log n). |
| R5B-S15 | Larsen & Skou 1991 | Inf. Comput. 94(1):1–28, DOI 10.1016/0890-5401(91)90030-6 | Abstract/metadata | Probabilistic bisimilarity = ultimate testing preorder; tests distinguish non-bisimilar with prob -> 1. |
| R5B-S16 | Kiefer & Wachter 2014 | arXiv:1404.6673v2 (1 May 2014); ICALP 2014 full version | Read primary | Thm 2, Thm 4 (explicit error bound), Thm 5 NP-hard, Thm 11 PSPACE; Thm 7 = Prop 8; Sec. 5 notes WA randomized NC, DFA NL-complete, NFA PSPACE-complete. |
| R5B-S17 | Tzeng 1992 | SIAM J. Comput. 21(2):216–227, DOI 10.1137/0221017 | Abstract/metadata | PA equivalence O((n1+n2)^4). |
| R5B-S18 | Paz 1971; Blondel & Canterini 2003 | Paz, Introduction to Probabilistic Automata (Academic Press); Bollig–Zeitoun notes p.18; Blondel–Canterini paper | Reported/secondary | Cutpoint emptiness undecidable (Paz Thm 3.12 reported; original proof Nasu–Honda per MFCS 2025.86 note). NOT equivalence. |
| R5B-S19 | Shannon 1959 | IRE Nat. Conv. Rec. 7(4):142–163; gwern PDF | Read page | R(D)=min I(X;Xhat) s.t. E d<=D. |
| R5B-S20 | Gray 1971 | IEEE Trans. Inf. Theory 17(2):127–134 | Abstract/metadata | Lower bound on R(D) for finite-state finite-alphabet Markov sources; tight on [0,D_c] under sufficient conditions. |
| R5B-S21 | Blahut 1972 (and Arimoto 1972) | IEEE Trans. Inf. Theory 18(4):460–473, DOI 10.1109/TIT.1972.1054855 | First page + search | Iterative Blahut–Arimoto algorithm for R(D). |
| R5B-S22 | Ferns, Panangaden & Precup 2004; 2011 | UAI 2004/AAAI04-124; SIAM J. Comput. 40(6) DOI 10.1137/10080484X; UCSC-SOE-08-16 | Abstract/metadata | Bisimulation metric fixed point; zero-distance equivalence O(n^4) (report). |
| R5B-S23 | Michaliszyn & Otop MFCS 2025 | LIPIcs 345, MFCS 2025.77 | Round 4 reported | DFA minimization modulo edit distance; relaxed equality complexity (PSPACE/Σ2P per Round 4); not exact contextual minimization. |
| R5B-S24 | Hyafil & Rivest 1976 | Inf. Process. Lett. 5(1):15–17, DOI 10.1016/0020-0190(76)90095-8 | Abstract/metadata | Optimal binary decision tree NP-complete. |
| R5B-S25 | Angluin 1987 (L*) | Inf. Comput. 75(2):87–106, DOI 10.1016/0890-5401(87)90052-6 | Abstract/metadata | Polynomial in min DFA size and max counterexample length with membership + equivalence queries. |
| R5B-S26 | Gold 1978 | Inf. Control 37(3):302–320, DOI 10.1016/S0019-9958(78)90562-4 | Abstract/metadata | Minimum consistent DFA (<= n states) from finite data NP-complete. |
| R5B-S27 | Angluin 1978 | Inf. Control 39(3):337–350, DOI 10.1016/S0019-9958(78)90683-6 | Abstract/metadata | Minimum inference of regular sets/expressions; exact theorem statement not extracted. |
| R5B-S28 | Lee & Yannakakis 1996 | Proc. IEEE 84(8):1090–1123 | Search snippet | Preset distinguishing sequence existence PSPACE-complete even binary alphabets. |
| R5B-S29 | Goemans & Vondrák 2006 | LATIN 2006, LNCS 3887, pp. 532–543; Stanford PDF | Read primary | Lemma 1 (gap >= 0.45 ln d), Thm 1 (LP bound), Thm 2 (NONADAPT <= 12 ln d ADAPT), Lemma 3 (gap >= d/2), Cor. 1 (greedy <= d ADAPT), Thm 3 (NONADAPT <= d^2 ADAPT). |
| R5B-S30 | Golovin & Krause 2011 | JAIR 42:427–486; arXiv:1003.3967 | Abstract/metadata | Adaptive monotone submodular greedy guarantee; adaptive submodularity. |
| R5B-S31 | Wald 1950; Savage 1951 | Standard decision theory monographs | Standard (not re-read) | Minimax and minimax-regret; used only as framing. |
| R5B-S32 | Mehlhorn & Schmidt 1982 | STOC 1982, pp. 330–337 | Reported (KLMY survey p.7) | D(f) >= log2 rank(M_f). |
| R5B-S33 | Lovász & Saks 1988 | FOCS 1988 | Standard/reported | Log-rank conjecture; no exact equality known. |
| R5B-S34 | Wegener 2000; ECCC TR10-030 | Branching Programs and Binary Decision Diagrams (SIAM); ECCC report | Secondary | OBDD width at a cut >= distinct residual functions; width w gives one-way protocol log2 w bits. |
| R5B-S35 | Barrington 1986/1989 | STOC 1986; JCSS 38(1):150–164 | Standard | Width-5 polynomial-size branching programs = NC1. |
| R5B-S36 | Columbia streaming notes; CSLib Streaming.Communication | Lecture notes; CSLib docs | Secondary/docs | One-pass s-bit streaming -> one-way protocol s bits; ceil(log2 k) for k-state DFA. |
| R5B-S37 | Fliess 1974; Carlyle & Paz 1971; Berstel & Reutenauer 2010 | J. Math. Pures Appl. 53:197–222; JCSS 5(1):26–40; CUP book Ch. II | Abstract/textbook + CSLib docs | Hankel rank = minimal linear-representation dimension. Book theorem numbering inconsistent across editions (reported Thm II.2.1 vs Theorem 1.6). |
| R5B-S38 | Berend & Kontorovich 2013 | arXiv:1307.0720v1; journal version reported in TCS | Abstract/metadata | Random n-state k-symbol DFA minimal size = α_k n + O(sqrt n log n) w.h.p. |
| R5B-S39 | CSLib Hankel (formalization) | Cslib.Automata.Weighted pages | Docs read | `Rep.cRank_hankel_le`, `hankelRank_le`, `Series.exists_minimal_rep`, `hankelRank_eq_finrank_hankelRowSpace`. |
| R5B-S40 | CSLib Incompressibility (formalization) | Cslib.Kolmogorov pages | Docs read | Counting bound for description methods; `encard_setOf_ecomplexity_lt`, etc. |
| R5B-S41 | Shalizi & Crutchfield 2001 | J. Stat. Phys. 104(3/4):817–879, DOI 10.1023/A:1010388907793; arXiv:cond-mat/9907176v2 | Read primary | Defs 4,5,11,12; Thm 1; Cor 1; Lemma 7; Thm 2; Remark 3; Thm 3; Thm 4; Fig. 4. |
| R5B-S42 | Crutchfield & Young 1989 | PRL 63:105–108, DOI 10.1103/PhysRevLett.63.105 | Round 3 | Original statistical complexity paper. |
| R5B-S43 | Jaeger 2000 (OOMs) | Neural Computation 12(6):1371–1398 | Report/metadata | Minimal OOM dimension = Hankel rank. |
| R5B-S44 | James & Singh? (nonlinear PSR) | NIPS 2003 "A Nonlinear Predictive State Representation" | Search summary only | Nonlinear PSRs can be exponentially smaller in specific systems; authors not verified here. |
| R5B-S45 | Belady 1966 | IBM Syst. J. 5(2):78–101 | Standard | MIN optimal offline replacement. |
| R5B-S46 | Sleator & Tarjan 1985 | CACM 28(2):202–208 | Standard | LRU/FIFO k-competitive; paging. |
| R5B-S47 | Folwarczný & Sgall 2015 | arXiv:1506.07905v1; MAPSP 2015 extended abstract | Abstract/metadata | General caching strongly NP-hard even page sizes {1,2,3}, fault and bit models. |
| R5B-S48 | Li 2013 | Inf. Comput. 222:45–58, DOI 10.1016/j.ic.2012.01.007 | Abstract/metadata | Metric UFL NP-hard; 1.488 approximation. |
| R5B-S49 | Feige 1998 | J. ACM 45(4):634–652 | Standard | Set cover (1-eps) ln n inapproximability. |
| R5B-S50 | Khuller, Moss & Naor 1999 | Inf. Process. Lett. 70(1):39–45 | Standard | Budgeted maximum coverage NP-hard. |
| R5B-S51 | Karp 1972; Ibarra & Kim 1975 | Standard | Standard | Knapsack weak NP-hard, FPTAS. |
| R5B-S52 | Arnborg et al. / Bonnet / Markov–Shi etc. | see above | — | No prior CA program-library or CA grammar-size distribution found. |

---

## A. Compact predictors / feature summaries

### R5B-S37. Fliess (1974), Carlyle–Paz (1971), Berstel–Reutenauer (2010)
- **Citations:** M. Fliess, “Matrices de Hankel,” *J. Mathématiques Pures et Appliquées* 53:197–222 (1974). J. W. Carlyle and A. Paz, “Realizations by stochastic finite automata,” *J. Comput. Syst. Sci.* 5(1):26–40 (1971). J. Berstel and C. Reutenauer, *Noncommutative Rational Series with Applications*, CUP (2010), Ch. II.
- **Statement (read via CSLib docs + search):** For a series \(f:\Sigma^*\to K\), Hankel matrix \(H_f(u,v)=f(uv)\). \(f\) has a finite-dimensional linear representation iff \(\operatorname{rank} H_f<\infty\), and the minimal representation dimension equals \(\operatorname{rank} H_f\).
- **Hypotheses:** field \(K\); linear (weighted) representations; not deterministic automata.
- **Caveat:** book theorem numbering is unstable across editions (reported as Theorem II.2.1 in one and Theorem 1.6 in the online edition); mathematical statement is not in doubt (formalized in CSLib, R5B-S39).
- **Relevance:** the exact predictor for minimal linear/weighted dimension is Hankel rank; it is not the minimal DFA state count.

### R5B-S39. CSLib weighted-automata Hankel formalization
- **Docs read:** https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html
- **Theorems:** `Cslib.Automata.Weighted.Rep.cRank_hankel_le`, `Rep.hankelRank_le` (lower bound); `Series.hankelRank_eq_finrank_hankelRowSpace`; `Series.exists_minimal_rep` (minimal representation with exact state count `f.hankelRank`); `Series.hankelRank_ne_top_iff_exists_rep`.
- **Formalization scope:** Fliess's theorem over any field \(K\), with exact state count; suffix series in row space. No formalized contextual predictor.

### R5B-S32. Mehlhorn & Schmidt (1982)
- **Citation:** K. Mehlhorn and E. M. Schmidt, “Las Vegas is better than determinism in VLSI and distributed computing,” STOC 1982, pp. 330–337.
- **Statement (reported in KLMY survey p.7):** deterministic communication complexity \(D^{cc}(f)\ge \log_2 \operatorname{rank}_{\mathbb R}(M_f)\).
- **Relevance:** log-rank lower bound; connected to DFA-state count only through \(\operatorname{rank}(M_f)\le k\).

### R5B-S34. OBDD width vs communication (Wegener 2000; ECCC TR10-030)
- **Statement (secondary):** For a fixed variable order and cut \((X,Y)\), the OBDD width at that cut is at least the number of distinct residual functions of \(Y\) (the distinct-row count of the communication matrix). A width-\(w\) OBDD yields a one-way deterministic protocol with \(\lceil\log_2 w\rceil\) bits; hence \(w\ge 2^{CC^{\to}}\) (up to conventions). Total OBDD size is the sum of layer widths.
- **Caveats:** split must align with the variable order; for unrestricted OBDD lower bounds the communication bound must hold at every order/cut.

### R5B-S38. Berend & Kontorovich (2013)
- **Citation:** D. Berend and A. Kontorovich, “The state complexity of random DFAs,” arXiv:1307.0720v1 (2 Jul 2013); journal version reported in *Theoret. Comput. Sci.*
- **Statement (abstract):** For a uniformly random \(n\)-state DFA over a \(k\)-symbol alphabet, the state complexity (minimal equivalent DFA size) is \(\alpha_k n+O(\sqrt n\log n)\) w.h.p. for an explicit constant \(\alpha_k\).
- **Relevance:** typicality/phase result: random DFAs are not w.h.p. minimal, but are linearly incompressible up to constant α_k. Not a cheap predictor for a given machine.

### R5B-S36. Streaming–communication reduction and DFA memory
- **Sources:** Columbia CSTheory2025 streaming notes (Round 4 R4-S29); CSLib `CslibFrontier/Computability/Streaming/Communication.html` (docs page exists).
- **Statement (standard):** a one-pass \(s\)-bit streaming algorithm gives a one-way protocol with about \(s\) bits (Alice runs on prefix and sends memory; Bob resumes). For a \(k\)-state minimal DFA, exact one-pass recognition needs \(\Theta(\log k)\) bits (upper by running DFA; lower by separating \(k\) Myhill–Nerode classes).
- **Relevance:** for the prefix/suffix language-evaluation problem, one-way deterministic CC is exactly \(\lceil\log_2 k\rceil\) (researcher inference: distinct rows = distinct residuals).

### R5B-S41. Shalizi & Crutchfield (2001) — causal-state summary
- See Section F below; used here only for "causal-state summaries" as a predictive statistic. Statistical complexity \(C_\mu=H[S]\) is not a predictor of \(C_{\mathrm{arb}}\) or \(C_{\mathrm{quot}}\).

---

## B. Port-partition / treewidth optimization

### R5B-S7. Arnborg, Corneil & Proskurowski (1987)
- **Citation:** S. Arnborg, D. G. Corneil and A. Proskurowski, “Complexity of finding embeddings in a k-tree,” *SIAM J. Algebraic Discrete Methods* 8(2):277–284 (1987), DOI 10.1137/0608024.
- **Read:** SIAM abstract/metadata; author PDF is image-only (no text layer). Statement also corroborated by Wikipedia/Bodlaender.
- **Statement:** Given \(G\) and \(k\), deciding whether \(G\) is a partial \(k\)-tree (equiv. \(\operatorname{tw}(G)\le k\)) is NP-complete when \(k\) is part of the input. For fixed \(k\), the paper gives an \(O(n^{k+2})\) recognition algorithm.
- **Correction:** a search-engine summary said “NP-complete for each fixed k>=2”; that contradicts Bodlaender 1996 (R5B-S8) and the SIAM abstract. Correct: NP-complete only with k in the input.
- **Relevance:** exact port-partition/treewidth optimization is NP-hard; fixed-width is FPT with a linear-time (huge-constant) algorithm.

### R5B-S8. Bodlaender (1996)
- **Citation:** H. L. Bodlaender, “A linear-time algorithm for finding tree-decompositions of small treewidth,” *SIAM J. Comput.* 25(6):1305–1317 (1996), DOI 10.1137/S0097539793251219; STOC 1993.
- **Statement (abstract):** for every fixed \(k\), linear-time algorithm deciding \(\operatorname{tw}(G)\le k\) and constructing a width-\(k\) decomposition; constant depends on \(k\).

### R5B-S9. Bonnet (2024/2025)
- **Citation:** É. Bonnet, “Treewidth inapproximability and tight ETH lower bound,” arXiv:2406.11628v2 (23 Jun 2025); STOC 2025 (as reported).
- **Read:** author PDF (10 pp.) + arXiv metadata.
- **Theorems read:** Theorem 1: 1.00005-approximating treewidth is NP-hard. Theorem 2: unless ETH fails, exact treewidth requires \(2^{\Omega(n)}\) time. Theorem 3 (PDF): unless ETH fails, some \(\delta>1\) has \(\delta\)-approximation requiring \(2^{n^{1-o(1)}}\) time. Definition of tree-decomposition/treewidth on pp. 2–3; lemmas 4–7 in reduction.
- **Version discrepancy:** arXiv v2 abstract states the Theorem 3 time lower bound as \(2^{\Omega(n/\log^c n)}\) for some constant \(c>0\), whereas the fetched PDF says \(2^{n^{1-o(1)}}\). Recorded; check the camera-ready before quoting.
- **Caveat:** the paper body (p.1) notes that prior to it, no constant-factor inapproximability under P≠NP was known; it cites the best polynomial approx as \(O(\sqrt{\log\mathrm{OPT}})\).

### R5B-S10. Goldschmidt & Hochbaum (1994)
- **Citation:** O. Goldschmidt and D. S. Hochbaum, “A polynomial algorithm for the k-cut problem for fixed k,” *Math. Oper. Res.* 19(1):24–37 (1994); FOCS 1988. Metadata via search (not full-text).
- **Statement (reported):** minimum \(k\)-cut is polynomial-time solvable for fixed \(k\), NP-hard when \(k\) is part of the input; balanced partitioning variants are NP-hard even for fixed \(k\).

### R5B-S11. Minimum bisection
- **Citation:** Garey & Johnson, *Computers and Intractability* (1979), problem ND17; Garey, Johnson & Stockmeyer, “Some simplified NP-complete graph problems,” *Theoret. Comput. Sci.* 1(3):237–267 (1976).
- **Statement (standard/reported):** Minimum Bisection is NP-complete.

### R5B-S12. Markov & Shi (2008) — tensor-network contraction complexity
- **Citation:** I. L. Markov and Y. Shi, “Simulating quantum computation by contracting tensor networks,” *SIAM J. Comput.* 38(3):963–981 (2008), DOI 10.1137/050644756; arXiv:quant-ph/0511069v7 (12 Jul 2009).
- **Read:** primary PDF.
- **Definitions:** Def. 4.1 contraction ordering, complexity = maximum degree of merged vertex; contraction complexity \(cc(G)\).
- **Results:** Proposition 4.2: \(cc(G)=\operatorname{tw}(G^*)\) where \(G^*\) is the line graph; polynomial-time construction of a contraction order from a tree decomposition. Theorem 4.3 (Robertson–Seymour): deterministic \(O(\operatorname{tw})\) tree decomposition in \(|V|^{O(1)}\exp[O(\operatorname{tw})]\) time. Lemma 4.4 / Theorem 4.5: for max degree \(\Delta\), \((\operatorname{tw}(G)-1)/2\le \operatorname{tw}(G^*)\le \Delta(\operatorname{tw}(G)+1)-1\). Theorem 1.1/4.6: circuit simulation in \(T^{O(1)}\exp[O(\operatorname{tw}(G_C))]\).
- **Correction:** Markov–Shi explicitly state (p.10): “Computing the treewidth of an arbitrary graph is NP-hard [6], but we do not know if this remains true for the special class of graphs \(G^*\).” They do not prove NP-hardness of contraction ordering. Do not cite them for that.
- **Relevance:** optimal tensor-network contraction order reduces exactly to treewidth of the line graph; general treewidth hardness applies to arbitrary graphs, not automatically to line graphs (status since 2009 not verified here).

### R5B-S7b. GL invariance
- **Statement (elementary, researcher inference):** For invertible \(A_i\), \(\operatorname{rank}(f\circ(A_1\otimes\cdots\otimes A_k))=\operatorname{rank}(f)\); same for border rank and asymptotic rank under local invertible maps. A cut/flattening rank across a bipartition is invariant under invertible maps applied within either side. Polynomial-time optimizers over port partitions (treewidth/cut) are invariant under graph isomorphism but not under arbitrary rebundling/contraction; treewidth is minor-monotone (standard).
- **Caveat:** no primary source found stating a “port-partition cost invariant” beyond tensor-rank isomorphism invariance; this is elementary linear algebra, not a new theorem.

---

## C. Approximate minimization / lumping / rate-distortion

### R5B-S13. Kemeny & Snell (1976)
- **Citation:** J. G. Kemeny and J. L. Snell, *Finite Markov Chains*, Ch. 6 §6.3, Def. 6.3.1, Thm 6.3.2 (Round 3 verified).
- **Statement:** strong lumpability: for partition \(Y\), \(q(x,Y_j)=q(x',Y_j)\) for all \(x,x'\in Y_i\), all blocks; quotient is Markov.

### R5B-S14. Derisavi, Hermanns & Sanders (2003)
- **Citation:** S. Derisavi, H. Hermanns and W. H. Sanders, “Optimal state-space lumping in Markov chains,” *Inf. Process. Lett.* 87(6):309–315 (2003), DOI 10.1016/S0020-0190(03)00343-0.
- **Read:** preprint PDF (12 pp.).
- **Definitions:** Def. 1 ordinary lumpability (CTMC; discrete-time extends); partitions form a complete lattice; coarsest partition = optimal lumping quotient.
- **Theorems:** Theorem 1: balanced BST refinement \(O(m\log^2 n)\); Theorem 3: splay-tree refinement \(O(m\log n)\); abstract: optimal lumping quotient in \(O(m\log n)\) time; note after Thm 3: coarsest exactly lumpable partition also \(O(m\log n)\); conclusion: decides Larsen–Skou bisimilarity on general weighted automata in \(O(m\log n)\).
- **Hypotheses:** finite CTMC with \(n\) states, \(m\) nonzero transitions; rates are real numbers sorted; exact arithmetic.

### R5B-S15. Larsen & Skou (1991)
- **Citation:** K. G. Larsen and A. Skou, “Bisimulation through probabilistic testing,” *Inf. Comput.* 94(1):1–28 (1991), DOI 10.1016/0890-5401(91)90030-6.
- **Read:** abstract/metadata.
- **Statement:** probabilistic bisimilarity is the ultimate distinguishing power of the probabilistic testing language; any two non-bisimilar processes can be distinguished with probability arbitrarily close to 1.
- **Relevance:** probabilistic bisimulation as a stochastic contextual equivalence; for unlabelled finite Markov chains the partition condition coincides with ordinary/strong lumpability (interpretation, supported by R5B-S14's framing).

### R5B-S16. Kiefer & Wachter (2014)
- **Citation:** S. Kiefer and B. Wachter, “Stability and complexity of minimising probabilistic automata,” arXiv:1404.6673v2 (1 May 2014); full version of ICALP 2014.
- **Read:** primary PDF (26 pp.).
- **Model:** WA \((n,\Sigma,M,\alpha,\eta)\), \(L_A(w)=\alpha M(w)\eta\); PA = stochastic matrices and vectors; DFA = 0/1 special case.
- **Theorems:**
  - Theorem 2: Brzozowski-like forward/backward reduction yields a minimal equivalent WA.
  - Theorem 4 (HouseholderMinimisation): \(O(|\Sigma|n^3)\) arithmetic operations; minimal and equivalent for \(\varepsilon_{\rm mach}=\tau=0\); for \(\tau>0\): \(|L_A(w)-L_{A'}(w)|\le 4|w|\|\alpha\|m^{|w|-1}\|\eta\|\sqrt n\,\tau + c\max\{|w|,1\}\|\alpha\|m^{|w|}\|\eta\|\,n^3\varepsilon_{\rm mach}\) — an explicit size-vs-error tradeoff ("lossy minimisation with bounded error", image-compression demo).
  - Theorem 5: PA minimisation NP-hard (via hypercube problem; Prop. 6 reduction; Prop. 8 hypercube NP-hard; Prop. 10 ExTh(R) reduction).
  - Theorem 11: PA minimisation reduces in polynomial time to ExTh(R), hence in PSPACE.
  - Sec. 5: WA minimisation in randomized NC [18]; DFA minimisation NL-complete [9]; NFA minimisation PSPACE-complete [16].
- **Hypotheses/caveats:** PA minimisation defined as "exists equivalent PA with m states" over rational transition probabilities in binary; whether minimal PA can be taken rational is open; PSPACE-hardness open (would imply ExTh(R) PSPACE-hard). Weighted automata minimisation is polynomial; PA minimisation hard because of nonnegativity/stochasticity constraints.
- **Relevance:** exact polynomial minimization is true for DFA/WA; hardness starts at PA/NFA; lossy minimization with bounded error is prior art with explicit bounds.

### R5B-S17–S18. Equivalence vs emptiness; correction
- **Tzeng (1992):** W.-G. Tzeng, “A polynomial-time algorithm for the equivalence of probabilistic automata,” *SIAM J. Comput.* 21(2):216–227 (1992), DOI 10.1137/0221017; \(O((n_1+n_2)^4)\) time.
- **Paz (1971):** A. Paz, *Introduction to Probabilistic Automata*, Academic Press 1971; cutpoint emptiness undecidable (reported as Theorem 3.12 in Bollig–Zeitoun lecture notes p.18; MFCS 2025.86 notes the original basic PFA-emptiness proof was by Nasu and Honda, whom Paz credited).
- **Correction:** a common statement “probabilistic automata equivalence is undecidable” is wrong. Equivalence as probability functions is decidable in polynomial time (Tzeng); only threshold/cutpoint emptiness and related problems are undecidable (Blondel–Canterini 2003 for fixed dimension).
- **Relevance:** HMM/PA trace-distribution equivalence is not an obstacle; minimization is.

### R5B-S19–S21. Rate-distortion
- **Shannon (1959):** C. E. Shannon, “Coding theorems for a discrete source with a fidelity criterion,” IRE Nat. Conv. Rec. 7(4):142–163 (1959); \(R(D)=\min_{P(\hat X\mid X):\,\mathbb E d\le D} I(X;\hat X)\). (Read PDF page.)
- **Gray (1971):** R. M. Gray, “Rate-distortion functions for finite-state finite-alphabet Markov sources,” *IEEE Trans. Inf. Theory* 17(2):127–134 (1971); lower bound on \(R(D)\); sufficient conditions for tightness on \(0\le D\le D_c\); Hamming/Lee distortion matches memoryless bound at same entropy/alphabet. (Abstract/search.)
- **Blahut (1972):** R. E. Blahut, “Computation of channel capacity and rate-distortion functions,” *IEEE Trans. Inf. Theory* 18(4):460–473, DOI 10.1109/TIT.1972.1054855; iterative Blahut–Arimoto algorithm (Arimoto 1972 also). (First page/search.)
- **Relevance:** error-vs-rate/state tradeoff is a rate-distortion problem; no source applies it to contextual state minimization.

### R5B-S22. Bisimulation metrics
- **Citation:** N. Ferns, P. Panangaden and D. Precup, “Metrics for finite Markov decision processes,” UAI 2004 (AAAI04-124); journal: “Bisimulation metrics for continuous Markov decision processes,” *SIAM J. Comput.* 40(6) (2011), DOI 10.1137/10080484X; UCSC-SOE-08-16 technical report.
- **Read:** abstract/metadata + search snippet.
- **Statement (reported):** a bisimulation metric is a fixed point using the Kantorovich/Wasserstein distance; the zero-distance equivalence is bisimulation; one-step bisimulation metric computable in polynomial time via LP, zero-distance equivalence in \(O(n^4)\) for MDPs with \(n\) states. Iterative exact metric computation can be expensive.
- **Caveat:** theorem numbers not extracted.

### R5B-S23. Approximate DFA minimization modulo edit distance
- **Citation:** J. Michaliszyn and J. Otop? — MFCS 2025, LIPIcs 345, Art. 77 (Round 4 entry). Title: “Minimization of Deterministic Finite Automata Modulo the Edit Distance.”
- **Read:** Round 4 summary (not re-read this lane). Prior Round-4 note: relaxed language equality yields PSPACE/Σ2P complexity; not exact contextual minimization. Used only to flag that approximate-DFA minimization is hard.

---

## D. Robust / adaptive environment identification

### R5B-S24. Hyafil & Rivest (1976)
- **Citation:** L. Hyafil and R. L. Rivest, “Constructing optimal binary decision trees is NP-complete,” *Inf. Process. Lett.* 5(1):15–17 (1976), DOI 10.1016/0020-0190(76)90095-8.
- **Statement (abstract):** constructing an optimal binary decision tree (unknown object identified by binary tests, expected number of tests) is NP-complete.
- **Relevance:** optimal adaptive experiment/query policies are NP-hard; exact small games are therefore the right scope.

### R5B-S25. Angluin (1987) — L*
- **Citation:** D. Angluin, “Learning regular sets from queries and counterexamples,” *Inf. Comput.* 75(2):87–106 (1987), DOI 10.1016/0890-5401(87)90052-6.
- **Statement (abstract):** learns an unknown regular language with membership and equivalence queries, returning counterexamples; runs in polynomial time in the minimal DFA size and the length of the longest counterexample; learns the minimal DFA.
- **Relevance:** active environment identification is polynomial with strong (equivalence) queries.

### R5B-S26–S27. Gold (1978), Angluin (1978)
- **Gold (1978):** E. M. Gold, “Complexity of automaton identification from given data,” *Inf. Control* 37(3):302–320, DOI 10.1016/S0019-9958(78)90562-4. Deciding whether a DFA with at most \(n\) states is consistent with finite labeled data is NP-complete. (Abstract/metadata.)
- **Angluin (1978):** D. Angluin, “On the complexity of minimum inference of regular sets,” *Inf. Control* 39(3):337–350, DOI 10.1016/S0019-9958(78)90683-6. Minimum regular-set inference complexity; exact result not extracted (reported). A search note attributes the “DFA with n states consistent with data” NP-completeness to Gold (1978).
- **Relevance:** passive/sample-only minimum environment identification is NP-hard; active queries with counterexamples change the picture.

### R5B-S28. Lee & Yannakakis (1996)
- **Citation:** D. Lee and M. Yannakakis, “Principles and methods of testing finite state machines—a survey,” *Proc. IEEE* 84(8):1090–1123 (1996).
- **Read:** search snippet (survey).
- **Statement (reported):** deciding whether an FSM has a preset distinguishing sequence is PSPACE-complete, even with binary input and output alphabets; shortest PDS may be exponential.
- **Relevance:** worst-case adaptive/preset distinguishability is hard; relevant to environment-identification cost.

### R5B-S29. Goemans & Vondrák (2006) — adaptivity gaps
- **Citation:** M. X. Goemans and J. Vondrák, “Stochastic covering and adaptivity,” LATIN 2006, LNCS 3887, pp. 532–543 (2006).
- **Read:** primary PDF (12 pp.).
- **Definitions:** adaptive vs non-adaptive policy; \(\mathrm{ADAPT}\), \(\mathrm{NONADAPT}\), adaptivity gap \(\alpha=\mathrm{NONADAPT}/\mathrm{ADAPT}\) (Def. 3).
- **Results (verified):**
  - Lemma 1: Stochastic Set Cover with multiplicity has adaptivity gap \(\ge 0.45\ln d\).
  - Theorem 1: LP lower bound on \(\mathrm{ADAPT}\) (mean truncated sizes).
  - Theorem 2: with multiplicity in dimension \(d\ge2\), \(\mathrm{NONADAPT}\le 12\ln d\,\mathrm{ADAPT}\), polynomial-time non-adaptive policy.
  - Lemma 3: without multiplicity, Stochastic Set Cover adaptivity gap can be \(d/2\).
  - Corollary 1: adaptive greedy \(\le d\cdot\mathrm{ADAPT}\).
  - Theorem 3: without multiplicity, \(\mathrm{NONADAPT}\le d^2\,\mathrm{ADAPT}\), polynomial-time non-adaptive policy.
  - Open: exact gap between \(\Omega(d)\) and \(O(d^2)\) without multiplicity.
- **Relevance:** establishes that adaptive identification/selection can beat non-adaptive fixed design by a quantified factor, and gives exact gaps; the closest prior framework for "adaptive vs robust fixed design."

### R5B-S30. Golovin & Krause (2011)
- **Citation:** D. Golovin and A. Krause, “Adaptive submodularity: theory and applications in active learning and stochastic optimization,” *J. Artif. Intell. Res.* 42:427–486 (2011); arXiv:1003.3967.
- **Statement (abstract):** adaptive monotone submodular objectives admit a greedy adaptive policy with the usual (1−1/e)-type guarantee; applications include active learning and stochastic coverage.
- **Relevance:** positive adaptive-policy guarantees; standard framework for adaptive query/feature selection.

### R5B-S31. Decision-theoretic framing
- **Wald (1950)** *Statistical Decision Functions* (Wiley); **Savage (1951)** “The theory of statistical decision,” *JASA* 46(253):55–67. Minimax and minimax-regret criteria. Standard references; not re-read in this lane.

---

## E. Communication / branching-program / OBDD / streaming lower bounds

### R5B-S32–S35
- **Mehlhorn & Schmidt 1982** (R5B-S32): \(D(f)\ge\log_2\operatorname{rank}(M_f)\).
- **Lovász & Saks 1988** (R5B-S33): log-rank conjecture \(D(f)=O(\log^2\operatorname{rank})\)? (precise poly-log form); still open; standard.
- **Wegener 2000 / ECCC TR10-030** (R5B-S34): OBDD width/communication relation; see A.
- **Barrington 1986/1989** (R5B-S35): width-5 polynomial-length branching programs recognize exactly NC1; width lower bounds are strong but width 5 is already powerful; width 2/3 restricted (standard).
- **Rectangle/cover bounds (standard):** nondeterministic communication complexity = \(\log_2\) minimum rectangle cover number (Yao 1979); deterministic protocols partition into monochromatic rectangles; fooling sets give lower bounds. Not re-read this lane; standard.

### R5B-S36
- Streaming/one-way reduction and DFA memory; see A.

### R5B-S37–S39 related
- Hankel/observability rank and CSLib formalization; see A.

---

## F. Causal states / statistical complexity / stochastic bisimulation

### R5B-S41. Shalizi & Crutchfield (2001)
- **Citation:** C. R. Shalizi and J. P. Crutchfield, “Computational mechanics: pattern and prediction, structure and simplicity,” *J. Stat. Phys.* 104(3/4):817–879 (2001), DOI 10.1023/A:1010388907793; arXiv:cond-mat/9907176v2.
- **Read:** primary PDF (bactra.org copy, 63 pp.).
- **Definitions:** Def. 4 statistical complexity of a state class \(C_\mu(R)=H[R]\); Def. 5 causal states; Def. 11 prescient rivals: for all \(L\ge1\), \(H[S_L^F\mid R^1]=H[S_L^F\mid S]\); Def. 12 statistical complexity of a process \(C_\mu(\mathcal O)=C_\mu(\mathcal S)\).
- **Theorems (verified):**
  - Lemma 1 (Old Country Lemma): \(H[S_L^F\mid R]\ge H[S_L^F\mid S^R]\).
  - Theorem 1 (Causal States Are Maximally Prescient): for all \(r\), all \(L\), \(H[S_L^F\mid R]\ge H[S_L^F\mid S]\) (Eq. 21).
  - Corollary 1: causal states are sufficient statistics: \(I[S_L^F;S]=I[S_L^F;S^R]\) for all \(L\) (Eq. 23).
  - Lemma 7 (Refinement Lemma): for every prescient rival \(R^1\) and each \(\hat r\), there is a causal state \(s\) with \(\hat r\setminus\hat r_0\subseteq s\) (up to measure 0). Fig. 4 caption: \(R^1\) must refine the causal-state partition almost everywhere.
  - Theorem 2 (Causal States Are Minimal): for all prescient rivals \(R^1\), \(C_\mu(R^1)\ge C_\mu(S)\) (Eq. 29). Proof uses Lemma 7/Remark 4: \(S=g(R^1)\) a.s., then \(H[g(X)]\le H[X]\).
  - Remark 3 (explicit): causal states are minimal sufficient statistics, since there is a function \(g\) from any \(R^1\) to \(S\).
  - Theorem 3 (Causal States Are Unique): equality \(C_\mu(R^1)=C_\mu(S)\) implies an invertible relabeling a.e.
  - Theorem 4 (\(\epsilon\)-Machines Are Minimally Stochastic): \(H[R^{1-}\mid R^1]\ge H[S^-\mid S]\) (Eq. 32).
  - Eq. (46): \(C_\mu = E + R h_\mu\) for finite \(R\) (excess entropy plus crypticity times entropy rate); text notes only zero-entropy-rate block-Markovian sources have \(C_\mu=E\). (Formula read; symbols \(R\) = crypticity per text—verify notation before quoting.)
- **Hypotheses:** discrete-valued, discrete-time stationary stochastic processes; finite-entropy conditions for main theorems (extensions in Sec. VII.B and App. F; e.g., App. G Theorem 7 finite-control variant).
- **Key nuance:** the objective is \(H[R]\), not raw state count. State-count minimality for finite prescient rivals follows from the refinement Lemma 7 (researcher inference), not from Theorem 2's entropy inequality alone.

### R5B-S42. Crutchfield & Young (1989)
- C. R. Crutchfield and K. Young, “Inferring statistical complexity,” *Phys. Rev. Lett.* 63:105–108 (1989), DOI 10.1103/PhysRevLett.63.105. Original \(\epsilon\)-machine/statistical-complexity paper (Round 3).

### R5B-S43–S44. OOM / PSR
- **Jaeger (2000):** H. Jaeger, “Observable operator models for discrete stochastic time series,” *Neural Computation* 12(6):1371–1398 (2000). Minimal OOM dimension equals the Hankel-type rank (reported).
- **Nonlinear PSR (NIPS 2003):** “A Nonlinear Predictive State Representation,” NIPS 2003 — reported that nonlinear PSRs can be exponentially smaller than equivalent hidden-state models in specific systems (not universal; linear PSR dimension is bounded by POMDP state count). Authors not verified here; used only as a pointer.
- **Littman, Sutton & Singh (2001):** “Predictive representations of state,” NIPS 14 (2001), pp. 1555–1561. PSR framework; reported.

### R5B-S16, S17, S14
- PA/WA/DFA minimization and equivalence; lumping. See C.

---

## G. Program-library / caching economics

### R5B-S45. Belady (1966)
- L. A. Belady, “A study of replacement algorithms for a virtual-storage computer,” *IBM Systems Journal* 5(2):78–101 (1966). MIN is optimal offline for unit-size paging (standard).

### R5B-S46. Sleator & Tarjan (1985)
- D. D. Sleator and R. E. Tarjan, “Amortized efficiency of list update and paging rules,” *Commun. ACM* 28(2):202–208 (1985). LRU/FIFO are \(k\)-competitive (standard).

### R5B-S47. Folwarczný & Sgall (2015)
- **Citation:** L. Folwarczný and J. Sgall, “General caching is hard: even with small pages,” arXiv:1506.07905v1 (25 Jun 2015); extended abstract MAPSP 2015.
- **Read:** abstract/metadata.
- **Statement (abstract):** General caching (pages of different sizes/fault costs) is strongly NP-hard even when page sizes are limited to \(\{1,2,3\}\), in the fault model (unit fault cost) and in the bit model (fault cost = size); also a short proof of strong NP-hardness for sizes {1,2,3} and arbitrary costs.
- **Relevance:** caching across heterogeneous regions/sizes is NP-hard; exact small integer/exhaustive optimization is appropriate.

### R5B-S48. Li (2013) — facility location
- **Citation:** S. Li, “A 1.488 approximation algorithm for the uncapacitated facility location problem,” *Information and Computation* 222:45–58 (2013), DOI 10.1016/j.ic.2012.01.007.
- **Statement (abstract):** metric uncapacitated facility location is NP-hard and admits a 1.488-approximation.
- **Relevance:** selecting a limited set of compiled programs to serve a population is a facility-location/coverage problem (NP-hard, constant-factor approximable).

### R5B-S49–S50. Set cover / budgeted coverage
- U. Feige, “A threshold of \(\ln n\) for approximating set cover,” *J. ACM* 45(4):634–652 (1998): \((1-\varepsilon)\ln n\) inapproximability (standard).
- S. Khuller, A. Moss and J. S. Naor, “The budgeted maximum coverage problem,” *Inf. Process. Lett.* 70(1):39–45 (1999): budgeted maximum coverage NP-hard (standard).
- **Relevance:** optimal subset compilation under a budget is a budgeted coverage problem; NP-hard.

### R5B-S51. Knapsack
- R. M. Karp, “Reducibility among combinatorial problems,” in *Complexity of Computer Computations* (1972): 0/1 knapsack NP-hard; O. H. Ibarra and C. E. Kim, “Fast approximation algorithms for the knapsack and sum of subset problems,” *J. ACM* 22(4):463–468 (1975): FPTAS. (Standard.)

---

## H. Grammar inference / RePair / SLP / compressed query

### R5B-S1. Charikar et al. (2005)
- **Citation:** M. Charikar, E. Lehman, D. Liu, R. Panigrahy, M. Prabhakaran, A. Sahai and A. Shelat, “The smallest grammar problem,” *IEEE Trans. Inf. Theory* 51(7):2554–2576 (July 2005), DOI 10.1109/TIT.2005.850116. URL: https://web.cs.ucla.edu/~sahai/work/web/2005%20Publications/TransOnInfoTheory2005.pdf
- **Read:** primary PDF (23 pp.; math display lost in extraction).
- **Model:** grammar generating exactly one string; size = total symbols on right sides; approximation ratio = produced size / smallest size.
- **Results (verified):**
  - Lemma 1: smallest grammar for a string of length \(N\) has size \(\Omega(\log N)\) (formula missing in extraction).
  - Lemma 2: concatenation/power grammar size bounds.
  - Lemma 3 (Bin packing lemma): string generated by grammar of size \(m\) has at most \(m\cdot 2^m\)? distinct length-\(\ell\) substrings (exact bound missing).
  - Theorem 1: no polynomial-time algorithm with approximation ratio \(<8569/8568\) unless P=NP (reduction from vertex cover on max-degree-3 graphs; inapproximability of min vertex cover).
  - Theorem 2: relation between smallest grammar for \(x^{a_1}x^{a_2}\cdots\) and shortest addition chain (hardness via addition chains).
  - Theorems 10, 11, 12: lower bounds on LONGEST MATCH, GREEDY, RE-PAIR; Theorem 12: RE-PAIR approximation ratio at least \(\Omega(\sqrt{\log N})\) (search summary; formula missing in extraction; proof p.15).
  - Theorem 13: one of two new algorithms; abstract states ratios \(O(\log^3 N)\) and \(O(\log(N/g))\) (formulas missing at Theorem 13 site).
  - Sec. VI.F/§VIII: upper bounds stated for global algorithms leave gaps; analysis of RE-PAIR upper bound remains open in the paper.
  - Footnote 1: lower bounds for LONGEST MATCH and RE-PAIR and hardness results use inputs with unbounded alphabet (unique symbols).
- **Caveat:** decision version NP-complete cited to Storer–Szymanski-like macro schemes [22]–[24]; original NP-hardness attribution is not re-verified.

### R5B-S2. Hucke, Lohrey & Reh (2016/2019)
- **Citation:** D. Hucke, M. Lohrey and C. P. Reh, “The smallest grammar problem revisited,” SPIRE 2016, pp. 35–49, DOI 10.1007/978-3-319-46049-9_4 (Best Paper Award); arXiv:1908.06428v1 (18 Aug 2019).
- **Read:** arXiv abstract/metadata.
- **Results:** LZ78 approximation ratio \(\Theta((n/\log n)^{2/3})\); BISECTION \(\Theta(\sqrt{n/\log n})\); RePair lower bound improved from \(\Omega(\sqrt{\log n})\) to \(\Omega(\log n/\log\log n)\); improves Arpe–Reischuk results on arbitrary vs binary alphabets.

### R5B-S3. Storer & Szymanski (1982)
- **Citation:** J. A. Storer and T. G. Szymanski, “Data compression via textual substitution,” *J. ACM* 29(4):928–951 (1982).
- **Read:** reported in Charikar §II; original not read.
- **Statement (reported):** macro-based compression schemes with attributes (recursive, restricted, overlapping, ...); many variants proved NP-hard. Related to but not identical to smallest SLP.

### R5B-S4. Bille et al. (2015)
- **Citation:** P. Bille, G. M. Landau, R. Raman, K. Sadakane, S. R. Satti and O. Weimann, “Random access to grammar-compressed strings and trees,” *SIAM J. Comput.* 44(3):513–539 (2015), DOI 10.1137/130936889; arXiv:1001.1565; SODA 2011.
- **Read:** primary PDF (27 pp.).
- **Theorem 1.1:** substring decompression of length \(m\) in \(O(m+\log N)\) time after \(O(n\alpha_k(n))\) preprocessing/space (pointer machine, fixed \(k\)) or \(O(n)\) on RAM.
- **Theorem 1.2:** approximate pattern matching on SLP-compressed strings; time \(O(n(m+t(m)+\log N)+\mathrm{occ})\).
- **Theorem 1.3:** navigation ops (parent, lca, rank/select, etc.) in \(O(\log N)\) with \(O(n\alpha_k(n))\) or \(O(n)\) space/preprocessing.
- **Key comparison (p.515):** minimal DAG vs SLP: for a line tree with \(N\) nodes, DAG compression is ineffective (size N) while the balanced-parenthesis string is generated by an SLP of size \(O(\log N)\). SLP can be much smaller than minimal DAG.
- **Caveat:** assumes SLP in Chomsky-like binary form; word-RAM cells hold \(\log N\)-bit integers.

### R5B-S5. Carfagna et al. (2024/2025) — 2D grammars
- **Citation:** L. Carfagna, G. Manzini, G. Romana, M. Sciortino and C. Urbina, “Generalization of repetitiveness measures for two-dimensional strings,” SPIRE 2024 postprint, DOI 10.1007/978-3-031-72200-4_5; journal version *Theory of Computing Systems* (2025), DOI 10.1007/s00224-025-10244-9.
- **Read:** primary postprint PDF (15 pp.).
- **Definitions/results:**
  - Def. 2/3: 2D substring complexity \(\delta\), 2D attractor \(\gamma\).
  - Def. 4: 2D SLP (terminal, horizontal, vertical rules; size sum of RHS sizes).
  - Proposition 3: \(g(M_{m\times n})=\Omega(\log(mn))\).
  - Proposition 4: deciding whether a 2D SLP of size \(\le k\) exists is NP-complete (1D version NP-complete [6] reduces via \(1\times n\) matrices).
  - Def. 5/Prop. 5: 2D RLSLP; \(g_{rl}\le g\), with families where \(g_{rl}=o(g)\).
  - Def. 6/Prop. 6: 2D macro scheme; decision NP-complete.
  - Prop. 7: \(b\le g_{rl}\), with families \(b=o(g_{rl})\).
  - Props. 8–9: 2D measures are incomparable: \(\delta\) can be much larger than \(g\) (\(\delta=\Omega(gN/\log^3 N)\)), and \(b^\circ\) can be much larger than \(b\); 1D chain \(\delta\le\gamma\le b\le g_{rl}\le g\) does not extend to 2D. Examples: identity matrix \(I_m\) has \(\gamma=\Theta(m)\), \(\gamma^\circ=O(1)\), \(\delta\le2\); de Bruijn matrix \(B_k\).
  - p.6: 2D SLP random access in \(O(h)\); balancing (Ganardi et al. [10]) adapts to \(h=O(\log N)\).
- **Relevance:** direct prior for 2D grammar/DAG inference (spacetime tables are 2D arrays); NP-completeness and measure incomparability are established.

### R5B-S6. Empirical CA compression
- Search returned a Wolfram Media/Complex Systems-style PDF at https://wpmedia.wolfram.com/sites/13/2019/03/19-1-1.pdf (“Compression-Based Investigation of the ...”); snippet: rule 30 compressed length grows rapidly toward uncompressed length under LZ; depends on initial state, serialization, compressor. Title/authors not recovered; used only as discovery-level empirical context, no theorem.

---

## I. Incompressibility / hardness / phase transitions

- **R5B-S1** (Theorem 1 inapproximability; Lemma 1 Ω(log N); Theorem 12 RePair lower bound).
- **R5B-S2** (tight LZ78/BISECTION ratios; RePair Ω(log n/log log n)).
- **R5B-S5** (2D SLP Ω(log N) Prop. 3; NP-completeness Prop. 4; measure incomparability Props. 8–9).
- **R5B-S38** (random DFA state complexity α_k n + O(√n log n) w.h.p.).
- **R5B-S40 CSLib Incompressibility** (docs): https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Kolmogorov/Incompressibility.html — counting results: fewer than \(2^r\) objects have complexity below \(r\) (`DescriptionMethod.encard_setOf_ecomplexity_lt`, `encard_setOf_etimeBoundedComplexity_lt`); `exists_mem_le_ecomplexity`; `ncard_lt_ncard_setOf_le_ecomplexity_add`; `exists_length_eq_forall_le_etimeBoundedComplexity`; `encard_setOf_length_eq_ecomplexity_lt`, `two_pow_lt_ncard_setOf_length_eq_le_ecomplexity_add`. Formalizes Li–Vitányi Ch. 2 / Sipser §6.4 counting.
- **Researcher inference (SLP counting):** an SLP of size \(g\) over a fixed alphabet can be encoded in \(O(g\log g)\) bits (rules refer to earlier variables with \(O(\log g)\)-bit indices); there are \(2^{O(g\log g)}\) such descriptions; comparing with \(2^n\) strings of length \(n\) yields some string with \(g=\Omega(n/\log n)\). This is a standard counting argument (CSLib formalizes the Kolmogorov version; not formalized for SLP here).
- **No prior source found:** exact grammar/DAG compression-size distributions over all 256 elementary CA rules or small spacetime shapes; phase-transition theorem for grammar compression across rule classes; held-out CA grammar baselines.

---

## J. Formalization scope found

- **CSLib Weighted/Hankel** (docs read): Fliess's minimal linear representation theorem over any field \(K\), with exact state count; lower bound `cRank_hankel_le`/`hankelRank_le`.
- **CSLib Kolmogorov/Incompressibility** (docs read): counting/incompressibility theorems for description methods.
- **CSLib Streaming/Communication** (docs page exists; not read in detail): stream/communication connection.
- **CSLib WState** (Round 4): W-state rank 3 vs border rank 2.
- **Mathlib MyhillNerode** (Round 3/4): left quotients, `toDFA`, regularity characterization; no minimal-DFA uniqueness theorem.
- **Preoteasa–Tripakis** Isabelle formalization of feedback (Round 4).
- **Not found (search-based):** Lean/Isabelle formalization of compact contextual predictors, port-partition/treewidth optimization, approximate contextual minimization or rate-distortion tradeoffs for state quotients, adaptive environment identification games, communication/OBDD/streaming lower bounds for contextual cost, program-library caching economics, 2D SLP NP-completeness, or CA grammar atlases.

---

## K. Contradictions, limitations and missing evidence (ledger view)

1. **Treewidth NP-completeness**: “fixed k” vs “k in input” error in a search summary; corrected by Bodlaender 1996 and the SIAM abstract.
2. **Paz/Tzeng**: equivalence of probabilistic automata is poly-decidable (Tzeng 1992); cutpoint emptiness undecidable (Paz 1971; original proof Nasu–Honda). Do not conflate.
3. **Markov–Shi**: cc(G)=tw(G*); they did not prove NP-hardness of contraction ordering and say line-graph treewidth hardness was open (2009). Status since 2009 not verified.
4. **Charikar Thm 12**: lower bound only (Ω(√log n)); later improved to Ω(log n/log log n); not a matching characterization. Upper bound for RePair remains open in 2005 paper.
5. **Bonnet Theorem 3**: exponent discrepancy between arXiv v2 metadata and fetched PDF.
6. **Charikar Theorem 13 / Lemma 1 formulas**: lost in PDF text extraction; use abstract-stated \(O(\log^3 N)\), \(O(\log(N/g))\), Ω(log N) with caution.
7. **Arnborg et al. primary PDF**: image-only; theorem derived from SIAM abstract/metadata and independent citations.
8. **Causal states**: Theorem 2 is entropy minimality; state-count minimality follows only via Lemma 7 refinement for prescient rivals. “Prescient” = conditional-entropy equality for all horizons (Def. 11), not full-distribution equality.
9. **Hankel rank vs DFA state count**: Fliess equality is for linear representations; rank ≤ states but strictly smaller possible (e.g., language {a,b}: rank 2, 3-state minimal DFA; researcher inference).
10. **Approximate DFA minimization**: exact minimization is poly/NL-complete; hardness claims (NFA PSPACE-complete; PA NP-hard/PSPACE; DFA modulo edit distance PSPACE/Σ2P) are different problems with different semantics.
11. **Fliess/Berstel–Reutenauer theorem numbering**: unstable across editions; rely on CSLib statement/name plus statement.
12. **No primary source** for “contextual predictor,” approximate contextual minimization, adaptive contextual cost, contextual lower-bound hierarchy, program-library economics, or CA grammar atlas; all novelty judgements are search-based.
13. **Validation tool limitation**: `source_check` returned “unclear (confidence 0.30)” for the two batches run; manual primary-text inspection was used instead.
