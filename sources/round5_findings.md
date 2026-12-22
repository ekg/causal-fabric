# Lane 9 — Round 5 source and novelty audit (findings)

Round-5 primary-source audit for: amortized program complexity / MDL / shared compiled automata, circuits, decision diagrams, state encoding; input-process-constrained and trace-language automata minimization / contextual equivalence; temporal correlations vs per-time alphabets in environment abstraction; hierarchical / recursive state machines; straight-line programs and grammar compression of strings/trees/graphs/circuits; DAG-shared tensor networks; grammar-compressed dynamics and spacetime computation. Targeted look for closest prior results on (i) `M_total(n)=M_program+n·M_state` tradeoffs, (ii) predictability substituting for memory, (iii) compressed evaluation without expansion.

Structured ledger (versions, theorem numbers, hypotheses, URLs, corrections, formalization scope): `sources/round5_sources.md`. Claim rows: `sources/round5_claims.tsv`.

**Reading convention.** “Direct evidence” = definition/theorem read in the extracted primary text. “Reported” = abstract/metadata or search-level statement not confirmed against extracted full text. “Interpretation” = source-based reading not itself a theorem. “Researcher inference” = derivation/audit judgement by this lane. “Conditional” = depends on an unverified preprint or untested modeling choice.

---

## Summary

**No prior theorem or cost model with the exact Round-5 forms was found.** The three headline objects — `M_total(n)=M_program+n·M_state` with normalized program/state/interface bits, a trace-language-indexed contextual realization cost `C(R|E)`, and “compressed evaluation without expansion” as a realization-cost claim — each decompose into established pieces: two-part MDL / setup-plus-per-item accounting, BC-complexity (Valdats 2014: state minimization can increase circuit complexity superpolynomially), knowledge-compilation succinctness-vs-query tradeoffs, classical “input don’t-care sequences” / input-restricted machine simplification (Kim–Newborn 1972; Wang–Brayton 1995), recursive state machines (Alur et al. 2005), SLP/grammar compression (Lohrey; Ganardi–Jeż–Lohrey; Charikar et al.), grammar-compressed graphs (Maneth–Peternek), tensor-network ↔ tractable-circuit correspondences, causal states/excess entropy (Shalizi–Crutchfield; Crutchfield–Ellison–Mahoney), and HashLife/CA self-composition.

**The single most decision-relevant finding is that “state-minimal” and “program-minimal” are provably different objectives, not merely different accounting.** Valdats’s BC-complexity gives a formal, published separation (Theorem 4.2) in which polynomial-size growth of minimal-DFA circuit complexity over some other DFA’s circuit complexity would imply `PSPACE ⊆ P/Poly`; and almost all minimal DFAs have circuit complexity near the maximum `(k−1)s` (Theorem 3.3). **The second is that “temporal correlations vs per-time alphabets” is precisely the classical distinction between sequential (input-sequence) don’t-cares and per-entry don’t-cares, and the safe superset approximation `C(M₁) ⊆ C ⊆ Σ*` (Wang–Brayton 1995, Eq. (1)) is already the “alphabet abstraction is an upper bound” statement.** Novelty is therefore narrow and must be claimed in the exact quantifier/accounting scope, the exact same-per-time-alphabet witnesses, and the formalization — not in the general monotonicity.

---

## Findings

### F1. “Amortized” is a term collision; the shared-program accounting is setup-plus-per-item / two-part MDL

- **Claim.** “Amortized complexity” in the standard CS sense is Tarjan’s potential-function analysis of a sequence of operations on a data structure; it is unrelated to sharing a compiled program across `n` instances. For the Round-5 cost `M_total(n)=M_program+n·M_state`, the closest prior accounting principles are (a) two-part MDL `L(M)+L(D|M)` (Rissanen 1978; Grünwald), (b) the elementary Kolmogorov bound `K(x^n) ≤ K(x)+K(n)+O(1)` showing `n` identical copies cost `K(n)` extra program bits, not `n·K(x)`, and (c) the engineering break-even rule `N > C/S` from query compilation (prepared statements) and area–time resource sharing in high-level synthesis. No prior source was found stating a theorem in the exact `M_program+n·M_state` form or normalizing “bits/gates per region”.
- **Sources.** [Tarjan 1985, Amortized Computational Complexity](https://epubs.siam.org/doi/10.1137/0606031); [Kolmogorov lecture note, K(x^n) bound](https://cryptolab.gtisc.gatech.edu/ladha/4510/kolmogorov_hand.pdf); [PostgreSQL PREPARE (plan amortization)](https://www.postgresql.org/docs/current/sql-prepare.html); [TU Delft HLS chapter (resource sharing)](https://ocw.tudelft.nl/wp-content/uploads/petru-3-1.pdf); [Grünwald MDL tutorial](https://ndl.ethernet.edu.et/bitstream/123456789/49701/1/Peter%20D.%20Grunwald_2005.pdf); [Rissanen 1978](https://doi.org/10.1016/0005-1098(78)90005-5).
- **Support.** Direct evidence for Tarjan (definition) and the Kolmogorov bound; standard/reported for MDL (Round 4) and query-compilation/HLS economics (documentation-level, no theorem).
- **Confidence.** High for the collision and the classical pieces; high that no exact prior formula was found is *search-based* (medium).
- **Researcher inference.** The crossing point of two designs is elementary: `n* = (M_prog,2 − M_prog,1)/(M_state,1 − M_state,2)`. That formula is not a contribution; what could be a contribution is instantiating it with exact interface/encoder bits and showing where `n*` falls for real automata/CA tasks. Use “shared-program” or “setup-cost” terminology, not “amortized”.

### F2. State minimization is provably not program/circuit minimization (BC-complexity, Valdats 2014)

- **Claim.** Valdats defines **BC-complexity** of a DFA as the minimum, over state encodings, of the total Boolean-circuit cost of the transition function `F` and acceptance function `G` (including state-register bits). Results (arXiv:1405.5611v1; EPTCS 151, 2014, pp. 342–354):
  - **Theorem 3.1** (as rendered in the extracted PDF): for `|Σ| = k ≥ 2` and any `s`-state DFA, `⌈log s⌉ ≤ C_BC(A) ≤ (k−1)s`; for `|Σ| = 1`, `⌈log s⌉ ≤ C_BC(A) ≤ s log s`.
  - **Theorem 3.2.** A Shannon-function language with `O(2^n)` states has `C_BC ≥ s/(log s)²` (stated as `2^n/n²`).
  - **Theorem 3.3** (“Shannon effect”). For every `ε>0`, the fraction of minimal DFAs whose BC-complexity is below `(1−ε)(k−1)s` tends to 0 (unary: `(1−ε)s log s`).
  - **Theorem 4.2.** If a polynomial `p` existed with `C_BC(M(L)) < p(C_BC(L))` for every regular language `L` (`M(L)` the minimal DFA), then `PSPACE ⊆ P/Poly`. Hence minimizing the number of states can increase circuit complexity **superpolynomially**; conversely, allowing equivalent (non-minimal) states can keep circuit complexity small.
  - The paper also notes explicitly that it is **not known** whether minimal state/input encodings are always optimal for BC-complexity.
- **Sources.** [Valdats, Boolean Circuit Complexity of Regular Languages, arXiv:1405.5611v1](https://arxiv.org/abs/1405.5611) (full PDF extracted), Theorems 3.1–3.3, 4.2.
- **Support.** Direct evidence (theorem statements and proofs read in extracted PDF; inequality punctuation in Thm 3.1 is partly garbled by extraction and was read from the proof, flagged in the ledger).
- **Confidence.** High.
- **Implication (researcher inference).** This is the strongest prior result against any claim that minimized state count minimizes shared-program cost. It also cuts both ways: if `n` is small, a non-minimal DFA with a smaller circuit can win `M_program + n·M_state`. Round 5 must compare **across** representation families (states, bits, circuits, decision diagrams), not just re-minimize within one family.

### F3. Compiled circuits / decision diagrams: knowledge compilation gives the succinctness-vs-query tradeoff, not a per-instance cost model

- **Claim.** Darwiche–Marquis (JAIR 17, 2002, pp. 229–264) define an NNF sentence as a **rooted DAG**, with size = number of DAG edges (Def. 2.1), and analyze target languages along two axes: **succinctness** and the queries/transformations supported in polytime. The succinctness ordering (Fig. 5, Table 3) is `DNNF < d-DNNF < FBDD < OBDD < OBDD< < MODS`; DNNF is the most succinct target language except PI (DNNF vs PI unknown). Several succinctness separations are **conditional on the polynomial hierarchy not collapsing** (Table 3 footnote). The paper’s core message is exactly the Round-5 economics: “the succinctness of the language must be balanced against the set of queries and transformations that it supports in polytime” (Sec. 4). OBDD has exponential lower bounds under every variable order for some functions (e.g. multiplication) and is canonical only for a fixed order.
- **Sources.** [Darwiche–Marquis, A Knowledge Compilation Map, JAIR 2002](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume17/darwiche02a.pdf), Def. 2.1, Fig. 5, Table 3, Sec. 4; [Bryant 1992 BDD survey](https://cse.usf.edu/~haozheng/lib/verification/bdd-smc/bryant92-bdd.pdf) (reported).
- **Support.** Direct evidence for Darwiche–Marquis (definition, ordering, conditionality); reported for BDD lower bounds.
- **Confidence.** High.
- **Implication.** “Compiled once, queried `n` times” is the knowledge-compilation paradigm; the novelty cannot be the general tradeoff, only an automaton/CA-specific instantiation with exact per-region bit accounting and a demonstrated threshold. Note the PH-collapse caveat: do not assert unconditional succinctness separations.

### F4. State encoding/state assignment is hard and encoding-dependent (supports, not a new claim)

- **Claim.** State assignment (choosing binary codes to minimize logic cost) is an NP-hard optimization problem in synthesis; a hypercube-embedding formulation is reported NP-complete; Valdats’s BC-complexity is an explicit encoding-minimizing measure and leaves minimal-encoding optimality open. Encoding choice can change the implementation cost substantially.
- **Sources.** [HARD: hypercube embedding for state assignment](https://www.sciencedirect.com/science/article/abs/pii/S0045790601000295) (reported); [Valdats 2014](https://arxiv.org/abs/1405.5611) (Sec. 1.1, final remarks); [Bader et al., parallel state assignment](https://davidbader.net/publication/2004-bm/2004-bm.pdf) (reported).
- **Support.** Reported (abstract/snippet level); direct for Valdats’s open question.
- **Confidence.** Medium (the precise NP-completeness theorem number/attribution was not verified; Hartmanis–Stearns is *not* a verified source for NP-completeness — record as unresolved).
- **Researcher inference.** Any Round-5 encoding claim must state whether encoding is optimized jointly with state count, and whether that joint problem is itself hard; Valdats’s Thm 4.2 shows the objectives can conflict.

### F5. Input-process / trace-language constrained minimization is classical “input don’t-care sequences” and “input-restricted machine simplification”

- **Claim.** The classical synthesis literature already formalizes “the environment restricts the input sequence”:
  - **Kim–Newborn 1972** (“The Simplification of Sequential Machines with Input Restrictions”, IEEE Trans. Computers C-21(12):1440–1443) simplifies a sequential machine when its input comes from another machine that cannot generate some sequences (reported abstract-level).
  - **Wang–Brayton 1995** (UCB/ERL M95/42) make the trace language explicit: for a cascade `M₁ → M₂`, “output sequences not generated by `M₁` are input don’t care sequences to `M₂`”; `C(M₁)` is a **regular language** over `M₂`’s input alphabet. They use the **superset approximation** `C(M₁) ⊆ C ⊆ I₂*` (Eq. (1)) to obtain a feasible conservative set of don’t-cares, and prove **Theorem 5.3** (a stuck-at fault in `M₂` is redundant w.r.t. input sequences `C(A)` iff redundant in `M₁→M₂` with `L(A)=C(M₁)`) and **Theorem 5.4** (two drivers `M₁, M₁′` with the same output-sequence language `C(M₁°)=C(M₁′°)` are interchangeable).
  - Sequential don’t-cares in multilevel networks are a separate established line (Lin–Touati–Newton, ICCAD 1990, reported).
  - Environment-relative minimization under protocols/interfaces (Ghica–Al-Zobaidi 2012; Graf–Steffen–Lüttgen 1996; Bustan–Grumberg 2001; Su–Wonham 2004) and partial/incompletely specified FSM minimization (Paull–Unger 1959; Pfleeger 1973; Abel–Reineke 2015; Valmari–Lehtinen 2008) are already logged in Round 4.
  - Environment assumptions as a restricted class of environments are also established in verification: **module checking revisited** (Kupferman–Vardi, CAV 1997, LNCS 1254, pp. 36–47) explicitly considers “only environments that meet some restriction” and shows that incomplete information/assumptions change the complexity (universal logics coincide with ordinary module checking; CTL/CTL* get harder). **Environment assumptions for synthesis** (Chatterjee–Henzinger–Jobstmann, arXiv:0805.4167) constructs an assumption automaton so `ψ→φ` is realizable.
- **Sources.** [Wang–Brayton ERL M95/42](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1995/Archive/ERL-95-42.pdf) (extracted; Theorem 5.3/5.4, Eq. (1)); [Kim–Newborn 1972](https://doi.org/10.1109/T-C.1972.223521) (reported; also cited as [22] in ERL M95/42); [Kupferman–Vardi CAV 1997](https://www.cs.rice.edu/~vardi/papers/cav971.pdf) (abstract and intro extracted); [Chatterjee–Henzinger–Jobstmann 2008](https://arxiv.org/abs/0805.4167); Round-4 ledger for Ghica–Al-Zobaidi, Graf–Steffen–Lüttgen, Bustan–Grumberg, Paull–Unger, Valmari–Lehtinen.
- **Support.** Direct evidence for Wang–Brayton and Kupferman–Vardi; reported for Kim–Newborn, Lin–Touati–Newton, and the environment-relative minimization items (Round 4).
- **Confidence.** High that this is prior art; medium on Kim–Newborn’s exact theorem content (abstract only).
- **Researcher inference.** A Round-5 “trace-language environment `E`” is the same object as the regular language `C(M₁)` of admissible input sequences. `C(R|E)`-style minimal realizations must be positioned against input-restricted ISFSM minimization, not presented as a new idea. What is not found is a single theorem with explicit quantifiers over `E` (an automaton/process), initial/exterior states, horizon, and an **arbitrary-replacement vs quotient** distinction, with cost in bits and interface tables.

### F6. Temporal correlations vs per-time alphabets: the gap is classical, and the superset relaxation is already an explicit “upper bound”

- **Claim.** The difference between (i) per-time/per-symbol alphabets (a rectangular trace set `Σ′₁×…×Σ′_t` within a bounded horizon) and (ii) a trace language/process (non-rectangular, e.g. only all-0 and all-1 streams) is exactly the difference between per-entry don’t-cares and **sequential** input don’t-cares. The safe direction is explicit in Wang–Brayton: any regular language `C ⊇ C(M₁)` yields a feasible superset of input don’t-cares (Eq. (1)). Therefore a conservative alphabet/independent-input abstraction yields an **upper bound** on the realizable cost reduction; restricting `E` can only enlarge the don’t-care set and hence can only decrease (or leave unchanged) the minimum contextual cost. That monotonicity is elementary residual-set inclusion (Round-3 finding: nested-context monotonicity is residual-set inclusion). No prior source was found that isolates the “same per-time alphabets, different trace languages” witness or quantifies the gap in state/sensor/control cost.
- **Sources.** [Wang–Brayton 1995](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1995/Archive/ERL-95-42.pdf), Eq. (1) and Sec. 4; [Kupferman–Vardi 1997](https://www.cs.rice.edu/~vardi/papers/cav971.pdf); Round 3/4 ledgers for nested-context monotonicity and environment-relative minimization.
- **Support.** Direct evidence for the superset approximation; researcher inference for the formal monotonicity statement (elementary) and for the “rectangularity gap” framing.
- **Confidence.** High for the direction and prior-art status; high that the exact same-alphabet/different-language CA witness is novel is **search-based** (medium).
- **Researcher inference.** To be non-trivial, Round 5 must (a) exhibit two environments with identical per-time alphabets and different trace languages, (b) verify the **exact** coupled trajectories (all initial/exterior states, rollout checks), and (c) show a strict cost difference in the minimized state/sensor/control object with interface bits counted. That witness is the contribution; the monotonicity alone is not.

### F7. Hierarchical and recursive state machines: compact program, interface-parameterized analysis without expansion

- **Claim.** Recursive state machines (Alur, Benedikt, Etessami, Godefroid, Reps, Yannakakis, ACM TOPLAS 27(4):786–818, 2005) are the canonical prior for “compact hierarchical program, analysis without flattening”:
  - **Theorem 1.** Every pushdown system is bisimilar to an RSM and vice versa; every context-free system is bisimilar to a single-exit RSM and vice versa.
  - **Theorem 5.** All predicates `R_i` (entry→exit reachability within a component) can be computed in time `O(|A|θ²)` and space `O(|A|θ)` (more precisely time `O(eθ+vθ²)`, space `O(e+vθ)`), where `θ = max_i min(#entries_i, #exits_i)`.
  - **Abstract/main results.** Reachability and cycle detection in `O(nθ²)` time and `O(nθ)` space; linear-time temporal-logic model checking with the same model-size complexity; CTL* bound linear in model size only for single-exit RSMs.
  - **Table I** (RSMs without recursion, summarizing Alur–Yannakakis 2001): restricted **single-exit** — reachability, cycle detection, LTL, CTL all linear; restricted **multiple-exit** — linear, linear, linear, **PSPACE** (fixed formula size). Text: Alur–Yannakakis also showed CTL model checking is PSPACE-complete **in the size of the formula** for any fixed restricted RSM.
  - The RSM size `n` is the **program** size and `θ` is an explicit **residual interface** parameter (number of entries/exits per component). This is a published `program + interface` cost law — the closest formal antecedent to Round-5 “program size + residual interface cost”.
- **Sources.** [Alur et al., Analysis of Recursive State Machines, TOPLAS 2005](https://patricegodefroid.github.io/public_psfiles/toplas2005.pdf) (extracted TeX), Thm 1, Thm 5, Table I; [Alur–Yannakakis 2001, Model Checking of Hierarchical State Machines, ACM TOPLAS 23(3):273–303](https://dblp.uni-trier.de/rec/journals/toplas/AlurY01.html) (reported; complexity as tabulated in RSM Table I).
- **Support.** Direct evidence for RSM; reported for Alur–Yannakakis original and its complexity.
- **Confidence.** High.
- **Related prior (reported).** Wąsowski (ITU TR 2004) shows hierarchical state diagrams without message passing can require a **superpolynomial (subexponential)** flattening blow-up, while message passing restores polynomial flattening (fetch failed with HTTP 503; search-level evidence only). Etessami–Yannakakis: model checking recursive probabilistic systems (ACM TOCL 2012; QEST 2005 LTL EXPTIME-completeness reported). Hierarchical/recursive **transducers**: closest are streaming tree transducers (Alur–D’Antoni) and visibly pushdown transducers (Filiot et al.); no “minimal recursive transducer” cost theorem was found.
- **Sources (related).** [Wąsowski TR](https://studwww.itu.dk/~wasowski/papers/wasowski_itutr42.pdf) (reported, fetch failed); [Etessami–Yannakakis TOCL 2012](https://homepages.inf.ed.ac.uk/kousha/etessami_yannakakis_model_checking_rmcs_acm_tocl_2012.pdf) (reported); [streaming tree transducers](https://cseweb.ucsd.edu/~ldantoni/papers/jacm-stt.pdf) (reported).
- **Implication.** A Round-5 hierarchy theorem must be compared with RSM’s `O(nθ²)`/`O(nθ)` and Table I; the load-bearing novelty can only be a **transducer/spacetime** formulation with residual interface cost and query/update costs, plus an exact small CA rectangle example.

### F8. Grammar compression of strings, trees and graphs: established algorithms, dependence on compressed size, hard in general

- **Claim.** The SLP/grammar-compression literature supplies the exact “represent without expansion, evaluate/query at compressed size” framework and its limits:
  - **SLP definition/invariance.** A straight-line program is an acyclic context-free grammar generating one string; circuits are DAGs, and an SLP is a circuit over the free monoid. Compressed word problem: decide `eval_M(A)=eval_M(B)`; for **finite monoids** it is polynomial-time decidable (evaluate bottom-up), while for general monoids it can be much harder. **Lohrey 2006** (SIAM J. Comput. 35(5):1210–1240): Corollary 6.7 reports a fixed deterministic linear language with **PSPACE-complete compressed membership** — so “compressed evaluation” is query-dependent.
  - **Random access.** Bille et al. (SODA 2011; SICOMP 2015): `O(log N)` random access to a length-`N` string given by a size-`n` grammar, `O(n)` space, substring in `O(log N + m)`.
  - **Balancing.** Ganardi–Jeż–Lohrey (FOCS 2019, pp. 1169–1183; arXiv:1902.03568v5): an SLP of size `m` can be transformed in linear time into an equivalent grammar of size `O(m)` and derivation depth `O(log|w|)`; analogous for top DAGs and forest SLPs; derived from a depth-reduction meta-theorem for algebraic circuits over an algebra with a finite base property.
  - **Smallest grammar is hard.** Charikar et al. (IEEE Trans. IT 2005), **Theorem 1**: no polynomial-time algorithm has approximation ratio `< 8569/8568` unless `P=NP`; upper bounds `O(log³ n)` and `O(log(n/m*))`, and `O(n^{1/2})` for LZ78/Bisection/Sequential/LongestMatch/Greedy/RePair.
  - **Trees/graphs.** Tree SLPs, top DAGs, forest SLPs compress beyond identical-subtree DAGs (reported). Maneth–Peternek (arXiv:1704.05254v1; Information Systems 2017): SL-HR grammar; reachability in `O(|G|)` time and regular path queries in `O(|G||α|)`; the preliminary ICDE 2016 version states the reachability result as **Theorem 6** (search snippet) — journal numbering differs, flagged. Fixed-CMSO model checking and FO enumeration over SLP-compressed bounded-degree structures are also studied (reported).
- **Sources.** [Lohrey SLP survey, Gcc 4(2):241–299](https://www.uni-siegen.de/fb12/ti/veroeffentlichungen/12-survey.pdf) (search-level, PDF fetch failed); [Lohrey 2006 SIAM](https://epubs.siam.org/doi/abs/10.1137/S0097539704445950); [Bille et al. SODA 2011](https://arxiv.org/abs/1001.1565); [Ganardi–Jeż–Lohrey arXiv:1902.03568](https://arxiv.org/abs/1902.03568); [Charikar et al. PDF](https://ii.uni.wroc.pl/~aje/WordEq2015/papers/Charikar.pdf) (extracted); [Maneth–Peternek arXiv:1704.05254](https://arxiv.org/abs/1704.05254) (abstract extracted); [grammar-based compression of unranked trees](https://arxiv.org/abs/1802.05490) (reported); [FO enumeration over SLP-compressed structures (MFCS 2025)](https://mlschmid.de/MFCS_2025.pdf) (reported).
- **Support.** Direct for Charikar Thm 1, Balancing SLP abstract, Bille random-access statement (search), Maneth–Peternek abstract; reported for Lohrey survey details and Lohrey 2006 Cor. 6.7.
- **Confidence.** High for the framework; medium for exact theorem numbering of the journal Maneth–Peternek reachability result.
- **Researcher inference.** “Compressed evaluation without expansion” is not itself new; the only defensible Round-5 claim is an exact achieved compression ratio **together with** exact query/update costs on a named structure (transducer / CA spacetime rectangle), and an explicit statement of which queries are cheap (reachability-like) vs hard (membership-like, cf. Lohrey Cor. 6.7). Circuit minimization is a separate hard problem: minimum equivalent **formula** variants are `Σ₂P`-complete (Buchfuhrer–Umans 2011), while minimum **circuit** size problem NP-completeness is open (do not conflate; reported).

### F9. DAG-shared tensor networks: already arithmetic circuits / knowledge compilation; contraction complexity is treewidth of the line graph

- **Claim.** Tensor-network DAG sharing has no separate formal cost theory; its established correspondences are:
  - Tensor networks are graphs of tensors contracted in some order; Markov–Shi (SIAM J. Comput. 38(3):963–981, 2008) prove a circuit with `T` gates and treewidth `d` is simulated in `T^{O(1)} exp[O(d)]` time, and report contraction complexity `cc(G) = tw(L(G))` for the **line graph** `L(G)` (reported from CiteseerX; the paper notes treewidth NP-hardness for this line-graph class was not established).
  - Arithmetic circuits are **DAGs** with fan-out (shared subexpressions); knowledge compilation analyzes them by decomposability/determinism/ordering and by succinctness vs tractable queries (Darwiche–Marquis, F3). Sum-product networks (Poon–Domingos, PMLR 2011) are arithmetic circuits whose validity (complete subsums + decomposable products) gives inference linear in **circuit size**.
  - Exact correspondences: “Arithmetic circuit tensor networks” (arXiv:2209.07410, 2022) and “From Tensor Networks to Tractable Circuits, and back” (Quist, arXiv:2605.00106v1, Apr 2026): matrix product states/tensor trains coincide with nondeterministic edge-valued decision diagrams; tree tensor networks correspond exactly to structured-decomposable circuits; canonicity and tractability transfer both ways.
- **Sources.** [Markov–Shi 2008](https://arxiv.org/abs/quant-ph/0511069) (abstract; cc=tw(L(G)) reported from [CiteseerX](https://citeseerx.ist.psu.edu/document?doi=a933da2e44ba7e928022d7566c2b20489f6402b4&repid=rep1&type=pdf)); [Poon–Domingos 2011](https://proceedings.mlr.press/r9/poon11a.html); [arXiv:2209.07410](https://arxiv.org/abs/2209.07410); [Quist 2026, arXiv:2605.00106](https://arxiv.org/abs/2605.00106).
- **Support.** Direct for Markov–Shi abstract, SPN conditions (reported), Quist abstract; reported for the line-graph identity.
- **Confidence.** High for the correspondence/prior-art claim; medium for the exact `cc=tw(L(G))` attribution (not read from the arXiv extracted text).
- **Researcher inference.** A “DAG-shared tensor network” cost model is a repackaging of arithmetic-circuit/knowledge-compilation size and contraction-order (treewidth) cost. Novelty must show an automaton/CA-specific structure whose shared DAG is smaller than flat tables **and** whose query cost is exact — otherwise it is standard knowledge compilation.

### F10. Grammar-compressed dynamics/spacetime: HashLife and CA self-composition are the prior art; both are workload-sensitive

- **Claim.** The prior art for compressed CA spacetime is:
  - **Gosper 1984** (“Exploiting regularities in large cellular spaces”, Physica D 10(1–2):75–80; DOI 10.1016/0167-2789(84)90251-3): HashLife — canonicalized quadtree (shared identical macro-cells) plus memoized future evolution, jumping generations in powers of two. It is a **workload-sensitive** acceleration with no worst-case bound: chaotic/high-entropy patterns give little reuse (reported; the paper itself is the HashLife origin).
  - **Natal & Al-saadi 2025** (“Fast Simulation of Cellular Automata by Self-Composition”, Complex Systems 34(3)): compose the local rule `log n` times; compute generation `n` in `O(n²/log n)` time with `O(n²(log n)³)` space versus naïve `O(n²)` time — an explicit **time–memory tradeoff**; experiments on rule 30.
  - **P-completeness.** Rule 110 prediction is P-complete with `t` in unary (Neary–Woods, “P-completeness of cellular automaton Rule 110”); majority-vote CAs are P-complete in ≥3D (Moore, SFI 96-08-060) (reported). Prediction is in P by direct simulation, so compression can at best reduce polynomial degree/constants on structured inputs; it cannot change the worst-case class.
- **Sources.** [Gosper 1984](https://www.sciencedirect.com/science/article/pii/0167278984902513) (metadata; [PDF](https://gwern.net/doc/cs/cellular-automaton/1984-gosper.pdf)); [Natal–Al-saadi 2025 PDF](https://content.wolfram.com/sites/13/2025/10/34-3-1.pdf) (extracted abstract); [Neary–Woods Rule 110 P-completeness](https://tilde.ini.uzh.ch/users/tneary/public_html/NearyWoodsBCRI-04-06.pdf); [Moore majority-vote P-completeness](https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/6f/e4/6fe4e92e-add6-48d6-8e76-9fdeeea6d4d2/96-08-060.pdf) (reported).
- **Support.** Direct for Natal–Al-saadi abstract; reported for Gosper/HashLife properties and P-completeness theorems.
- **Confidence.** High for the qualitative claims; medium for the exact complexity statements from search-level sources.
- **Researcher inference.** No prior grammar/SLP-compressed **CA orbit or spacetime** theorem with worst-case query costs was found. Any Round-5 claim of exponential compression must state the achieved ratio and the per-query cost, and must avoid the HashLife trap of extrapolating from repetitive patterns.

### F11. “Predictability substituting for memory”: exact prior is excess entropy vs statistical complexity, but it is information, not state count

- **Claim.** The closest exact formal result is in computational mechanics:
  - **Shalizi–Crutchfield (J. Stat. Phys. 104 (2001) 816–879; arXiv:cond-mat/9907176v2).**
    - **Theorem 2 (Causal States Are Minimal).** For all prescient rivals `R̂`, `C_μ(R̂) ≥ C_μ(S)`.
    - **Theorem 5 (The Bounds of Excess).** `E ≤ C_μ`, with equality iff `H[S | →S] = 0`, where `E = I[→S;←S]` is excess entropy and `C_μ = H[S]` is statistical complexity.
    - **Corollary 2.** For all prescient rivals `R̂`, `E ≤ H[R̂]`.
    - **Eq. (64).** For finite-`R` block-Markovian sources, `C_μ = E + R h_μ`; for periodic processes `C_μ = E = log₂ p` (period `p`).
  - **Crutchfield–Ellison–Mahoney (PRL 103, 094101 (2009); arXiv:0902.1209v1).** Theorem 1: `E = I[S⁻;S⁺]`; `C_μ⁺ = E + H[S⁺|S⁻]`; the difference is **crypticity** — information stored in the present that is not predictive.
  - **Predictive state representations** (Littman–Sutton–Singh, NeurIPS 2001): predictive equivalence `P(future|h)=P(future|h′)` defines a minimal predictive statistic; a PSR is a coordinate encoding (reported).
  - Adjacent: online algorithms with advice (Boyar et al., ACM CSUR 50(2), 2017) and streaming algorithms with predictions (MFCS 2023 tutorial; memory bounds for experts, arXiv:2204.09837) treat predictability/advice as a resource traded against memory/performance, without state-count minimality theorems.
- **Sources.** [Shalizi–Crutchfield arXiv:cond-mat/9907176v2](https://arxiv.org/abs/cond-mat/9907176) (extracted; Thm 2, Thm 5, Cor. 2, Eq. 64); [Crutchfield–Ellison–Mahoney arXiv:0902.1209](https://arxiv.org/abs/0902.1209) (extracted; Thm 1); [Littman–Sutton–Singh 2001](https://papers.neurips.cc/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf) (reported); [Boyar et al. advice survey](https://www.cs.toronto.edu/~bor/2421s21/papers/boyar-survey.pdf) (reported); [MFCS 2023 tutorial](https://drops.dagstuhl.de/storage/00lipics/lipics-vol272-mfcs2023/LIPIcs.MFCS.2023.2/LIPIcs.MFCS.2023.2.pdf) (reported); [Memory Bounds for the Experts Problem](https://arxiv.org/abs/2204.09837) (reported).
- **Support.** Direct evidence for both computational-mechanics papers; reported for PSR/advice/prediction literature.
- **Confidence.** High.
- **Researcher inference.** This gives the rigorous sense in which “predictability substitutes for memory”: `E ≤ C_μ` and `C_μ = E + χ`, and periodic environments need exactly `log₂ p` bits of causal state. But (a) `E`, `C_μ`, `χ` are **Shannon informations**, not automaton state counts; (b) higher predictability does not always mean lower stored information because `χ = C_μ − E ≥ 0` can be large/infinite. Any Round-5 statement in state-count or control-memory units must prove its own bridge; do not cite Shalizi–Crutchfield as a state-count theorem.

### F12. Business and benchmark baselines (context for lane 5/6/10 comparisons)

- **Claim.** (i) Two-part MDL `L(M)+L(D|M)` (Rissanen 1978; Grünwald; Round 4) is the correct general accounting; model/encoder/interface bits must be counted. (ii) Query-compilation amortization is a standard engineering break-even (`N > C/S`; prepared statements/plan caches), i.e. the threshold idea exists practically but not as an automaton theorem. (iii) HLS resource sharing gives the same setup-per-use tradeoff between area (program) and per-instance logic/state, with mux/control overhead (TU Delft chapter; MathWorks; reported) — a hardware analogue of `M_program + n·M_state`, including interface overhead. (iv) MDL automata-learning uses `L(A)+L(D|A)` for model selection (reported).
- **Sources.** Round-4 ledger (`Rissanen 1978`; `Grünwald`); [PostgreSQL PREPARE](https://www.postgresql.org/docs/current/sql-prepare.html); [TU Delft HLS](https://ocw.tudelft.nl/wp-content/uploads/petru-3-1.pdf); [MDL automata-learning paper](https://www.researchgate.net/publication/3890035_Inference_of_regular_languages_using_model_simplicity) (reported).
- **Support.** Standard/reported; no new theorem claimed.
- **Confidence.** High for the principles; low for any specific “threshold” prior as a theorem.

### F13. Terminology collisions to avoid in Round-5 writing

- **“Amortized”** — Tarjan amortized complexity (potential functions) vs shared-program setup cost. [Tarjan 1985](https://epubs.siam.org/doi/10.1137/0606031).
- **“Trace language”** — (i) set of allowed input sequences / trace language of a process; (ii) **Mazurkiewicz traces** (dependence alphabet, partial-order equivalence of words; Diekert–Rozenberg *The Book of Traces*). [Mazurkiewicz trace intro](https://webdoc.sub.gwdg.de/ebook/serien/ah/AIB/2002-10.pdf); Round 3/4.
- **“Contextual equivalence”** — process-algebra all-contexts equivalence vs environment-restricted equality (Round 4).
- **“Contextual complexity” / `C(x|y)`** — string context-pair measures, conditional Kolmogorov complexity (Round 3).
- **“Compressed evaluation”** — SLP evaluation over a finite monoid (poly-time) vs compressed membership (PSPACE-complete for a fixed DCFL, Lohrey Cor. 6.7) — do not generalize.
- **“Minimum circuit size” vs “minimum equivalent formula”** — MCSP NP-completeness is open; minimum equivalent formula is `Σ₂P`-complete (reported).
- **“State assignment”** — encoding minimization is NP-hard, and Valdats Thm 4.2 shows it can conflict with state-count minimization.

---

## Contradictions and disputed evidence

1. **State count vs circuit size cannot be equated.** Valdats Thm 4.2: if minimal-DFA circuit complexity were polynomially bounded in some other DFA’s circuit complexity for every language, then `PSPACE ⊆ P/Poly`; and Thm 3.3 says almost all minimal DFAs have near-maximal BC-complexity. This directly contradicts any Round-5 slide that treats “minimized states” and “minimized compiled program bits” as the same quantity. Conversely, constraining to a single representation family (always minimizing states) can be the wrong accounting for small `n`.
2. **Succinctness separations are partly conditional.** Darwiche–Marquis Table 3 marks some ordering results as holding only if the polynomial hierarchy does not collapse; the DNNF-vs-PI relation is unknown. Do not state the full hierarchy unconditionally.
3. **Alur–Yannakakis CTL complexity depends on formulation.** RSM Table I shows CTL linear for restricted single-exit RSMs (fixed formula) and PSPACE for multiple-exit; the text says CTL is PSPACE-complete in formula size for any fixed restricted RSM. Search-level summaries that say merely “CTL is PSPACE-complete” or “CTL has efficient algorithms” are each incomplete.
4. **Maneth–Peternek reachability theorem number differs by version.** The ICDE 2016 preliminary paper has reachability as Theorem 6 (search snippet); the journal (*Grammar-based graph compression*) abstract states linear-time reachability and quadratic RPQ without a verified theorem number. Record the version when citing.
5. **Lohrey compressed membership: cheap vs hard.** Compressed word problem for finite monoids is polynomial-time; compressed membership for a fixed deterministic linear language is PSPACE-complete (Cor. 6.7). Both are true; “evaluate compressed without expansion” is query-dependent.
6. **“Predictability reduces memory” is not monotone in general.** `E ≤ C_μ` but `C_μ = E + χ`; crypticity means a process can store much more than its excess entropy (even infinite). Higher predictability does not automatically lower statistical complexity; only periodic/zero-entropy-rate cases have `C_μ = E`.
7. **“Amortized” and “trace language” collisions** (F13), plus “contextual equivalence”.
8. **HashLife vs worst-case CA complexity.** HashLife is workload-sensitive with no worst-case guarantee; P-completeness of CA prediction shows no general polynomial speedup for arbitrary rules/inputs. Compression claims must be tied to exact achieved ratios and inputs.
9. **TSLP/DAG separation caveats.** Search summaries say tree SLPs/forest SLPs/top DAGs can be exponentially smaller than the minimal subtree DAG in some cases, but the exact statement and example were not read in a primary text; treat as reported.

---

## Missing evidence

1. **No prior `M_total(n)=M_program+n·M_state` theorem or “bits/gates per region” normalization** was found. No prior exact threshold `n*` with interface/encoder bits for automata/CA. (Search-based; adjacent accounting exists.)
2. **No prior trace-language-indexed contextual realization cost `C(R|E)`** with explicit quantifiers (boundary automaton/process, initial/exterior states, horizon, arbitrary-replacement vs quotient, bits) was found. Closest: input don’t-care sequences (Kim–Newborn 1972; Wang–Brayton 1995), environment-relative minimization (Round 4), module checking (Kupferman–Vardi 1997).
3. **No prior same-per-time-alphabet / different-trace-language finite witnesses** (DFA or CA) or quantification of environmental predictability substituting for internal memory in state/sensor/control units. No CA contextual atlas with interface accounting prior to this project (Round 3/4).
4. **No prior grammar/SLP/DAG-compressed CA spacetime or orbit** representation with worst-case query/update costs. HashLife and self-composition are the only close items; neither is a grammar/interface cost model.
5. **No prior formal DAG-shared tensor-network cost model** beyond arithmetic circuits/knowledge compilation and contraction-order treewidth.
6. **No prior state-count (not information-theoretic) theorem** of “predictability substitutes for memory”; only `E ≤ C_μ` in Shannon bits.
7. **Fetch/verification gaps** (recorded for follow-up): Lohrey SLP survey PDF failed (search-level only); Wąsowski 2004 TR fetch 503 (superpolynomial flattening claim reported only); Alur–Yannakakis 2001 TOSEM full text not fetched (complexity taken from RSM Table I and abstract); Kim–Newborn 1972 abstract-level only; Lin–Touati–Newton 1990 not fetched; state-assignment NP-hardness exact citation unverified; Hartmanis–Stearns is *not* a verified source for NP-completeness; `cc(G)=tw(L(G))` read from a CiteseerX snippet not the arXiv text; Maneth–Peternek journal theorem number; Buchfuhrer–Umans/MCSP distinction from search snippets.
8. **Formalization scope.** None of these primary sources formalize their results in a proof assistant as far as this lane found (no search hits for Lean/Coq/Isabelle formalizations of RSM reachability bounds, SLP balancing, BC-complexity, knowledge-compilation succinctness, or causal-state minimality). Mathlib has Myhill–Nerode (Round 3); CSLib has minimal-DFA/W-state (Round 3/4); Preoteasa–Tripakis have an Isabelle formalization (Round 4). This lane did not inspect the Round-5 Lean files.

---

## Strongest objections to Round-5 claims

1. **The amortized identity is elementary.** `M_program + n·M_state` is setup-plus-per-item / two-part MDL, and its crossing point `n*` is a linear equation. Unless the lanes prove a nontrivial *separation* (e.g., a family where the state-minimal realization has superpolynomially larger program cost, cf. Valdats Thm 4.2, or the reverse for small `n`) and count interface/encoder bits, the result is a change of accounting, not a new theorem. Note Valdats already proves the separation direction in the DFA/BC-complexity model.
2. **The monotonicity theorem is elementary and prior art in synthesis.** If `E′⊆E` then any realization valid for `E` is valid for `E′`; Wang–Brayton Eq. (1) already states that a superset language gives a feasible conservative don’t-care set. The contribution can only be the exact witness, exact quantification, and exact cost.
3. **“Trace-language environment” and “input-process constrained minimization” are crowded.** Input-restricted machine simplification (1972), sequential don’t-cares (1990), environment-relative minimization, module checking, assume-guarantee synthesis, and transducer domain restriction all overlap. Claiming a “new contextual quotient” risks a rejection unless the paper sharply distinguishes the arbitrary-replacement-vs-quotient and finite-horizon quantifiers (Round 4).
4. **Predictability is not memory and not state count.** `E ≤ C_μ` with `C_μ = E + χ`; crypticity can be large. Any statement “predictability substitutes for memory” must say which memory (Shannon bits of causal state vs DFA states vs control memory) and prove the bridge.
5. **Compressed evaluation is standard but query-dependent, and hard in general.** SLP random access, grammar-graph reachability and finite-monoid evaluation are prior art; compressed membership is PSPACE-complete for a fixed DCFL; smallest grammar is inapproximable; circuit minimization is `Σ₂P`-complete (formula variants) or open (MCSP). Do not promise general “evaluation without expansion”; report exact query costs and negative cases.
6. **Hierarchical/recursive machines already give program-plus-interface bounds without expansion.** RSM gives `O(nθ²)` time, `O(nθ)` space, linear LTL, and explicit `θ` interface parameter; a Round-5 hierarchy theorem must match or refine this, or move to transducers/spacetime.
7. **DAG-shared tensor networks are arithmetic circuits / knowledge compilation.** Without a new tractability/succinctness theorem specific to CA rectangles, this is repackaging; contraction costs are treewidth/contraction-order costs, and exact contraction is generally hard.
8. **HashLife/self-composition warnings.** Spacetime compression has no worst-case bound; self-composition trades `O(n²)` time for `O(n²(log n)³)` space; P-completeness means no general polynomial speedup. Small-case ratios do not extrapolate.
9. **Terminology.** “Amortized”, “trace language”, “contextual equivalence”, “compressed evaluation” all collide with established meanings (F13). Use coining-safe local definitions.

---

## Novelty verdict

**Repackaging / established prior art (must be cited, not claimed):**

- Two-part MDL / setup-plus-per-item accounting and Kolmogorov `K(x^n)` sharing; query-compilation break-even; HLS resource sharing.
- State-count vs circuit/complexity divergence: Valdats BC-complexity Thms 3.1–3.3, 4.2; state-assignment hardness; BDD variable-order blow-up.
- Knowledge-compilation succinctness-vs-query tradeoff (Darwiche–Marquis); decomposition/determinism classes; SPN tractability; TN↔circuit correspondences (Quist 2026; arXiv:2209.07410).
- Input-restricted machine simplification (Kim–Newborn 1972); input don’t-care sequences and superset relaxation (Wang–Brayton 1995 Eq. (1), Thms 5.3–5.4); sequential don’t-cares (Lin–Touati–Newton 1990); environment-relative minimization (Round 4); module checking with assumptions (Kupferman–Vardi 1997); environment-assumption synthesis (Chatterjee–Henzinger–Jobstmann 2008).
- Hierarchical/recursive state machines: PDS bisimulation (Thm 1), `O(nθ²)`/`O(nθ)` reachability (Thm 5), Table I complexity; HSM model checking (Alur–Yannakakis 2001); superpolynomial flattening (Wąsowski 2004, reported); RMC model checking.
- SLP/grammar compression: Lohrey survey; compressed word problem finite monoids (poly) vs compressed membership (PSPACE-complete, Cor. 6.7); balancing (Ganardi–Jeż–Lohrey FOCS 2019); random access (Bille et al.); smallest-grammar inapproximability (Charikar Thm 1); grammar-graph reachability (Maneth–Peternek).
- CA spacetime: HashLife (Gosper 1984); self-composition time-memory tradeoff (Natal–Al-saadi 2025); P-completeness of Rule 110 prediction (Neary–Woods).
- Predictability: causal states minimal (Shalizi–Crutchfield Thm 2); `E ≤ C_μ` (Thm 5); `C_μ = E + R h_μ` (Eq. 64); crypticity (Crutchfield–Ellison–Mahoney Thm 1); PSR predictive equivalence; advice/predictions-vs-memory.

**Plausibly new (narrow; search-based, not proof of novelty):**

1. The explicit **`M_total(n)=M_program+n·M_state` model with normalized per-region units** (bits/gates/entries), including shared encoders/decoders/interface maps, compiled circuits, decision diagrams and shared state encodings, with **exact thresholds** and honest accounting of what is shared, compiled offline vs online, and how it compares against full-state/uncontextual/task-machine/observability-rank baselines.
2. The exact **trace-language boundary-process monotonicity theorem** with the explicit **per-time-alphabet upper bound** stated for finite-state and CA environments, and **same-per-time-alphabet / different-trace-language witnesses** (smallest finite-state and CA cases) with exact coupled trajectory verification and exact interface accounting — including quantified predictability substitution for internal memory/sensor/control cost in those units (not only Shannon bits).
3. **SLP/DAG/recursive transducer definitions** with residual interface cost, support for composition/evaluation/queries **without expansion**, and exact small CA-rectangle cases with achieved compression ratios, query costs and update costs — positioned against SLP balancing/random access/reachability and against HashLife/self-composition, with negative results preserved.
4. **Lean formalization** of one amortized threshold identity/inequality, boundary-process monotonicity, or SLP/DAG size/composition theorem (narrow, checked against statements here).
5. **Operational negative/positive thresholds** on held-out CA rules/sizes and multi-copy tasks, if total bits (program + state + interface + encoder) are counted and the result is not simply a relabeling of the Round-4 negative (full-state wins).

**Caution.** Search-based absence is not proof; the area is dense with adjacent results, and the 1972–1995 synthesis literature (input restrictions) and the 2002–2026 knowledge-compilation/TN literature are the two most likely places a reviewer will find a closer prior. The theory lanes must state exact hypotheses and prove the separation/witness rather than rely on terminology.

---

## Sources kept (summary; full ledger in `sources/round5_sources.md`)

- [Valdats 2014, arXiv:1405.5611v1 / EPTCS 151:342–354](https://arxiv.org/abs/1405.5611) — BC-complexity; Thms 3.1–3.3, 4.2; state minimization can increase circuit complexity superpolynomially; minimal encodings open.
- [Darwiche–Marquis 2002, JAIR 17:229–264](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume17/darwiche02a.pdf) — NNF as DAG (size = edges); succinctness ordering (conditional PH caveat); tractable-query tradeoff.
- [Wang–Brayton 1995, UCB/ERL M95/42](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1995/Archive/ERL-95-42.pdf) — input don’t-care sequences; `C(M₁)` regular; superset relaxation Eq. (1); Thms 5.3–5.4.
- [Kim–Newborn 1972, IEEE Trans. Comput. C-21(12):1440–1443](https://doi.org/10.1109/T-C.1972.223521) — earliest input-restricted sequential machine simplification (reported).
- [Kupferman–Vardi 1997, CAV, LNCS 1254:36–47](https://www.cs.rice.edu/~vardi/papers/cav971.pdf) — module checking with environment restrictions/incomplete information.
- [Chatterjee–Henzinger–Jobstmann 2008, arXiv:0805.4167](https://arxiv.org/abs/0805.4167) — environment assumptions for synthesis.
- [Alur et al. 2005, TOPLAS 27(4):786–818](https://patricegodefroid.github.io/public_psfiles/toplas2005.pdf) — RSM; Thm 1 (PDS bisimulation), Thm 5 (`O(|A|θ²)`/`O(|A|θ)`), Table I; θ interface parameter.
- [Alur–Yannakakis 2001, TOPLAS 23(3):273–303](https://dblp.uni-trier.de/rec/journals/toplas/AlurY01.html) — HSM model checking (reported).
- [Wąsowski 2004 TR](https://studwww.itu.dk/~wasowski/papers/wasowski_itutr42.pdf) — hierarchical succinctness (reported; fetch failed).
- [Ganardi–Jeż–Lohrey FOCS 2019, arXiv:1902.03568v5](https://arxiv.org/abs/1902.03568) — SLP/tree/top-DAG balancing `O(m)` size, `O(log|w|)` depth.
- [Bille et al. SODA 2011, arXiv:1001.1565](https://arxiv.org/abs/1001.1565) — `O(log N)` random access to grammar-compressed strings.
- [Charikar et al. 2005, IEEE Trans. IT](https://ii.uni.wroc.pl/~aje/WordEq2015/papers/Charikar.pdf) — smallest grammar Theorem 1 (`8569/8568`).
- [Lohrey 2006 SIAM J. Comput. 35(5):1210–1240](https://epubs.siam.org/doi/abs/10.1137/S0097539704445950) — compressed word problems; Cor. 6.7 (PSPACE-complete compressed membership).
- [Lohrey 2012 SLP survey, Gcc 4(2):241–299](https://www.uni-siegen.de/fb12/ti/veroeffentlichungen/12-survey.pdf) — SLP survey (search-level).
- [Maneth–Peternek 2017, arXiv:1704.05254](https://arxiv.org/abs/1704.05254) — SL-HR grammar; `O(|G|)` reachability, `O(|G||α|)` RPQ.
- [Markov–Shi 2008, SIAM J. Comput. 38(3):963–981, arXiv:quant-ph/0511069](https://arxiv.org/abs/quant-ph/0511069) — treewidth `T^{O(1)}exp[O(d)]`; `cc(G)=tw(L(G))` (reported).
- [Quist 2026, arXiv:2605.00106](https://arxiv.org/abs/2605.00106) — MPS↔NEVBDD; TTN↔structured-decomposable circuits.
- [Poon–Domingos 2011, PMLR R9](https://proceedings.mlr.press/r9/poon11a.html); [arXiv:2209.07410](https://arxiv.org/abs/2209.07410) — SPN/arithmetic-circuit tractability; AC tensor networks.
- [Gosper 1984, Physica D 10(1–2):75–80](https://www.sciencedirect.com/science/article/pii/0167278984902513) — HashLife.
- [Natal–Al-saadi 2025, Complex Systems 34(3)](https://content.wolfram.com/sites/13/2025/10/34-3-1.pdf) — CA self-composition `O(n²/log n)` time, `O(n²(log n)³)` space.
- [Neary–Woods, Rule 110 P-completeness](https://tilde.ini.uzh.ch/users/tneary/public_html/NearyWoodsBCRI-04-06.pdf); [Moore, majority-vote P-completeness](https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/6f/e4/6fe4e92e-add6-48d6-8e76-9fdeeea6d4d2/96-08-060.pdf) — CA prediction complexity.
- [Shalizi–Crutchfield 2001, J. Stat. Phys. 104:816–879, arXiv:cond-mat/9907176v2](https://arxiv.org/abs/cond-mat/9907176) — Thm 2, Thm 5, Cor. 2, Eq. 64.
- [Crutchfield–Ellison–Mahoney 2009, PRL 103:094101, arXiv:0902.1209](https://arxiv.org/abs/0902.1209) — Thm 1, crypticity.
- [Littman–Sutton–Singh 2001, NeurIPS](https://papers.neurips.cc/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf); [Boyar et al. 2017 advice survey](https://www.cs.toronto.edu/~bor/2421s21/papers/boyar-survey.pdf); [arXiv:2204.09837](https://arxiv.org/abs/2204.09837) — predictive/advice/prediction-memory context.
- [Tarjan 1985](https://epubs.siam.org/doi/10.1137/0606031) — amortized-complexity term collision.
- [Kolmogorov K(x^n) notes](https://cryptolab.gtisc.gatech.edu/ladha/4510/kolmogorov_hand.pdf); [PostgreSQL PREPARE](https://www.postgresql.org/docs/current/sql-prepare.html); [TU Delft HLS](https://ocw.tudelft.nl/wp-content/uploads/petru-3-1.pdf) — elementary accounting/economics.
- [Buchfuhrer–Umans 2011](https://users.cms.caltech.edu/~umans/papers/BU07.pdf); [MCSP status FOCS 2021](https://ieee-focs.org/FOCS-2021-Papers/pdfs/FOCS2021-5stbVHiOp5jRHWlSl41FkR/205500a427/205500a427.pdf) — minimum formula vs minimum circuit complexity (reported).
- [Wąsowski / Diekert–Rozenberg trace terminology](https://webdoc.sub.gwdg.de/ebook/serien/ah/AIB/2002-10.pdf).

## Rejected / deprioritized

- Generic DFA-minimization tutorials and Hopcroft–Motwani–Ullman textbook excerpts — corroboration of standard facts only (Round 3/4 already cover Moore/Nerode/Hopcroft); not prior for context-constrained costs.
- SEO/encyclopedia hits (Wikipedia Boolean circuit, HashLife GitHub README, NIST potential-function page) — used only as orientation; primary papers cited instead where possible.
- “Amortized analysis” lecture notes (JHU, CMU, Oxford MFPS) — different sense of amortized; flagged as collision, not evidence.
- Query-compilation/prepared-statement vendor docs and HLS tool docs — engineering context only, no theorem; deprioritized for formal claims.
- Sum-product-max / MAP-SPN papers — tractability details not needed.
- Sensor-placement hardness, graph-tensor special cases, and OpenAI \(9/4\)/tripod conditional material — not re-audited here; Round-3/4 caveats still apply.
- Search-engine AI summaries without a located primary page (e.g., “state assignment NP-complete by Hartmanis”) — recorded as unresolved rather than cited.

## Next steps

1. **Lock the accounting and quantifiers.** State exactly what `M_program` contains (controls, transition/output functions, encoders/decoders, interface maps), what `M_state` contains (state register bits? per-region state? shared state?), units (bits/gates/entries), offline compile cost vs online lookup, and whether state is shared across copies. Check against Valdats Thm 4.2 so the claim is not “state minimization minimizes program bits”.
2. **Position the trace-language theorem against Wang–Brayton Eq. (1) and Kim–Newborn 1972.** Prove monotonicity as residual-set inclusion, state the per-time-alphabet bound as the `E = Σ′₁×…×Σ′_t` special case of the superset relaxation, and cite the synthesis lineage explicitly. Then produce the smallest same-per-time-alphabet/different-trace-language witnesses (finite-state and CA), with exact coupled trajectories and interface bits.
3. **Verify remaining primary texts.** Lohrey 2012 survey exact theorem numbers (compressed word problem for finite monoids; compressed membership), Alur–Yannakakis 2001 TOSEM full text, Wąsowski 2004, Kim–Newborn 1959/1972 originals, Lin–Touati–Newton 1990, Maneth–Peternek journal theorem number, `cc(G)=tw(L(G))` in arXiv:quant-ph/0511069, state-assignment NP-hardness primary citation.
4. **For hierarchy/SLP lanes.** Compare directly to RSM `O(nθ²)`/`O(nθ)` (θ = entries/exits) and to SLP random-access/reachability costs; define residual interface cost and report both compressed size and query/update cost; include a hard query or a negative case (cf. Lohrey Cor. 6.7) so “without expansion” is not oversold.
5. **For tensor/DAG lanes.** Position as arithmetic circuits/knowledge compilation; use Quist (2026) correspondences (MPS↔NEVBDD, TTN↔structured-decomposable) and treewidth contraction costs; avoid claiming a new representation class without a separation.
6. **For CA spacetime.** Compare to HashLife (no worst-case) and Natal–Al-saadi (2025) time–memory tradeoff; report exact achieved compression ratios and per-query cost, and note P-completeness limits.
7. **For predictability.** Use `E ≤ C_μ`, `C_μ = E + χ`, `C_μ = E = log₂ p` (periodic) as the rigorous anchor; if claiming state-count substitution, prove the bridge from Shannon bits to states/bits/control memory.
8. **Formalization.** Keep the Lean scope narrow (one identity/inequality/monotonicity/size bound); check the Round-5 Lean statements against the exact hypotheses recorded here, especially PH-conditionality and `θ` interface dependence.

## Residual risks

- Search-based “no exact prior” judgements; the input-restrictions/synthesis and knowledge-compilation/TN literatures are dense and may contain a closer theorem than found.
- Several key claims rest on search-level/abstract evidence (Kim–Newborn 1972; Lohrey survey details and Cor. 6.7; Wąsowski 2004; Alur–Yannakakis 2001 full text; `cc(G)=tw(L(G))`; Maneth–Peternek theorem number; state-assignment hardness; MCSP/Σ₂P distinction).
- Valdats Thm 3.1 inequality punctuation was read from extraction context; verify against the EPTCS version before quoting verbatim.
- Novelty of the Round-5 contributions is narrow and vulnerable to “elementary accounting / known monotonicity / standard grammar compression” objections; the burden is on the exact witnesses, exact thresholds, and formalization.
- No proof-assistant runs were performed in this lane; formalization status statements are “not found” rather than “does not exist”.
