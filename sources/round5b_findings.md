# Lane 10 — Round 5B source and novelty audit (findings)

Targeted primary-source audit of the Round-5B secondary nodes: compact predictors/feature summaries (N1), port-partition/treewidth optimization (N2), approximate minimization/lumping/rate-distortion (N3), robust/adaptive environment identification (N4), communication/branching-program/OBDD/streaming lower bounds (N5), causal states/statistical complexity/stochastic bisimulation (N6), program-library/caching economics (N7), grammar inference/RePair/SLP/compressed query (N8), and incompressibility/hardness of minimal grammar/DAG representation (N9).

Structured ledger with versions, theorem numbers, hypotheses, URLs, corrections and formalization scope: `sources/round5b_sources.md`. Claim rows: `sources/round5b_claims.tsv`.

**Reading convention.** “Direct evidence” = theorem/definition read in the primary text. “Reported” = abstract/metadata or explicit citation in an inspected source, without full-text inspection. “Interpretation” = source-based reading not itself a theorem. “Researcher inference” = derivation/audit judgement by this lane. “Conditional” = depends on an unverified/preprint claim or an unstated modeling choice.

Validation note: two `source_check` batches (Charikar hardness; Paz/Tzeng + treewidth) returned **unclear (confidence 0.30)** because automated semantic-support assessment was unavailable. The returned passages were manually checked against the primary texts; this is a tool limitation, not a contradiction.

---

## Summary

1. **Every one of the nine secondary nodes has substantial, exact prior art.** The closest objects are: Myhill–Nerode state count and Hankel rank (linear representations, Fliess/Carlyle–Paz) for predictors; graph treewidth/k-cut/bisection and tensor-network contraction complexity for port partitions; Markov lumpability, probabilistic bisimulation, lossy weighted-automata minimization and Shannon–Gray–Blahut rate-distortion for approximate minimization; optimal decision-tree hardness, Gold/Angluin automata identification and Goemans–Vondrák adaptivity gaps for adaptive environment identification; Mehlhorn–Schmidt log-rank, OBDD/one-way communication and streaming reductions for lower bounds; Shalizi–Crutchfield causal states (minimal sufficient statistic minimizing \(H[R]\)) and Larsen–Skou bisimulation for the stochastic node; paging/general-caching/facility-location/budgeted-coverage for program libraries; Charikar et al. smallest-grammar hardness + Bille et al. SLP random access + 2D-SLP NP-completeness for grammar inference; and SLP/2D-SLP counting bounds + inapproximability for incompressibility.
2. **No new lower bound or new general theory was found in the Round-5B secondary nodes.** Contextual quotient bits reduce to the logarithm of a restricted-language Myhill–Nerode index; that quantity sits between \(\log_2\) Hankel rank and \(\log_2\) state count and is exactly one-way deterministic communication complexity for the prefix/suffix language-evaluation split (researcher inference). Rank, rectangle/OBDD-width, branching-program and streaming bounds are existing consequences or weakenings; the log-rank conjecture remains open.
3. **Plausibly new (search-based, narrow, and requiring explicit certificates):** (a) environment-indexed prediction theorems in restricted classes that are genuinely cheaper than computing the full response, plus minimal counterexamples to image/rank/entropy/cut predictors; (b) exhaustive tiny-port partition optimization and a proof of which costs are GL/relabeling invariants versus declared-grouping artifacts; (c) minimal exact finite games where adaptive environment identification beats robust fixed design (or vice versa) with explicit law/horizon; (d) exact CA spacetime grammar/DAG atlases with held-out rules and optimal-grammar (not heuristic) baselines; (e) exact grammar-compression-size distributions over all 256 ECA rules or small shapes (with the caveat that finite enumerations do not support asymptotic claims). None of these is established by the sources read; the general framing/first formulations are not themselves theorems.

---

## Findings

### N1. Compact predictors of contextual cost

**F1. The exact linear predictor is Hankel rank; it is not DFA state count.**
- **Claim.** For a formal series \(f\) over a field \(K\), the Hankel matrix \(H_f(u,v)=f(uv)\) has finite rank iff \(f\) is rational, and the minimum dimension of a linear representation equals \(\operatorname{rank} H_f\) (Fliess 1974; Carlyle–Paz 1971; Berstel–Reutenauer Ch. II; formalized in CSLib as `Series.exists_minimal_rep` with exact state count `f.hankelRank`, lower bound `Rep.hankelRank_le`). For a deterministic automaton with \(k\) states, \(\operatorname{rank}(H_L)\le k\) over any field, and the inequality can be strict: for \(L=\{a,b\}\) over \(\Sigma=\{a,b\}\), the minimal DFA has 3 states while the Hankel matrix has rank 2 (researcher inference: rows \(\varepsilon\) and \(a\) span a 2-dimensional space; \(\operatorname{rank}\begin{pmatrix}0&1\\1&0\end{pmatrix}=2\)). Thus Hankel rank is a cheap linear-algebraic lower bound and an exact predictor only in the linear/weighted class.
- **Sources.** [Fliess 1974 / Berstel–Reutenauer via CSLib Hankel docs](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html); [Carlyle–Paz 1971](https://www.sciencedirect.com/science/article/pii/S0022000071800053); [Worrell learning notes](https://www.cs.ox.ac.uk/james.worrell/MA-learning.pdf).
- **Support.** Direct evidence for Fliess/CSLib and rank ≤ states; researcher inference for the strict example.
- **Confidence.** High for the theorem; high for the example.
- **Novelty implication.** Any claim “Hankel rank predicts \(C\)” must specify the replacement class (linear vs deterministic vs local tensor); for deterministic quotients it can only be a lower bound, and strictness is elementary.

**F2. Communication/rank summaries are lower bounds on state count, not exact predictors.**
- **Claim.** \(D^{cc}(f)\ge\log_2\operatorname{rank}_{\mathbb R}(M_f)\) (Mehlhorn–Schmidt 1982). For a regular language evaluated on (prefix, suffix) pairs, the number of distinct rows of the communication matrix equals the number \(k\) of Myhill–Nerode classes, so one-way deterministic communication complexity is exactly \(\lceil\log_2 k\rceil\) (researcher inference: send the residual index; distinct residuals require distinct messages), while two-way \(D^{cc}\) can be as small as \(\Omega(\log\log k)\) in general and is upper-bounded by \(\lceil\log_2 k\rceil\). Computing \(k\) itself requires determining the residual partition; no cheap summary (output image size, per-time alphabet, cut spectrum, entropy) is known to determine \(k\) exactly. Random DFAs are not minimal but have minimal size \(\alpha_k n+O(\sqrt n\log n)\) w.h.p. (Berend–Kontorovich 2013), so typicality gives typical size, not a predictor for a specific machine.
- **Sources.** [Mehlhorn–Schmidt 1982 via KLMY survey](https://cseweb.ucsd.edu/~shmcguir/papers/KLMYsigact.pdf); [Berend–Kontorovich 2013](https://arxiv.org/abs/1307.0720); [Fliess/CSLib](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html).
- **Support.** Direct evidence for Mehlhorn–Schmidt (survey) and Berend–Kontorovich (abstract); researcher inference for the one-way = \(\lceil\log_2 k\rceil\) relation and the two-way range.
- **Confidence.** High for log-rank; high for random-DFA result; medium-high for exact one-way relation (elementary; standard).
- **Novelty implication.** Compact-summary prediction is either (i) an exact characterization of the quotient (Myhill–Nerode index/restricted residual partition, not “cheap”), or (ii) a lower bound (rank), or (iii) an empirical correlation. A theorem of the form “summary S predicts \(C_{\mathrm{quot}}\) exactly on class \(\mathcal C\)” would be new only if \(\mathcal C\) is restricted and S is cheaper; no such prior theorem found.

**F3. Causal-state summaries are predictive, not cost predictors.**
- The causal-state construction of Shalizi–Crutchfield is a sufficient statistic for prediction and minimizes \(H[R]\) (F18–F19 below); it is defined relative to the full future law, not to an environment machine, and neither its entropy \(C_\mu\) nor its count has been shown to predict \(C_{\mathrm{arb}}\)/\(C_{\mathrm{quot}}\). No prior source found.

### N2. Port-partition optimization and bundling invariance

**F4. Port-partition optimization is treewidth/graph-partition optimization; NP-hard in general.**
- **Claim.** Deciding whether a graph has treewidth \(\le k\) is NP-complete when \(k\) is part of the input (Arnborg–Corneil–Proskurowski 1987; their fixed-\(k\) algorithm is \(O(n^{k+2})\)), while for each fixed \(k\) it is decidable in linear time (Bodlaender 1996, constant depends on \(k\)). No PTAS unless P=NP: 1.00005-approximating treewidth is NP-hard, and exact treewidth requires \(2^{\Omega(n)}\) time under ETH (Bonnet 2024/2025, Theorems 1–2). Minimum \(k\)-cut is polynomial for fixed \(k\) (Goldschmidt–Hochbaum 1994) and NP-hard when \(k\) is input; minimum bisection is NP-complete (Garey–Johnson ND17).
- **Sources.** [Arnborg et al. 1987](https://epubs.siam.org/doi/10.1137/0608024); [Bodlaender 1996](https://epubs.siam.org/doi/abs/10.1137/S0097539793251219); [Bonnet arXiv:2406.11628](https://arxiv.org/abs/2406.11628); [Goldschmidt–Hochbaum via search](https://ftp.iaorifors.com/paper/12222); Garey–Johnson ND17.
- **Support.** Direct evidence for Bonnet (PDF) and Bodlaender (abstract); abstract/metadata for Arnborg (scan has no text layer) and Goldschmidt–Hochbaum.
- **Confidence.** High for treewidth hardness/inapprox.; medium-high for k-cut details; high for min bisection.
- **Correction.** A search summary said treewidth is NP-complete “for each fixed \(k\ge2\)”; this is false (contradicts Bodlaender 1996 and the SIAM abstract). Correct: NP-complete only with \(k\) in the input.
- **Version note.** Bonnet's arXiv v2 abstract states the ETH approximation lower bound as \(2^{\Omega(n/\log^c n)}\), while the fetched PDF Theorem 3 states \(2^{n^{1-o(1)}}\); check camera-ready before quoting.

**F5. Tensor-network contraction order = treewidth of the line graph; do not over-cite NP-hardness.**
- **Claim.** Markov–Shi (2008) define contraction complexity \(cc(G)\) (min over edge-contraction orders of max merged-vertex degree) and prove \(cc(G)=\operatorname{tw}(G^*)\) where \(G^*\) is the line graph (Proposition 4.2), plus \((\operatorname{tw}(G)-1)/2\le \operatorname{tw}(G^*)\le \Delta(\operatorname{tw}(G)+1)-1\) for max degree \(\Delta\) (Lemma 4.4/Theorem 4.5) and simulation time \(T^{O(1)}\exp[O(\operatorname{tw}(G_C))]\) (Theorem 1.1/4.6). They explicitly say (p.10) that treewidth is NP-hard for arbitrary graphs but **“we do not know if this remains true for the special class of graphs \(G^*\)”**. Thus NP-hardness of tensor-network contraction ordering is not proved by Markov–Shi; general treewidth hardness (Arnborg et al.) applies to arbitrary graphs. Whether line-graph treewidth is NP-hard after 2009 was not verified.
- **Sources.** [Markov–Shi arXiv:quant-ph/0511069](https://arxiv.org/pdf/quant-ph/0511069), Proposition 4.2, Lemma 4.4, Theorem 4.5, p.10.
- **Support.** Direct evidence (primary PDF).
- **Confidence.** High.
- **Novelty implication.** A “port-partition optimization” formulation of tensor contraction is a repackaging of treewidth/contraction complexity; a genuinely new theorem would need a partition class where the optimization is tractable or where a new invariant emerges.

**F6. Bundling invariance: what survives arbitrary port rebundling.**
- **Claim.** Under invertible linear changes on tensor legs (GL), exact rank, border rank and asymptotic rank are invariant (elementary: composing with invertible maps preserves the set of rank-one decompositions/bijectively maps flats). A flattening/cut rank across a bipartition is invariant under invertible maps within each side. Partition/treewidth optimizers are invariant under port relabeling (isomorphism) and minor-monotone under edge contraction (standard), but depend on the declared grouping/topology; they are not invariant under arbitrary refactorings that change the incidence graph. No prior source found states a port-partition-independent cost beyond GL/tensor-rank-type invariants.
- **Sources.** [CVZ restriction/asymptotic rank (Round 3)](https://arxiv.org/abs/1709.07851); [Markov–Shi](https://arxiv.org/pdf/quant-ph/0511069); elementary linear algebra.
- **Support.** Researcher inference (elementary); CVZ for restriction/asymptotic order; Markov–Shi for contraction complexity.
- **Confidence.** High for the elementary invariance; medium for “no prior invariant” (search-based).
- **Novelty implication.** Any claim that a cost “survives arbitrary port rebundling” must be a GL-orbit invariant (rank/asymptotic rank/flattening ranks) or explicitly depend on the declared grouping. The Round-4 correction that the N=9,t=3 witness decomposes under local Clifford operations is consistent: grouping-dependent gaps can vanish under allowed rebundling.

### N3. Approximate minimization, lumping, rate-distortion

**F7. Exact Markov lumping/bisimulation is polynomial; probabilistic automata minimization is hard; rate-distortion is the canonical approximation framework.**
- **Claim.**
  - Ordinary/strong lumpability (Kemeny–Snell Def. 6.3.1, Thm 6.3.2) admits an optimal coarsest quotient in \(O(m\log n)\) (Derisavi–Hermanns–Sanders 2003, Theorem 3; abstract states optimal lumping quotient \(O(m\log n)\); balanced BST version \(O(m\log^2 n)\), Theorem 1). The same algorithm “decides Larsen–Skou-style bisimilarity on general weighted automata” (their conclusion). For unlabelled finite Markov chains, probabilistic bisimulation and ordinary lumpability are the same partition condition (interpretation).
  - Weighted automata minimization is polynomial (Brzozowski-like; Kiefer–Wachter Theorem 2; \(O(|\Sigma|n^3)\) numerically stable algorithm with explicit error bound, Theorem 4); lossy WA minimization with tolerance parameter \(\tau\) satisfies Theorem 4's word-by-word bound: a genuine size-vs-precision curve. DFA minimization is NL-complete; NFA minimization PSPACE-complete; PA minimization NP-hard (Theorem 5) and in PSPACE (Theorem 11) with rational probabilities; whether PSPACE-hard is open (would imply ExTh(R) PSPACE-hard).
  - PA language equivalence is decidable in polynomial time (Tzeng 1992, \(O((n_1+n_2)^4)\)); cutpoint emptiness is undecidable (Paz 1971, reported Theorem 3.12). Correction: do not say PA equivalence is undecidable.
  - Rate-distortion: \(R(D)=\min_{P(\hat X|X):\mathbb E d\le D} I(X;\hat X)\) (Shannon 1959); Gray 1971 gives a lower bound for finite-state finite-alphabet Markov sources, tight on an interval \([0,D_c]\) under sufficient conditions; Blahut–Arimoto (1972) computes it iteratively for finite sources.
  - Bisimulation metrics (Ferns–Panangaden–Precup 2004/2011) give a quantitative metric fixed point; zero-distance equality is bisimulation, with reported \(O(n^4)\) computation for zero-distance equivalence; exact metric computation is iterative/expensive.
- **Sources.** [Derisavi et al. 2003](https://www.perform.illinois.edu/Papers/USAN_papers/02DER01.pdf); [Kiefer–Wachter arXiv:1404.6673](https://arxiv.org/pdf/1404.6673v2); [Tzeng 1992](https://epubs.siam.org/doi/10.1137/0221017); [Paz via Bollig–Zeitoun notes](https://www.cmi.ac.in/~madhavan/courses/qath-2015/reading/bollig-zeitoun-lecture-notes.pdf); [Shannon 1959](https://gwern.net/doc/cs/algorithm/information/1959-shannon.pdf); [Gray 1971](https://www-ee.stanford.edu/~gray/publications.html); [Blahut 1972](https://bpb-us-e1.wpmucdn.com/sites.gatech.edu/dist/c/565/files/2017/01/0460blah.pdf); [Ferns et al. 2004](https://cdn.aaai.org/AAAI/2004/AAAI04-124.pdf); [Kemeny–Snell (Round 3)].
- **Support.** Direct evidence for Derisavi, Kiefer–Wachter, Shannon; abstract/metadata for Tzeng, Gray, Blahut, Ferns, Paz.
- **Confidence.** High for Derisavi/KW/Shannon; medium-high for Gray/Tzeng/Ferns details.
- **Novelty implication.** “Approximate contextual minimization” is a rate-distortion/lumping problem: replacement states = reproduction alphabet, error = distortion, rate = bits to specify the replacement state/trajectory. Exact small tradeoff curves can be new data; a general theorem would need to beat (or connect to) the lossy-WA error bound, lumping, and Gray/Shannon bounds. No prior source defines a distributional vs worst-case \(\delta\)-error contextual cost with explicit law/horizon, or proves accumulation under composition/reuse.

### N4. Robust/adaptive environment identification

**F8. Optimal adaptive experiment design and passive identification are NP-hard; active learning with equivalence queries is polynomial.**
- **Claim.** Constructing an optimal binary decision tree is NP-complete (Hyafil–Rivest 1976). Finding a minimum-state DFA consistent with finite labeled data is NP-complete (Gold 1978). Learning a regular language with membership + equivalence queries is polynomial in the minimal DFA size and longest counterexample (Angluin 1987, L*). Deciding whether an FSM has a preset distinguishing sequence is PSPACE-complete even for binary alphabets (Lee–Yannakakis 1996, survey). Angluin's 1978 minimum-inference paper is a distinct minimum-regular-set inference result (details not extracted).
- **Sources.** [Hyafil–Rivest 1976](https://www.sciencedirect.com/science/article/abs/pii/0020019076900958); [Gold 1978](https://www.sciencedirect.com/science/article/pii/S0019995878905624); [Angluin 1987](https://www.sciencedirect.com/science/article/pii/0890540187900526); [Lee–Yannakakis 1996](https://www.researchgate.net/publication/2985061_Principles_and_methods_of_testing_finite_state_machines-a_survey); [Angluin 1978](https://www.sciencedirect.com/science/article/pii/S0019995878906836).
- **Support.** Abstract/metadata for all; survey snippet for PDS.
- **Confidence.** High for Hyafil–Rivest/Gold/Angluin 1987; medium for PDS and Angluin 1978 details.

**F9. Adaptivity gaps are quantified prior art for “adaptive beats robust fixed design.”**
- **Claim.** Goemans–Vondrák (2006) define adaptive vs non-adaptive policies and the adaptivity gap \(\alpha=\mathrm{NONADAPT}/\mathrm{ADAPT}\) (Def. 3). For Stochastic Set Cover with item multiplicity, gap \(\ge0.45\ln d\) (Lemma 1) and \(\mathrm{NONADAPT}\le 12\ln d\,\mathrm{ADAPT}\) with polynomial non-adaptive policy (Theorem 2), so gap \(\Theta(\log d)\); without multiplicity, gap can be \(d/2\) (Lemma 3) and \(\mathrm{NONADAPT}\le d^2\,\mathrm{ADAPT}\) (Theorem 3), with exact gap open. Adaptive greedy gets \(\le d\cdot\mathrm{ADAPT}\) (Corollary 1). Adaptive monotone submodular objectives admit a greedy adaptive policy with the standard guarantee (Golovin–Krause 2011).
- **Sources.** [Goemans–Vondrák 2006](https://theory.stanford.edu/~jvondrak/data/stoch_cover.pdf), Def. 3, Lemma 1, Thm 1, Thm 2, Lemma 3, Cor. 1, Thm 3; [Golovin–Krause 2011](https://arxiv.org/abs/1003.3967).
- **Support.** Direct evidence for Goemans–Vondrák (primary PDF); abstract for Golovin–Krause.
- **Confidence.** High.
- **Novelty implication.** A small game where adaptive environment identification beats robust fixed design (or vice versa) is an instance of an established adaptive-vs-non-adaptive framework; novelty would be in the exact contextual-cost instantiation/minimal witness, not in the phenomenon. Classical minimax/minimax-regret framing (Wald 1950; Savage 1951) is standard.

### N5. Lower-bound hierarchy

**F10. Contextual quotient bits are a restricted-language Myhill–Nerode index; existing bounds sandwich it, and no new lower bound was found.**
- **Claim.** Let \(k=|Q_{\mathrm{quot}}|\) be the minimal number of state classes for the restricted language (or the number of distinct residuals on allowed traces). Then:
  - \(\operatorname{rank}(H_L)\le k\) over any field (linear algebra; CSLib `cRank_hankel_le`); equality holds for minimal linear representations (Fliess), not for deterministic automata.
  - Two-way deterministic communication complexity \(D^{cc}\ge\log_2\operatorname{rank}(M_f)\) (Mehlhorn–Schmidt 1982).
  - One-way deterministic communication complexity for the prefix/suffix language-evaluation split is exactly \(\lceil\log_2 k\rceil\) (researcher inference: distinct rows = residual classes; send state index; lower bound by distinct rows).
  - OBDD width at a cut is at least the number of distinct residual functions at that cut and at most \(2^{\text{one-way CC}}\)? Precisely: a width-\(w\) OBDD gives a one-way protocol with \(\lceil\log_2 w\rceil\) bits, so \(w\ge 2^{CC^{\to}}\); hence OBDD size \(\ge\) width \(\ge\) distinct-row count at aligned cuts (Wegener 2000; ECCC TR10-030).
  - One-pass streaming memory \(s\) satisfies \(s\ge\) one-way CC for the induced split (Alice sends memory); for a \(k\)-state DFA, \(\Theta(\log k)\) bits suffice and are necessary (Round 4 R4-S29).
  - Architecture strength: width-5 polynomial-size branching programs capture NC1 (Barrington 1986/1989), so width lower bounds are substantial; width-2/3 are restricted.
  - The log-rank conjecture (Lovász–Saks 1988) is open; \(D^{cc}\) vs \(\log\operatorname{rank}\) is not known to be polynomial.
  - Observed separations: rank 2 vs 3 states for \(L=\{a,b\}\); in general \(k\) can be much larger than \(\operatorname{rank}(H)\) and than \(2^{D^{cc}}\); conversely one-way CC = \(\log k\) forces \(k\ge 2^{D}\) (if \(D\le\log k\)).
- **Sources.** [Mehlhorn–Schmidt via KLMY](https://cseweb.ucsd.edu/~shmcguir/papers/KLMYsigact.pdf); [Fliess/CSLib](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html); [Wegener/ECCC TR10-030](https://eccc.weizmann.ac.il/report/2010/030/download/); [Barrington (standard)](https://en.wikipedia.org/wiki/Barrington%27s_theorem); [Columbia streaming notes (Round 4)](https://www.cs.columbia.edu/~toni/Courses/CSTheory2025/Notes/StreamingCC1-Draft.pdf); [CSLib Streaming.Communication](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Streaming/Communication.html).
- **Support.** Direct evidence for Mehlhorn–Schmidt (survey), Fliess/CSLib, OBDD relation (secondary), streaming (notes); researcher inference for the exact one-way = \(\lceil\log k\rceil\) and sandwich.
- **Confidence.** High for the standard bounds; high for the inference (elementary).
- **Novelty implication.** No contextual measure in the audited literature is a new lower bound: the natural quantity is the Myhill–Nerode index of the restricted language (or its linear relaxation), already governed by rank/communication/OBDD/streaming bounds. A new lower bound would need to dominate these (e.g., a stronger rank-like functional) or apply to a class where rank/communication bounds are provably weak.

### N6. Causal states, statistical complexity, stochastic bisimulation

**F11. Causal states are the minimal sufficient statistic and minimize \(H[R]\); state-count minimality is a corollary of refinement, not of the entropy theorem alone.**
- **Claim.** Shalizi–Crutchfield (2001): Def. 4 \(C_\mu(R)=H[R]\); Def. 5 causal states; Def. 11 prescient rivals satisfy \(H[S_L^F\mid R^1]=H[S_L^F\mid S]\) for all \(L\); Def. 12 \(C_\mu(\mathcal O)=C_\mu(S)\). Theorem 1: \(H[S_L^F\mid R]\ge H[S_L^F\mid S]\) for all \(r,L\). Corollary 1: causal states are sufficient statistics \(I[S_L^F;S]=I[S_L^F;S^R]\). Lemma 7 (Refinement): every prescient rival refines the causal-state partition a.e. (Fig. 4). Theorem 2: for all prescient rivals \(R^1\), \(C_\mu(R^1)\ge C_\mu(S)\); proof shows \(S=g(R^1)\) a.e. Remark 3: “causal states are minimal sufficient statistics.” Theorem 3: equality \(C_\mu(R^1)=C_\mu(S)\) implies invertible relabeling a.e. Theorem 4: minimally stochastic \(H[R^{1-}\mid R^1]\ge H[S^-\mid S]\). Eq. (46): \(C_\mu=E+R h_\mu\) for finite \(R\) (verify \(R\) notation = crypticity before quoting).
- **Hypotheses.** Discrete-valued, discrete-time stationary stochastic processes; finite-entropy assumptions for main theorems with extensions (Sec. VII.B, App. F; App. G Theorem 7 finite-control variant).
- **Sources.** [Shalizi–Crutchfield 2001](https://bactra.org/research/cmppss.pdf), Defs. 4, 5, 11, 12, Lemma 7, Thms 1–4, Cor. 1, Remark 3; [Crutchfield–Young 1989](https://doi.org/10.1103/PhysRevLett.63.105).
- **Support.** Direct evidence (primary PDF).
- **Confidence.** High.
- **Researcher inference.** Theorem 2 is an entropy inequality; the proof's refinement step (Lemma 7/Remark 4, \(S=g(R^1)\) a.e.) implies that for finite prescient rivals \(|R^1|\ge|S|\), so causal states also minimize raw state count among prescient rivals. This is a corollary, not a separately stated count theorem. The rival class is defined by conditional-entropy equality for all horizons (Def. 11), which is stronger than bounded-horizon or approximate prediction.
- **Novelty implication.** Using causal states/statistical complexity as a stochastic contextual realization cost is prior art; distinguishing entropy \(C_\mu\) from state count, or comparing them under a finite environment/horizon, is at best a clarifying bridge. Any claim “causal states minimize state count among exact predictors” must cite Lemma 7/Remark 4, not merely Theorem 2; and “causal states minimize entropy” does not imply “minimize count” outside prescient rivals.

**F12. Stochastic equivalence/minimization landscape.**
- **Claim.** Probabilistic bisimulation (Larsen–Skou 1991) and lumpability (Kemeny–Snell) are exact partition conditions; for unlabelled finite Markov chains they coincide (interpretation). Coarsest ordinary lumping is polynomial \(O(m\log n)\) (Derisavi et al. 2003, Theorem 3). PA language equivalence is poly (Tzeng 1992); PA minimization is NP-hard and in PSPACE (Kiefer–Wachter Thm 5/11); NFA minimization PSPACE-complete (as cited by KW). Minimal OOM/linear-PSR dimension = Hankel rank (Jaeger 2000, reported); nonlinear PSRs can be exponentially smaller than hidden-state models in specific systems (NIPS 2003, reported; not universal).
- **Sources.** [Larsen–Skou 1991](https://www.sciencedirect.com/science/article/pii/0890540191900306); [Derisavi et al. 2003](https://www.perform.illinois.edu/Papers/USAN_papers/02DER01.pdf); [Kiefer–Wachter 2014](https://arxiv.org/pdf/1404.6673v2); [Tzeng 1992](https://epubs.siam.org/doi/10.1137/0221017); [Jaeger 2000 (reported)](https://www.researchgate.net/publication/319874295_Observable_Operator_Models); [NIPS 2003 nonlinear PSR](https://proceedings.neurips.cc/paper_files/paper/2003/file/72e6d3238361fe70f22fb0ac624a7072-Paper.pdf).
- **Support.** Direct evidence for Derisavi/KW; abstract/metadata for Larsen–Skou/Tzeng/Jaeger/PSR.
- **Confidence.** High for the partition/minimization facts; medium for OOM/PSR comparisons.
- **Novelty implication.** No prior source compares \(C_\mu\) (entropy), causal-state count, Hankel rank/OOM dimension, and an environment-restricted state count. That comparison (with exact small Markov/HMM examples) is a plausible narrow contribution, but must respect the different objectives (entropy vs count vs linear dimension) and the undecidability of cutpoint emptiness.

### N7. Program-library / caching economics

**F13. Selecting compiled programs to share is a facility-location/budgeted-coverage/caching problem; the combinatorial core is NP-hard and heavily studied.**
- **Claim.** General caching with heterogeneous page sizes/fault costs is strongly NP-hard even for sizes \(\{1,2,3\}\), in the fault and bit models (Folwarczný–Sgall 2015, abstract). For unit-size paging, MIN is optimal offline (Belady 1966) and LRU/FIFO are \(k\)-competitive (Sleator–Tarjan 1985). Metric uncapacitated facility location is NP-hard with a 1.488-approximation (Li 2013); set cover has \((1-\varepsilon)\ln n\) inapproximability (Feige 1998); budgeted maximum coverage is NP-hard (Khuller–Moss–Naor 1999); knapsack is weakly NP-hard with an FPTAS (Karp 1972; Ibarra–Kim 1975).
- **Sources.** [Folwarczný–Sgall 2015](https://arxiv.org/abs/1506.07905); Belady 1966; Sleator–Tarjan 1985; [Li 2013](https://www.sciencedirect.com/science/article/pii/S0890540112001459); Feige 1998; Khuller–Moss–Naor 1999; Karp 1972/Ibarra–Kim 1975.
- **Support.** Primary abstract for Folwarczný–Sgall and Li; standard references for the rest.
- **Confidence.** High for NP-hardness; high for the paging baselines; medium for theorem-number precision (none used).
- **Novelty implication.** No prior source found on “compiled transition-program libraries for a heterogeneous CA population.” The exact integer/exhaustive small instances and crossover thresholds are new empirical data, but the optimization structure (subset compilation under a budget, weighted caching, facility location) is classical and NP-hard. Any positive economics claim must count compile bits/gates, storage and runtime hits/misses separately (as the brief requires), and cannot be inferred from homogeneous-copy sharing; no general theorem should be claimed from tiny sweeps.

### N8. Grammar inference / RePair / SLP / compressed query

**F14. Smallest grammar is NP-hard and inapproximable; RePair and grammar compressors have proven worst-case gaps; SLP random access is O(log N).**
- **Claim.**
  - Charikar et al. (2005) Theorem 1: no polynomial-time algorithm for the smallest grammar problem has approximation ratio \(<8569/8568\) unless P=NP (reduction from vertex cover on max-degree-3 graphs). Theorem 2: relation to addition chains. Lemma 1: smallest grammar size \(\Omega(\log N)\). Theorems 10–12: lower bounds for LONGEST MATCH, GREEDY, RE-PAIR; Theorem 12: RE-PAIR ratio at least \(\Omega(\sqrt{\log N})\) (lower bound, not matching characterization; upper bound left open in that paper). Abstract: two new algorithms with ratios \(O(\log^3 N)\) and \(O(\log(N/g))\); Theorem 13 is the first but its formula was lost in extraction.
  - Hucke–Lohrey–Reh (2016/2019): worst-case gaps closed for LZ78 \(\Theta((n/\log n)^{2/3})\) and BISECTION \(\Theta(\sqrt{n/\log n})\); RePair lower bound improved to \(\Omega(\log n/\log\log n)\).
  - Storer–Szymanski (1982): many macro-scheme variants NP-hard (reported in Charikar §II).
  - Bille et al. (2015): substring decompression in \(O(m+\log N)\) after \(O(n\alpha_k(n))\) pointer-machine or \(O(n)\) RAM preprocessing/space (Theorem 1.1); approximate pattern matching in \(O(n(m+t(m)+\log N)+\mathrm{occ})\) (Theorem 1.2); ordered-tree navigation in \(O(\log N)\) (Theorem 1.3). p.515: a line tree has minimal DAG size \(N\) but balanced-parenthesis SLP size \(O(\log N)\), so SLP can be exponentially smaller than the minimal DAG.
  - Carfagna et al. (2024): 2D SLP defined by horizontal/vertical concatenation; \(g(M_{m\times n})=\Omega(\log(mn))\) (Prop. 3); deciding existence of a 2D SLP of size \(\le k\) is NP-complete (Prop. 4, reduction from 1D); 2D RLSLP and 2D macro scheme (Prop. 5–7); 1D chain \(\delta\le\gamma\le b\le g_{rl}\le g\) fails in 2D (Props. 8–9).
- **Sources.** [Charikar et al. 2005](https://web.cs.ucla.edu/~sahai/work/web/2005%20Publications/TransOnInfoTheory2005.pdf); [Hucke–Lohrey–Reh 2019](https://arxiv.org/abs/1908.06428); [Bille et al. 2015](https://www2.compute.dtu.dk/~phbi/files/publications/2015ratgcsatJ.pdf); [Carfagna et al. 2024](https://iris.unipa.it/bitstream/10447/665260/5/spire24_selfarc_postprint.pdf); Storer–Szymanski via Charikar.
- **Support.** Direct evidence for Charikar, Hucke abstract, Bille, Carfagna; reported for Storer–Szymanski.
- **Confidence.** High for the statements; medium for exact formula details lost in extraction (Thm 12/13/Lemma 1) — double-check the PDF before quoting symbols.
- **Novelty implication.** “Automatic grammar/DAG inference for CA spacetime” is exactly the smallest-grammar/SLP/2D-SLP problem class. Any inferred grammar must be compared to the optimal \(g\) (NP-hard, unknown in practice) and must report grammar-encoding overhead; heuristic RePair/DAG sizes alone are not optimality claims. No prior CA spacetime grammar/DAG atlas found.

### N9. Incompressibility, hardness, phase transitions

**F15. Counting and hardness bounds are standard; no ECA compression-size distribution or phase-transition theorem found.**
- **Claim.**
  - Counting: any description method has fewer than \(2^r\) descriptions of length \(<r\); for SLPs, an SLP of size \(g\) has \(O(g\log g)\)-bit encoding, so some length-\(n\) string needs \(g=\Omega(n/\log n)\) (researcher inference; CSLib formalizes the Kolmogorov counting version: `DescriptionMethod.encard_setOf_ecomplexity_lt`, `exists_mem_le_ecomplexity`, `two_pow_lt_ncard_setOf_length_eq_le_ecomplexity_add`). 2D SLP size is \(\Omega(\log(mn))\) (Carfagna Prop. 3), which is a very weak lower bound.
  - Hardness: smallest grammar inapproximable within 8569/8568 (Charikar Thm 1); 2D SLP decision NP-complete (Carfagna Prop. 4); 2D macro scheme NP-complete (Prop. 6); minimum consistent DFA NP-complete (Gold 1978); NFA minimization PSPACE-complete (reported by KW); PA minimization NP-hard/PSPACE (KW Thm 5/11).
  - Random DFAs: minimal state complexity \(\alpha_k n+O(\sqrt n\log n)\) w.h.p. (Berend–Kontorovich 2013), i.e., typical DFAs are linearly incompressible up to constant \(\alpha_k<1\), not fully incompressible.
  - Empirical CA: LZ/compression studies (e.g., rule 30 near-uncompressed length in a Wolfram 2019 PDF; title/authors not fully recovered) are heuristic proxies; dependencies on initial condition, serialization and compressor are noted.
- **Sources.** [CSLib Incompressibility](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Kolmogorov/Incompressibility.html); [Charikar et al. 2005](https://web.cs.ucla.edu/~sahai/work/web/2005%20Publications/TransOnInfoTheory2005.pdf); [Carfagna et al. 2024](https://iris.unipa.it/bitstream/10447/665260/5/spire24_selfarc_postprint.pdf); [Berend–Kontorovich 2013](https://arxiv.org/abs/1307.0720); [Wolfram 2019 PDF](https://wpmedia.wolfram.com/sites/13/2019/03/19-1-1.pdf).
- **Support.** Documentation for CSLib; direct evidence for Charikar/Carfagna; abstract for Berend–Kontorovich; snippet for Wolfram.
- **Confidence.** High for counting/hardness; medium for Wolfram empirical citation (metadata incomplete).
- **Novelty implication.** Counting/hardness/incompressibility are established. An exact compression-size distribution over all 256 ECA rules or small spacetime shapes, or a certified rule-class phase transition for grammar/DAG size, would be new empirical/classification data (search-based), but finite enumerations cannot support asymptotic claims and heuristic compressors must be compared with exact optimal \(g\) on small shapes.

---

## Cross-node novelty verdict

| Node | Closest prior art | What is already known | Plausibly new (narrow) |
|---|---|---|---|
| N1 compact predictors | Myhill–Nerode index; Fliess/Carlyle–Paz Hankel rank; log-rank; causal states | Exact characterizations for deterministic/linear/predictive classes; cheap lower bounds; typical random-DFA size | Environment-restricted exact-prediction theorems where a summary is provably cheaper; minimal counterexamples for image/rank/entropy/cut summaries; negative held-out results |
| N2 port partitions | Arnborg et al.; Bodlaender; Bonnet; Goldschmidt–Hochbaum; Markov–Shi | Treewidth/k-cut/bisection complexity; GL invariance of tensor rank; contraction complexity = line-graph treewidth | Exact tiny-port exhaustive optimization; characterization of what survives arbitrary rebundling beyond GL invariants; minimal examples where declared grouping changes cost while GL invariants do not |
| N3 approximate minimization | Kemeny–Snell; Derisavi et al.; Larsen–Skou; Kiefer–Wachter Thm 4; Shannon/Gray/Blahut; Ferns et al. | Poly lumping/bisimulation; poly lossy WA minimization with explicit error bound; PA/NFA hardness; rate-distortion framework; bisimulation metrics | Defined distributional vs worst-case \(\delta\)-error contextual tradeoffs with explicit law/horizon; minimal tradeoff curves; accumulation theorem under composition/reuse; comparison of exact vs approximate cost |
| N4 adaptive/robust environments | Hyafil–Rivest; Gold; Angluin L*; Lee–Yannakakis; Goemans–Vondrák; Golovin–Krause; Wald/Savage | Optimal experiment design NP-hard; min consistent DFA NP-complete; active learning poly with strong queries; PDS PSPACE-complete; adaptivity gaps Θ(log d) / [Ω(d),O(d²)] | Minimal exact games where adaptive context identification beats robust fixed design (or vice versa); contextual-cost instantiations; exact policy/threshold certificates |
| N5 lower-bound hierarchy | Mehlhorn–Schmidt; Wegener; Barrington; Lovász–Saks; streaming reduction; Fliess | log-rank ≤ D ≤ one-way = log k; rank ≤ k; OBDD width ≥ 2^{CC→}; streaming s ≥ one-way CC; log-rank open | None found: contextual quotient bits are a restricted Myhill–Nerode index; no new lower bound |
| N6 causal states | Shalizi–Crutchfield; Larsen–Skou; Kemeny–Snell; Derisavi et al.; Tzeng; Kiefer–Wachter; Jaeger | Causal states are minimal sufficient statistics minimizing H[R] (refinement gives finite count corollary); exact partition equivalence/minimization landscape; Hankel rank = linear dimension | Exact small Markov/HMM comparisons of H[R], causal-state count, Hankel rank/OOM dimension, and environment-restricted state count; explicit entropy-vs-count separation; no prior C(R|E) stochastic definition |
| N7 program-library economics | Belady; Sleator–Tarjan; Folwarczný–Sgall; Li; Feige; Khuller et al.; Karp/Ibarra–Kim; MDL | Paging optimal/competitive; general caching NP-hard; facility location NP-hard + 1.488 approx; budgeted coverage NP-hard | Exact small integer/exhaustive library selections; compile/storage/runtime crossover thresholds with separate accounting; no prior CA program-library theorem |
| N8 grammar/DAG inference | Charikar et al.; Hucke–Lohrey–Reh; Storer–Szymanski; Bille et al.; Carfagna et al. | Smallest grammar NP-hard/inapproximable; RePair lower bounds; O(log N) SLP random access; 2D SLP NP-complete; 2D measure incomparability | Exact CA spacetime grammar/DAG atlas with held-out rules; optimal-grammar baselines on small shapes; query/update comparisons; no prior CA atlas found |
| N9 incompressibility/hardness | Charikar et al.; Carfagna et al.; CSLib counting; Berend–Kontorovich; Gold; Kiefer–Wachter | Counting Ω(n/log n) SLP; Ω(log N) 2D; NP-hardness/inapproximability; random-DFA typical size; empirical LZ studies | Exact compression-size distributions over all 256 ECA rules/small shapes; certified phase/rule-class characterization; avoid asymptotic claims from small enumeration |

---

## Contradictions and disputed evidence

1. **Treewidth NP-completeness parameter.** A search summary claimed NP-completeness “for each fixed \(k\ge2\)”; Bodlaender (1996) and the Arnborg et al. SIAM abstract give fixed-\(k\) polynomial/linear algorithms and NP-completeness only when \(k\) is in the input. Use the corrected statement.
2. **Probabilistic automata: equivalence vs emptiness.** A common belief that PA equivalence is undecidable is wrong: Tzeng (1992) gives a polynomial-time equivalence algorithm. Cutpoint emptiness is undecidable (Paz 1971; original proof Nasu–Honda, reported). These are different questions and must not be conflated (and this affects whether HMM trace-equivalence is an obstacle).
3. **Markov–Shi and NP-hardness.** Markov–Shi prove \(cc(G)=\operatorname{tw}(G^*)\) and explicitly state that NP-hardness of treewidth for line graphs \(G^*\) was unknown (2009). Do not cite them for NP-hardness of contraction ordering; the general NP-hardness of treewidth (Arnborg et al.) is for arbitrary graphs.
4. **Charikar Theorem 12 is a lower bound.** RE-PAIR's ratio is at least \(\Omega(\sqrt{\log N})\), not equal to it; Charikar et al. leave the matching upper bound open; Hucke–Lohrey–Reh improve the lower bound to \(\Omega(\log n/\log\log n)\). Do not write “RE-PAIR is Θ(√log n).”
5. **Bonnet Theorem 3 exponent.** arXiv v2 abstract (\(2^{\Omega(n/\log^c n)}\)) differs from the fetched PDF Theorem 3 (\(2^{n^{1-o(1)}}\)); flag before quoting.
6. **Causal-state minimality.** Theorem 2 minimizes \(C_\mu=H[R]\) among prescient rivals; raw state-count minimality follows from the refinement lemma (Lemma 7/Fig. 4) for finite prescient rivals, not from the entropy inequality alone. “Prescient” is conditional-entropy equality for all \(L\) (Def. 11), not full distribution equality.
7. **Hankel rank ≠ minimal DFA size.** Fliess/Carlyle–Paz equality is for linear representations; for DFAs, rank ≤ states and can be strict (rank 2 vs 3 states for \(\{a,b\}\)).
8. **Fliess/Berstel–Reutenauer numbering.** Book theorem numbering reported inconsistently (Thm II.2.1 vs Theorem 1.6 in the online edition); rely on the formula and CSLib's `exists_minimal_rep` rather than a specific number.
9. **2D measure ordering.** The 1D chain \(\delta\le\gamma\le b\le g_{rl}\le g\) does not extend to 2D (Carfagna et al. Props. 8–9); importing 1D compression intuition to spacetime tables is unsafe.
10. **NFA vs PA vs DFA minimization.** DFA minimization NL-complete; WA minimization in P (randomized NC); NFA PSPACE-complete; PA NP-hard and in PSPACE with PSPACE-hardness open (Kiefer–Wachter Sec. 5). These are different problems; do not use one as a blanket hardness statement.

---

## Missing evidence

1. No prior source found defining a cheap summary (output image size, rank, entropy, per-time alphabet projection, finite-prefix automaton, cut spectrum, causal-state summary) that exactly predicts \(C_{\mathrm{arb}}\) or \(C_{\mathrm{quot}}\) in general; exact prediction reduces to computing the residual partition (Myhill–Nerode index) or its linear relaxation, and strictness examples exist (rank < states). Search-based.
2. No source found that characterizes the exact set of port-partition-independent costs beyond GL/tensor-rank-type invariants; whether treewidth of line graphs (tensor-network contraction ordering) is NP-hard after 2009 was not checked.
3. No source found defining approximate contextual minimization under pointwise/distributional/worst-case \(\delta\)-error with explicit law/horizon, or proving accumulation under composition/reuse; rate-distortion/lumping/lossy-WA bounds are the closest but not posed for \(C(R\mid E)\).
4. No source found comparing minimax, worst-case, expected and adaptive environment-identification costs in a \(C(R\mid E)\) setting; Goemans–Vondrák and decision theory give the general framework, not the contextual instantiation.
5. No source found that gives a new lower bound for contextual quotient bits beyond the restricted-language Myhill–Nerode index/log-rank/rectangle/OBDD/streaming bounds; log-rank conjecture open means the hierarchy is not known to be tight.
6. No source found defining a stochastic contextual realization cost or comparing \(C_\mu\), causal-state count, OOM/PSR dimension, Hankel rank and an environment-restricted state count; nonlinear PSR exponential separation is reported only for specific systems.
7. No prior CA program-library/caching economics result; no theorem separating compile bits/gates, storage and runtime hits/misses.
8. No prior CA spacetime grammar/DAG atlas, held-out rules/sizes, or exact 256-rule grammar-compression distribution; no phase-transition theorem for grammar compression in ECA.
9. **Bibliographic gaps:** Arnborg et al. 1987 scan has no text layer (statement from abstract/citations); Goldschmidt–Hochbaum metadata only; Lee–Yannakakis and Paz theorem numbers snippet-level; Gray 1971, Tzeng 1992, Jaeger 2000, Ferns et al. abstract-level; Charikar displayed formulas for Lemma 1/Thms 12–13 lost in extraction; Wolfram 2019 CA PDF title/authors incomplete; Berstel–Reutenauer theorem number edition-dependent; Bonnet version discrepancy; PSR authors not verified.
10. **Search-based novelty judgements:** absence of a prior source is not proof of novelty; technical reports/theses (e.g., Al-Zobaidi 2014; Stefanovic PhD thesis on SLP hardness) may contain closer results.

---

## Sources

- **Kept (core):**
  - [Charikar et al. 2005](https://web.cs.ucla.edu/~sahai/work/web/2005%20Publications/TransOnInfoTheory2005.pdf) — smallest-grammar inapproximability (Thm 1), RePair lower bound (Thm 12), upper algorithms.
  - [Hucke–Lohrey–Reh 2019](https://arxiv.org/abs/1908.06428) — tight LZ78/BISECTION ratios; improved RePair lower bound.
  - [Bille et al. 2015](https://www2.compute.dtu.dk/~phbi/files/publications/2015ratgcsatJ.pdf) — SLP random access/tree navigation; DAG-vs-SLP separation.
  - [Carfagna et al. 2024](https://iris.unipa.it/bitstream/10447/665260/5/spire24_selfarc_postprint.pdf) — 2D SLP NP-completeness; 2D measure incomparability.
  - [Arnborg et al. 1987](https://epubs.siam.org/doi/10.1137/0608024), [Bodlaender 1996](https://epubs.siam.org/doi/abs/10.1137/S0097539793251219), [Bonnet 2024/2025](https://arxiv.org/abs/2406.11628) — treewidth complexity/inapproximability.
  - [Markov–Shi 2008](https://arxiv.org/pdf/quant-ph/0511069) — contraction complexity = line-graph treewidth; explicit open question.
  - [Derisavi et al. 2003](https://www.perform.illinois.edu/Papers/USAN_papers/02DER01.pdf) — optimal lumping O(m log n).
  - [Kiefer–Wachter 2014](https://arxiv.org/pdf/1404.6673v2) — WA min poly/lossy error bound; PA min NP-hard/PSPACE.
  - [Tzeng 1992](https://epubs.siam.org/doi/10.1137/0221017) — PA equivalence poly; correction to undecidability folklore.
  - [Shannon 1959](https://gwern.net/doc/cs/algorithm/information/1959-shannon.pdf), [Gray 1971](https://www-ee.stanford.edu/~gray/publications.html), [Blahut 1972](https://bpb-us-e1.wpmucdn.com/sites.gatech.edu/dist/c/565/files/2017/01/0460blah.pdf) — rate-distortion.
  - [Goemans–Vondrák 2006](https://theory.stanford.edu/~jvondrak/data/stoch_cover.pdf) — adaptivity gaps (Lemmas 1/3, Thms 1–3, Cor. 1).
  - [Hyafil–Rivest 1976](https://www.sciencedirect.com/science/article/abs/pii/0020019076900958), [Gold 1978](https://www.sciencedirect.com/science/article/pii/S0019995878905624), [Angluin 1987](https://www.sciencedirect.com/science/article/pii/0890540187900526) — decision tree/DFA identification hardness; L*.
  - [Mehlhorn–Schmidt 1982 via KLMY](https://cseweb.ucsd.edu/~shmcguir/papers/KLMYsigact.pdf), [Wegener/ECCC TR10-030](https://eccc.weizmann.ac.il/report/2010/030/download/), [Barrington](https://en.wikipedia.org/wiki/Barrington%27s_theorem) — lower-bound hierarchy.
  - [CSLib Hankel](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html) — Fliess theorem formalization and exact state count.
  - [Shalizi–Crutchfield 2001](https://bactra.org/research/cmppss.pdf) — causal-state definitions and Theorems 1–4, Cor. 1, Lemma 7, Remark 3.
  - [Larsen–Skou 1991](https://www.sciencedirect.com/science/article/pii/0890540191900306) — probabilistic bisimulation.
  - [Folwarczný–Sgall 2015](https://arxiv.org/abs/1506.07905), [Li 2013](https://www.sciencedirect.com/science/article/pii/S0890540112001459) — general caching NP-hardness; facility location.
  - [CSLib Incompressibility](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Kolmogorov/Incompressibility.html) — formalized counting.
  - [Berend–Kontorovich 2013](https://arxiv.org/abs/1307.0720) — random DFA state complexity.

- **Rejected/deprioritized:**
  - Generic tutorials/SEO summaries of DFA minimization, treewidth, grammar compression — discovery/corroboration only.
  - "Caching" blogs/engineering pages — no formal prior.
  - The 2D compression survey/blog pages beyond Carfagna et al. — redundant.
  - Wolfram 2019 CA compression PDF — empirical discovery only (metadata incomplete); no theorem.
  - Nagle/other blog notes on LZ complexity and CA — not primary.
  - Non-relevant "contextual" phrase-collision pages (already flagged Round 3/4).
  - OpenAI nine-fourths/tripod calibration — not re-audited here; Round 3/4 caveat carries.
  - "Caching is hard even in the fault model" (Chrobak et al.) — not inspected; Folwarczný–Sgall covers the NP-hardness claim used.

---

## Next steps

1. **State N1 as a restricted-class prediction theorem or a negative result.** For deterministic DFAs, define the summary S and prove \(S\) determines the restricted Myhill–Nerode index only on congruence-closed trace families; otherwise give a minimal counterexample (e.g., two regions with identical output image/rank/entropy/cut spectrum but different \(C_{\mathrm{quot}}\)). Use Hankel rank as a lower bound and the \(\{a,b\}\) strict example as a sanity check.
2. **Settle the port-partition invariant question.** Prove that any cost surviving arbitrary port rebundling is a GL-orbit invariant (rank/asymptotic rank/flattening ranks) or explicitly declared grouping-dependent; check the current complexity of treewidth on line graphs (post-2009) before any contraction-ordering NP-hardness claim; run exact exhaustive tiny-port optimizations for rules 90/102/170 and compare to min-cut/treewidth heuristics.
3. **Formalize the approximate tradeoff explicitly.** Define law, horizon, distortion and replacement class; compute exact minimal tradeoff curves on tiny transducers; compare with lossy-WA (Kiefer–Wachter Thm 4) and rate-distortion bounds; state whether accumulation under composition/reuse is subadditive or not.
4. **Construct minimal adaptive-vs-robust games.** Use the Goemans–Vondrák adaptivity-gap framework and the Hyafil–Rivest/Gold hardness to choose small instances; report exact minimax, expected and adaptive costs with policy certificates.
5. **Write the N5 negative result.** Prove/record that log2 state count of the restricted quotient is one-way CC = ceil(log2 k_NE) and is sandwiched by log rank and log states; no new lower bound unless a stronger functional is exhibited.
6. **For N6, compute exact small HMM/Markov examples.** Compare \(C_\mu\), causal-state count, Hankel rank/OOM dimension, and restricted state count; explicitly separate entropy from count and cite Lemma 7 for count minimality among prescient rivals.
7. **For N7–N9, keep the accounting exact.** Report compile bits/gates, storage and runtime hits/misses separately; compare heuristic RePair/DAG sizes to exact optimal \(g\) on small shapes (never label heuristic sizes as optimal); enumerate exact 256-rule compression-size distributions on fixed small shapes with fixed serialization, and make no asymptotic claims from them.
8. **Verify the remaining bibliographic gaps:** goldens of Charikar Lemma 1/Thm 12/Thm 13 formulas; Bonnet camera-ready exponent; Goldschmidt–Hochbaum theorem; Gray/Tzeng/Jaeger/Ferns theorem numbers; whether treewidth of line graphs is NP-hard (post-2009); authors of the Wolfram CA compression study and the NIPS 2003 nonlinear PSR paper.

---

## Residual risks

- **Search-based absence.** All “no prior source found” statements are search-based; unindexed technical reports/theses may contain closer results (e.g., contextual prediction, CA grammar atlases, program-library economics).
- **Formula extraction loss.** Charikar Lemma 1/Theorem 12/Theorem 13 displayed formulas and some 2D-grammar constants were lost in PDF text extraction; verify numbers in the original PDF before publication.
- **Version drift.** Bonnet Theorem 3 exponent differs between arXiv v2 metadata and the fetched PDF; Berstel–Reutenauer theorem numbering differs across editions; Markov–Shi line-graph complexity status may have changed after 2009.
- **Level of evidence.** Several entries are abstract/metadata only (Tzeng, Gray, Jaeger, Ferns, Angluin 1978, Lee–Yannakakis, Goldschmidt–Hochbaum, Arnborg scan); theorem numbers marked “reported” are not independently verified.
- **Novelty/priority.** The general ideas in N1–N9 are heavily prior; only narrow exact-instance/negative/empirical contributions survive scrutiny unless a genuinely new theorem (e.g., a restricted-class exact predictor or a new lower-bound functional) is proved.
- **Tool limitation.** `source_check` returned “unclear (confidence 0.30)” for both batches; no automated support assessment was available. Manual inspection of primary sources was used.
- **No proof-assistant run** was performed in this lane; CSLib/Isabelle citations are documentation-level only.
