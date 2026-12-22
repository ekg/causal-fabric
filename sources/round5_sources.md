# Lane 9 — Round 5 structured source ledger

Structured entries: exact version, theorem/definition numbers and hypotheses, URL, what was actually read (direct vs reported), corrections/version notes, formalization scope. Claim rows: `sources/round5_claims.tsv`. Narrative: `sources/round5_findings.md`.

Legend: **Direct** = read in extracted primary text; **Reported** = abstract/metadata/search snippet only; **Inference** = this lane's derivation.

---

## A. Amortized/shared-program accounting, MDL, state encoding, circuits, decision diagrams

### R5-S01 — Valdats, Boolean Circuit Complexity of Regular Languages
- **Citation/version:** Maris Valdats, “Boolean Circuit Complexity of Regular Languages,” arXiv:1405.5611v1 (22 May 2014); Proceedings AFL 2014, EPTCS 151, 2014, pp. 342–354; DOI 10.4204/EPTCS.151.24.
- **URL:** https://arxiv.org/abs/1405.5611 ; PDF https://arxiv.org/pdf/1405.5611
- **Read:** Direct (full PDF extracted).
- **Objects:** DFA `(Q, Σ, δ, q0, F̃)`; BC-complexity = minimum over state encodings `(F, G)` (Boolean circuits for transition and acceptance, `b_Q` state register bits) of `|F|+|G|`-type circuit/bit cost.
- **Exact statements:**
  - Thm 3.1: for `|Σ| = k ≥ 2`, any `s`-state DFA: `⌈log s⌉ ≤ C_BC(A) ≤ (k−1)s`; for `|Σ|=1`: `⌈log s⌉ ≤ C_BC(A) ≤ s log s`. (Inequality punctuation garbled in extraction; upper forms read from proof text.)
  - Thm 3.2: Shannon-function language `L_Sh` with state complexity `≤ 2^n` has BC-complexity `≥ 2^n/n²` (i.e. `s/(log s)²`).
  - Thm 3.3 (“Shannon effect”): for any `ε>0`, `|A((1−ε)(k−1)s)|/|A_s| → 0`; unary `(1−ε)s log s`.
  - Thm 4.2: if poly `p` with `C_BC(M(L)) < p(C_BC(L))` for all regular `L`, then `PSPACE ⊆ P/Poly`. Hence state minimization can increase circuit complexity superpolynomially; allowing equivalent states can keep circuit complexity small.
- **Open statement:** “it is not known if minimal encodings are always optimal” (end of paper).
- **Hypotheses/scope:** deterministic finite automata, single state encoding optimized, Boolean circuit model; no interface/environment; no shared program across copies.
- **Formalization scope:** none found.
- **Use in Round 5:** strongest prior for “state-minimal ≠ program-minimal”; also a counterweight for small-`n` accounting where a non-minimal-state representation may have smaller program bits.

### R5-S02 — Darwiche & Marquis, A Knowledge Compilation Map
- **Citation/version:** Adnan Darwiche, Pierre Marquis, JAIR 17 (2002) 229–264.
- **URL:** https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume17/darwiche02a.pdf
- **Read:** Direct (full PDF extracted).
- **Exact statements:**
  - Def. 2.1: NNF sentence = rooted **directed acyclic graph**; leaf labels true/false/`X`/`¬X`; internal ∧/∨ arbitrary fan-in; **size = number of DAG edges**; height defined.
  - Succinctness ordering (Fig. 5, Table 3): `DNNF < d-DNNF < FBDD < OBDD < OBDD< < MODS`; DNNF most succinct among target languages except PI (DNNF vs PI unknown). Table 3 footnote: `*` results hold unless the polynomial hierarchy collapses.
  - Sec. 4: “the succinctness of the language must be balanced against the set of queries and transformations that it supports in polytime.”
- **Hypotheses/scope:** propositional functions over `PS`; ignores per-instance execution count, interfaces, or state.
- **Formalization scope:** none found.
- **Use:** prior art for compiled decision diagrams/circuits and compile-once/query-many tradeoff; caution on conditional succinctness.

### R5-S03 — Bryant, Symbolic Boolean Manipulation with OBDDs
- **Citation/version:** R. E. Bryant, “Symbolic Boolean Manipulation with Ordered Binary-Decision Diagrams,” ACM Computing Surveys 24(3) (1992) 293–318 (survey PDF).
- **URL:** https://cse.usf.edu/~haozheng/lib/verification/bdd-smc/bryant92-bdd.pdf
- **Read:** Reported (search-level summary).
- **Content:** OBDD canonical for fixed variable order; same function can be polynomial under one order and exponential under another; some functions (e.g. bit-level multiplication) exponential under every order.
- **Formalization scope:** none found.
- **Use:** decision-diagram size is representation/order-dependent; supports “compiled program bits ≠ state count”.

### R5-S04 — State assignment / state encoding hardness
- **Citation/version:** “HARD: A hypercube embedding algorithm for state assignment of finite state machines,” Integration (2001) — URL https://www.sciencedirect.com/science/article/abs/pii/S0045790601000295 ; Bader et al., “A Parallel State Assignment Algorithm for Finite State Machines,” LNCS 3296 (2004) — https://davidbader.net/publication/2004-bm/2004-bm.pdf
- **Read:** Reported (abstract/snippet only).
- **Content:** state assignment is an NP-hard optimization; hypercube-embedding formulation reported NP-complete; encoding affects area/timing.
- **Correction/unresolved:** an initial hypothesis that Hartmanis–Stearns proved NP-completeness of binary state assignment was **not verified**; do not cite Hartmanis–Stearns for NP-completeness without a primary check. Hartmanis–Stearns’ 1965 lecture text was only seen in search results (https://www3.risc.jku.at/people/schreine/courses/compcomp/HartmanisStearns1965.pdf).
- **Formalization scope:** none found.

### R5-S05 — Tarjan, Amortized Computational Complexity
- **Citation/version:** R. E. Tarjan, “Amortized Computational Complexity,” SIAM J. Algebraic Discrete Methods (1985); DOI 10.1137/0606031.
- **URL:** https://epubs.siam.org/doi/10.1137/0606031
- **Read:** Reported (metadata + NIST/lecture definitions).
- **Content:** potential method `ĉ_i = c_i + Φ(D_i) − Φ(D_{i−1})`; telescoping total bound. **Different concept** from shared-program setup cost.
- **Use:** terminology collision; do not call `M_program + n M_state` “amortized” without qualification.

### R5-S06 — Elementary accounting: Kolmogorov repeated strings, MDL, query compilation, HLS resource sharing
- **Citations/URLs:**
  - Kolmogorov `K(x^n) ≤ K(x)+K(n)+O(1)` (lecture notes): https://cryptolab.gtisc.gatech.edu/ladha/4510/kolmogorov_hand.pdf
  - Rissanen 1978, “Modeling by shortest data description,” DOI 10.1016/0005-1098(78)90005-5 (Round 4).
  - Grünwald MDL tutorial: https://ndl.ethernet.edu.et/bitstream/123456789/49701/1/Peter%20D.%20Grunwald_2005.pdf (Round 4).
  - PostgreSQL PREPARE (plan amortization): https://www.postgresql.org/docs/current/sql-prepare.html
  - TU Delft HLS chapter, resource sharing (mux/control overhead; area–time tradeoff): https://ocw.tudelft.nl/wp-content/uploads/petru-3-1.pdf
  - MDL automata-learning paper (title: “Inference of regular languages using model simplicity”): https://www.researchgate.net/publication/3890035_Inference_of_regular_languages_using_model_simplicity (reported)
- **Read:** Direct for Kolmogorov bound statement (search snippet/notes); standard/reported for MDL and engineering economics.
- **Content:** `K(x^n)` grows only `+log n`; two-part code `L(M)+L(D|M)`; break-even `N > C/S`; HLS shares functional units at cost of mux/control and possible latency.
- **Hypotheses/scope:** none formal for the Round-5 `M_total(n)`; no theorem with interface/encoder bits.
- **Use:** prior accounting principles; the exact threshold model remains unclaimed prior art (search-based).

### R5-S07 — Minimum equivalent formula vs minimum circuit size (reported)
- **Citations/URLs:** Buchfuhrer–Umans 2011, “The Complexity of Minimum Equivalent Formula,” https://users.cms.caltech.edu/~umans/papers/BU07.pdf ; MCSP status (FOCS 2021 note): https://ieee-focs.org/FOCS-2021-Papers/pdfs/FOCS2021-5stbVHiOp5jRHWlSl41FkR/205500a427/205500a427.pdf ; Ilango et al. FSTTCS 2015 “On the NP-Completeness of the Minimum Circuit Size Problem”: https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FSTTCS.2015.236
- **Read:** Reported (search snippets).
- **Content:** minimum equivalent formula variants are `Σ₂P`-complete (unrestricted depth under Turing reductions); standard MCSP (truth table + size bound) is in NP and its NP-completeness is open. Do not conflate.
- **Use:** caution for “compiled circuit minimization is hard” claims.

---

## B. Input-process-constrained / trace-language minimization and environment abstraction

### R5-S08 — Kim & Newborn, Simplification of Sequential Machines with Input Restrictions
- **Citation/version:** Joonki Kim, Monroe M. Newborn, IEEE Transactions on Computers C-21(12):1440–1443, Dec 1972; DOI 10.1109/T-C.1972.223521.
- **URL:** https://doi.org/10.1109/T-C.1972.223521 (also cited as [22] in Wang–Brayton ERL M95/42).
- **Read:** Reported (abstract-level/search; not full text).
- **Content:** simplification procedure for a sequential machine when the input comes from another machine that cannot generate some input sequences (impossible input sequences).
- **Hypotheses/scope:** flow-table simplification; input restrictions generated by a driving machine; no interface-cost or CA treatment.
- **Formalization scope:** none found.
- **Correction:** cited in ERL M95/42 as “J. Kim and M. M. Newborn, The Simplification of Sequential Machines With Input Restrictions, IEEE Transactions on Computers, pp. 1440–1443, December 1972”; exact theorem numbering unverified.

### R5-S09 — Wang & Brayton, Logic Optimization of FSM Networks Using Input Don’t Care Sequences
- **Citation/version:** Huey-Yih Wang, Robert K. Brayton, Memorandum No. UCB/ERL M95/42, 8 June 1995, Electronics Research Laboratory, UC Berkeley.
- **URL:** https://www2.eecs.berkeley.edu/Pubs/TechRpts/1995/Archive/ERL-95-42.pdf
- **Read:** Direct (full PDF extracted; key quotes and theorems).
- **Exact content:**
  - Cascade `M₁ → M₂`; `C(M₁)` = set of output sequences produced by `M₁`, “a regular language over alphabet `I₂`”.
  - “Output sequences not generated by `M₁` are input don’t care sequences to `M₂`.”
  - Eq. (1): any regular `C` with `C(M₁) ⊆ C ⊆ I₂*` gives a feasible subset of input don’t-care sequences (conservative superset relaxation).
  - Lemma 5.1/5.2; **Theorem 5.3**: stuck-at fault `f` in `M₂` is redundant w.r.t. input sequences `C(A)` iff redundant in `M₁ → M₂` (with `L(A)=C(M₁)`).
  - **Theorem 5.4**: if `C(M₁°) = C(M₁′°)` (same output-sequence language), `f` redundant in `M₁→M₂` iff in `M₁′→M₂`.
  - Notes worst-case exponential subset construction NFA→DFA; approximations used to control state explosion; “non-deterministic FSM ... e.g. an abstract description of the environment”.
- **Hypotheses/scope:** sequential synthesis, don’t-care optimization/redundancy; language-level input restriction; no minimum realization theorem stated as such.
- **Formalization scope:** none found.
- **Use:** direct prior for trace language `C(M₁)`, superset/alphabet relaxation as upper bound (monotonicity direction), language-determined equivalence; and the classic same-language/different-driver interchangeability (Thm 5.4).

### R5-S10 — Sequential don’t cares (Lin–Touati–Newton)
- **Citation/version:** Bill Lin, Hervé Touati, A. Richard Newton, “Don’t Care Minimization of Multi-Level Sequential Logic Networks,” ICCAD 1990, pp. 2–5.
- **URL:** https://citeseerx.ist.psu.edu/document?doi=c550df711df03d5c8816de2d9b627ca96f5abcd5&repid=rep1&type=pdf
- **Read:** Reported (search snippet; not fetched).
- **Content:** sequential don’t-care sets computed with BDD-based state-space methods.
- **Use:** establishes “sequential don’t cares” as a distinct, older notion; supports temporal-correlation prior art.

### R5-S11 — Kupferman & Vardi, Module Checking Revisited
- **Citation/version:** Orna Kupferman, Moshe Y. Vardi, “Module Checking Revisited,” CAV 1997, LNCS 1254, pp. 36–47.
- **URL:** https://www.cs.rice.edu/~vardi/papers/cav971.pdf
- **Read:** Direct (abstract + introduction extracted).
- **Exact content:** module checking checks an open system against all environments; this paper extends to (i) environment has incomplete information (internal variables not readable), (ii) **assumptions** restrict the environments considered (“only with respect to these that meet some restriction”). Results: for universal temporal logics (LTL, ∀CTL, ∀CTL*) module checking with incomplete information coincides with module checking and model checking; for non-universal (CTL, CTL*) it is harder than module checking which is harder than model checking. (Search-level: EXPTIME/2EXPTIME-completeness for incomplete-info cases.)
- **Hypotheses/scope:** finite structures, temporal-logic verification, all-environment quantification restricted by assumptions; not minimization/cost.
- **Formalization scope:** none found.
- **Use:** prior for environment as restricted trace/assumption object and for the fact that changing the environment abstraction changes problem difficulty; justifies treating environment assumptions as first-class (trace language vs per-time).

### R5-S12 — Chatterjee, Henzinger, Jobstmann, Environment Assumptions for Synthesis
- **Citation/version:** Krishnendu Chatterjee, Thomas A. Henzinger, Barbara Jobstmann, “Environment Assumptions for Synthesis,” arXiv:0805.4167 (2008); CONCUR 2008.
- **URL:** https://arxiv.org/abs/0805.4167
- **Read:** Reported (abstract/search).
- **Content:** given unrealizable `φ`, construct assumption `ψ` on environment behavior so `ψ → φ` realizable; safety + fairness/liveness constraints on synthesis game.
- **Use:** prior for environment assumptions as automata/constraints; adjacent to trace-language environments.

### R5-S13 — Environment-relative minimization (Round 4 recap; not re-fetched)
- **Sources:** Ghica–Al-Zobaidi 2012 (https://arxiv.org/abs/1212.3878), Graf–Steffen–Lüttgen 1996 (https://www.swt-bamberg.de/luettgen/publications/pdf/FAC1996long.pdf), Bustan–Grumberg 2001 (https://orna.cswp.cs.technion.ac.il/wp-content/uploads/sites/72/2022/12/FMICS01-modular.pdf), Su–Wonham 2004.
- **Read:** Round 4 direct/reported as logged.
- **Use:** environment-relative minimization itself is prior art; Round 5 novelty must be exact quantifier/cost unit.

### R5-S14 — Transducer minimization / restricted domain (reported)
- **Citation/version:** Mehryar Mohri, “Minimization algorithms for sequential transducers,” Theoretical Computer Science 234 (2000) 177–201 (https://www.sciencedirect.com/science/article/pii/S0304397598001157); symbolic transducer minimization (CAV 2017) https://www.microsoft.com/en-us/research/wp-content/uploads/2017/05/cav17paper.pdf
- **Read:** Reported (search snippets).
- **Content:** subsequential transducer minimization requires normalization/pushing; restricting the domain is a product with a DFA for the domain; state equivalence is residual-function equivalence on allowed suffixes, not standard DFA state equivalence.
- **Use:** nearest automata-theoretic prior for domain-restricted (trace-language) minimization; supports that the quotient construction is standard.

### R5-S15 — Mazurkiewicz traces (terminology collision)
- **Citation/version:** V. Diekert, G. Rozenberg (eds.), *The Book of Traces* (1995); Mazurkiewicz, “Introduction to Trace Theory”; overview in AIB 2002-10 (https://webdoc.sub.gwdg.de/ebook/serien/ah/AIB/2002-10.pdf).
- **Read:** Reported (search snippets).
- **Content:** dependence alphabet `(Σ, D)`; trace = word modulo swapping adjacent independent actions; trace language = set of traces.
- **Use:** terminology collision only; not evidence for Round-5 environment claims.

### R5-S16 — Register-automata Myhill–Nerode (peripheral)
- **Citation/version:** “A Myhill-Nerode theorem for register automata and symbolic trace languages,” TCS 2022 (https://www.sciencedirect.com/science/article/pii/S0304397522000287).
- **Read:** Search-level only.
- **Use:** shows “trace language” also used for symbolic/register automata; deprioritized.

---

## C. Hierarchical / recursive state machines and transducers

### R5-S17 — Alur, Benedikt, Etessami, Godefroid, Reps, Yannakakis, Analysis of Recursive State Machines
- **Citation/version:** ACM Transactions on Programming Languages and Systems 27(4):786–818, July 2005 (ACM 0164-0925/05/0700-0786).
- **URL:** https://patricegodefroid.github.io/public_psfiles/toplas2005.pdf (also https://www.cis.upenn.edu/~alur/toplas2005.pdf)
- **Read:** Direct (TeX extracted).
- **Exact statements:**
  - RSM = set of component machines; each has nodes (atomic states), boxes (mapped to components), **entry and exit nodes**; recursion → infinite global state space behaving like a pushdown system.
  - **Theorem 1:** every PDS is bisimilar to an RSM and vice versa; every context-free system is bisimilar to a single-exit RSM and vice versa.
  - **Theorem 5:** all predicates `R_i` computed in time `O(|A|θ²)` and space `O(|A|θ)` (more precisely time `O(eθ+vθ²)`, space `O(e+vθ)`).
  - **θ definition:** `θ = max_i d_i`, `d_i = min(#entries, #exits)` of component `A_i`.
  - Abstract: reachability and cycle detection `O(nθ²)` time, `O(nθ)` space; linear-time temporal-logic model checking same complexity; CTL* bound linear in model size only for **single-exit** RSMs.
  - **Table I** (RSMs without recursion, from Alur–Yannakakis 2001; fixed formula size): Restricted Single-exit — Reachability Linear, Cycle Detection Linear, LTL Linear, CTL Linear; Restricted Multiple-exit — Linear, Linear, Linear, PSPACE.
  - Text: “Alur and Yannakakis [2001] also showed that CTL model checking is also PSPACE-complete in the size of the formula for any fixed restricted RSM.”
- **Hypotheses/scope:** finite components, recursion allowed; complexity in `n` and `θ`; no cost model for state memory or shared program across copies; no outputs/transducer minimization.
- **Formalization scope:** none found.
- **Use:** primary prior for hierarchical compact program + interface parameter + verification without expansion; direct analog of “program size + residual interface cost”.

### R5-S18 — Alur & Yannakakis, Model Checking of Hierarchical State Machines
- **Citation/version:** ACM TOPLAS 23(3):273–303 (2001); DOI 10.1145/503502.503503; DBLP https://dblp.uni-trier.de/rec/journals/toplas/AlurY01.html
- **Read:** Reported (search/abstract; Nokia page HTTP 403; full text not fetched).
- **Content:** avoids flattening hierarchical machines (exponential blow-up); polynomial-time for linear-time requirements; branching-time algorithms with matching lower bounds (per Nokia abstract); complexity as tabulated in R5-S17 Table I and formula-size CTL PSPACE result.
- **Formalization scope:** none found.
- **Use:** HSM prior; cite complexity via RSM Table I to avoid summarizing ambiguously.

### R5-S19 — Wąsowski, On Succinctness of Hierarchical State Diagrams in Absence of Message Passing
- **Citation/version:** Andrzej Wąsowski, IT University of Copenhagen technical report (ITU TR 2004), https://studwww.itu.dk/~wasowski/papers/wasowski_itutr42.pdf ; record https://en.itu.dk/Research/Research-resources/Technical-Reports/Technical-Reports-Archive/2004/Succinctness-of-Hierarchical-State-Diagr
- **Read:** Reported (search snippets; fetch returned HTTP 503).
- **Content:** flattening hierarchical state diagrams without message passing can require superpolynomial (subexponential) growth; with message passing in the flat target, polynomial flattening becomes possible.
- **Formalization scope:** none found.
- **Use:** prior for hierarchy as genuine compression (not just notation), with caveats on degree of blow-up.

### R5-S20 — Recursive Markov chains / recursive probabilistic systems
- **Citation/version:** Kousha Etessami, Mihalis Yannakakis, “Model Checking of Recursive Probabilistic Systems,” ACM TOCL 2012, https://homepages.inf.ed.ac.uk/kousha/etessami_yannakakis_model_checking_rmcs_acm_tocl_2012.pdf ; “Checking LTL Properties of Recursive Markov Chains,” QEST 2005, https://www.pure.ed.ac.uk/ws/files/14029184/qest05_final.pdf
- **Read:** Reported (abstracts/search).
- **Content:** RMC = finite-state probabilistic components with recursive calls; ω-regular properties; QEST’05 reports polynomial-space for qualitative, exponential in LTL formula, EXPTIME-complete.
- **Use:** prior for hierarchical probabilistic models and complexity of analysis without expansion; peripheral.

### R5-S21 — Hierarchical/recursive transducers (nearest)
- **Citations/URLs:** Streaming tree transducers (Alur, D’Antoni, JACM): https://cseweb.ucsd.edu/~ldantoni/papers/jacm-stt.pdf ; Visibly pushdown transducers: https://www.sciencedirect.com/science/article/pii/S0022000018306007 (also arXiv:1311.5571).
- **Read:** Reported (abstract/search).
- **Content:** nested-word encodings; VPT reads call/return symbols determining stack pushes/pops and emits output; STT adds variables, characterizes MSO-definable tree transductions.
- **Use:** prior for hierarchical/stack-structured transducers; no “minimal recursive transducer with interface cost” theorem found.

---

## D. Straight-line programs / grammar compression

### R5-S22 — Lohrey, Algorithmics on SLP-compressed strings: a survey
- **Citation/version:** Markus Lohrey, “Algorithmics on SLP-compressed strings: A survey,” Groups, Complexity, Cryptology 4(2):241–299 (2012); DOI 10.1515/gcc-2012-0016.
- **URL:** https://www.uni-siegen.de/fb12/ti/veroeffentlichungen/12-survey.pdf (PDF fetch failed “Invalid PDF structure”; search snippets used)
- **Read:** Reported/search-level.
- **Content:** SLP = acyclic grammar generating one string; exponential compression; covers equality, pattern matching, membership, random access, LZ relations (composition systems), word equations; a composition system can be converted to SLP in polynomial time; for finite monoids compressed word problem polynomial-time; other monoids harder.
- **Correction:** exact theorem numbers not extracted from survey; do not cite specific survey theorem numbers without re-fetch.

### R5-S23 — Lohrey, Word Problems and Membership Problems on Compressed Words
- **Citation/version:** SIAM Journal on Computing 35(5):1210–1240 (2006); DOI 10.1137/S0097539704445950.
- **URL:** https://epubs.siam.org/doi/abs/10.1137/S0097539704445950
- **Read:** Reported (abstract + search snippet of Cor. 6.7).
- **Content:** compressed word problem for finitely presented monoids; **Corollary 6.7** reported: fixed deterministic (linear) language with PSPACE-complete compressed membership.
- **Use:** hardness counterweight to “evaluate compressed without expansion”.

### R5-S24 — Ganardi, Jeż, Lohrey, Balancing Straight-Line Programs
- **Citation/version:** FOCS 2019, pp. 1169–1183; arXiv:1902.03568v5 (1 Jul 2020).
- **URL:** https://arxiv.org/abs/1902.03568
- **Read:** Direct (abstract extracted).
- **Exact content:** SLP (context-free grammar producing one string) of size `m` can be transformed in linear time into a grammar of size `O(m)` with unique derivation tree depth `O(log|w|)`; similar for **top DAGs** and **forest SLPs**; derived from a meta theorem reducing depth of algebraic circuits over an algebra with a finite base property to `O(log n)` with constant multiplicative size increase (`n` = size of unfolding).
- **Formalization scope:** none found.
- **Use:** prior for rebalancing grammar/DAG compressed representations → shallow dependencies for evaluation; composition/rewrite prior.

### R5-S25 — Charikar et al., The Smallest Grammar Problem
- **Citation/version:** Moses Charikar, Eric Lehman, April Lehman, Ding Liu, Rina Panigrahy, Manoj Prabhakaran, Amit Sahai, abhi shelat, IEEE Transactions on Information Theory (2005); PDF https://ii.uni.wroc.pl/~aje/WordEq2015/papers/Charikar.pdf
- **Read:** Direct (PDF extracted).
- **Exact content:**
  - **Theorem 1:** no polynomial-time algorithm for the smallest grammar problem with approximation ratio `< 8569/8568` unless `P=NP` (reduction from bounded-degree vertex cover).
  - Upper bounds: `O(log³ n)` and `O(log(n/m*))`; `O(n^{1/2})` for LZ78, Bisection, Sequential, Longest Match, Greedy, RePair.
  - Second hardness: approximation within `o(log n / log log n)` would require progress on a computational-algebra problem (Sec. V-C).
- **Hypotheses/scope:** string SLP, one string, CFG size.
- **Formalization scope:** none found.
- **Use:** “finding the smallest grammar/DAG is hard”; compression ratios must be achieved constructions, not optima.

### R5-S26 — Bille et al., Random Access to Grammar-Compressed Strings
- **Citation/version:** SODA 2011, DOI 10.1137/1.9781611973082.30 (arXiv:1001.1565); journal: “Random Access to Grammar-Compressed Strings and Trees,” SIAM J. Comput. (2015), DOI 10.1137/130936889.
- **URL:** https://arxiv.org/abs/1001.1565
- **Read:** Reported (search/abstract).
- **Content:** `O(log N)` random access to length-`N` string from grammar size `n`, `O(n)` space; substring `O(log N + m)`; extended to trees.
- **Use:** “query without expansion” prior with explicit query cost.

### R5-S27 — Maneth & Peternek, Grammar-Based Graph Compression
- **Citation/version:** arXiv:1704.05254v1 (18 Apr 2017); journal *Information Systems* (2017), https://www.sciencedirect.com/science/article/abs/pii/S0306437917301680 ; preliminary: “Compressing Graphs by Grammars,” ICDE 2016.
- **URL:** https://arxiv.org/abs/1704.05254
- **Read:** Direct (abstract extracted) + Reported (search snippet for theorem number).
- **Content:** SL-HR (straight-line hyperedge replacement) grammar; graph compressed recursively by repeated substructures; **reachability between two nodes in `O(|G|)`** (abstract: linear time); **regular path queries `O(|G||α|)`** (abstract: quadratic); journal abstract: “speed-ups proportional to compression ratio”. Preliminary ICDE 2016 version states reachability as **Theorem 6** (search snippet).
- **Version correction:** theorem numbering differs between ICDE 2016 and journal; cite version explicitly.
- **Use:** prior for query evaluation on grammar-compressed structures without expansion, with per-query cost; also for trees/strings “SL-HR grammars do not allow stronger tree or string compression than existing straight-line tree/string grammars” (Theorem 6 in the journal, per snippet — note the numbering collision/different theorem).

### R5-S28 — Tree grammar compression
- **Citations:** “Balancing Straight-Line Programs” (R5-S24, top DAGs/FSLPs); “Analysis of Grammar-Based Tree Compression” thesis https://noah.nrw/ubsihs/download/pdf/3557910 ; “Grammar-based compression of unranked trees” arXiv:1802.05490; “FO-Query Enumeration over SLP-Compressed Structures of Bounded Degree,” MFCS 2025 https://mlschmid.de/MFCS_2025.pdf
- **Read:** Reported (search snippets).
- **Content:** tree SLPs / top DAGs / forest SLPs; DAG compression merges identical complete subtrees; TSLPs can reuse contexts with holes and can be smaller than minimal DAG (reported, exact separation not read); FO enumeration on compressed bounded-degree structures.
- **Use:** prior for trees; flag exponential-separation claim as unverified.

---

## E. DAG-shared tensor networks

### R5-S29 — Markov & Shi, Simulating quantum computation by contracting tensor networks
- **Citation/version:** SIAM Journal on Computing 38(3):963–981 (2008); DOI 10.1137/050644756; arXiv:quant-ph/0511069v7.
- **URL:** https://arxiv.org/abs/quant-ph/0511069
- **Read:** Direct (abstract extracted) + Reported (CiteseerX snippet for `cc(G)=tw(L(G))`).
- **Content:** circuit with `T` gates and treewidth `d` simulated deterministically in `T^{O(1)} exp[O(d)]`; polynomial if `d = O(log T)`; one-way computation small-treewidth graph randomized simulation. Reported: contraction complexity `cc(G)=tw(L(G))` (line graph); paper notes treewidth NP-hardness for that line-graph class was not established in their discussion.
- **Use:** prior for contraction cost = treewidth-type cost, not a DAG-sharing theorem.

### R5-S30 — Tensor networks ↔ circuits / knowledge compilation
- **Citations:**
  - Arend-Jan Quist, “From Tensor Networks to Tractable Circuits, and back,” arXiv:2605.00106v1 (30 Apr 2026), https://arxiv.org/abs/2605.00106
  - “Arithmetic circuit tensor networks, multivariable function representation, and high-dimensional integration,” arXiv:2209.07410 (2022), https://arxiv.org/abs/2209.07410
  - Poon & Domingos, “Sum-Product Networks: A New Deep Architecture,” PMLR R9 (2011), https://proceedings.mlr.press/r9/poon11a.html
- **Read:** Direct abstract (Quist; arXiv:2209.07410); Reported (SPN conditions).
- **Content:** Quist: matrix product states/tensor trains coincide with nondeterministic edge-valued decision diagrams; tree tensor networks correspond exactly to structured-decomposable circuits; canonicity/tractability transfer both ways. SPN: complete sums + decomposable products → inference linear in circuit size. AC tensor networks: arithmetic-circuit representation of tensor networks (abstract-level).
- **Use:** prior art for DAG-sharing; “DAG-shared tensor network” is arithmetic-circuit/knowledge-compilation size and contraction-order cost.

### R5-S31 — Sum-product networks / arithmetic circuits baseline (reported)
- **Citations:** Poon–Domingos PMLR 2011; IJCAI 2016 “Sum-Product-Max Networks” https://ijcai.org/proceedings/2016/264
- **Read:** Reported.
- **Content:** tractable evaluation linear in circuit size; compiling general Bayesian network may blow up exponentially; MAP needs extra properties.
- **Use:** baseline for “compiled circuit size vs query tractability”.

---

## F. Grammar-compressed dynamics / spacetime

### R5-S32 — Gosper, Exploiting regularities in large cellular spaces
- **Citation/version:** R. Wm. Gosper, Physica D: Nonlinear Phenomena 10(1–2):75–80, January 1984; DOI 10.1016/0167-2789(84)90251-3.
- **URL:** https://www.sciencedirect.com/science/article/pii/0167278984902513 ; PDF https://gwern.net/doc/cs/cellular-automaton/1984-gosper.pdf
- **Read:** Reported (metadata + search description of HashLife; full PDF not text-extracted).
- **Content:** HashLife: canonicalized quadtree of macro-cells (shared identical nodes) + memoized evolution; jumps generations in powers of two; known to be workload-sensitive (little reuse on chaotic patterns). No worst-case time/space bound.
- **Use:** primary prior for compressed CA spacetime; must be cited by any Round-5 spacetime compression claim.

### R5-S33 — Natal & Al-saadi, Fast Simulation of Cellular Automata by Self-Composition
- **Citation/version:** Joseph Natal, Oleksiy Al-saadi, “Fast Simulation of Cellular Automata by Self-Composition,” Complex Systems 34(3) (2025), article 1; https://content.wolfram.com/sites/13/2025/10/34-3-1.pdf
- **Read:** Direct (PDF extracted abstract).
- **Exact content:** compose the local rule with itself (composite radius ∝ log n); generation `n` computed in `O(n²/log n)` time with `O(n² (log n)³)` space, versus `O(n²)` naïve — an explicit time–memory tradeoff; experiments for rule 30.
- **Use:** recent prior for composed/compressed dynamics without expansion; shows tradeoff and that worst-case speedup is polynomial.

### R5-S34 — CA prediction P-completeness
- **Citations:** Turlough Neary, Damien Woods, “P-completeness of cellular automaton Rule 110,” BCRI-04-06 (https://tilde.ini.uzh.ch/users/tneary/public_html/NearyWoodsBCRI-04-06.pdf); Cristopher Moore, “Majority-vote cellular automata, Ising dynamics, and P-completeness,” SFI 96-08-060 (https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/6f/e4/6fe4e92e-add6-48d6-8e76-9fdeeea6d4d2/96-08-060.pdf)
- **Read:** Reported (abstracts/search).
- **Content:** Rule 110 prediction P-complete with `t` unary; majority-vote CAs P-complete in ≥3D; in P by direct simulation.
- **Use:** limits on general CA compression; no polynomial speedup for arbitrary rules/inputs.

---

## G. Predictability / causal states / excess entropy

### R5-S35 — Shalizi & Crutchfield, Computational Mechanics: Pattern and Prediction, Structure and Simplicity
- **Citation/version:** J. Stat. Phys. 104 (2001) 816–879; arXiv:cond-mat/9907176v2 (19 Jun 2000).
- **URL:** https://arxiv.org/abs/cond-mat/9907176
- **Read:** Direct (full PDF extracted; theorem statements).
- **Exact statements:**
  - **Theorem 2 (Causal States Are Minimal):** for all prescient rivals `R̂`, `C_μ(R̂) ≥ C_μ(S)`.
  - **Theorem 5 (The Bounds of Excess):** `E ≤ C_μ`, equality iff `H[S | →S] = 0`; proof `E = I[→S;S]`.
  - **Corollary 2:** for all prescient rivals `R̂`, `E ≤ H[R̂]`.
  - **Eq. (64):** for finite-`R` block-Markovian sources, `C_μ = E + R h_μ`; periodic processes: `C_μ = E = log₂ p` (period `p`).
  - Definitions: causal states = equivalence classes of histories by future conditional distribution; `C_μ = H[S]` statistical complexity; `E = I[→S;←S]` excess entropy (also “predictive information”, “stored information”, “effective measure complexity”); prescient rival = any state partition achieving `H[→S^L | R] = H[→S^L | ←S]` for all `L`.
- **Hypotheses/scope:** stationary stochastic processes, entropy-based; no finite-automaton state count or control cost; predicts future law not task-restricted behavior.
- **Formalization scope:** none found.
- **Use:** closest rigorous “predictability substitutes for memory” (`E ≤ C_μ`, periodic equality); but it is Shannon information, not state count.

### R5-S36 — Crutchfield, Ellison, Mahoney, Time’s Barbed Arrow: Irreversibility, Crypticity, and Stored Information
- **Citation/version:** PRL 103, 094101 (2009); arXiv:0902.1209v1 (7 Feb 2009).
- **URL:** https://arxiv.org/abs/0902.1209
- **Read:** Direct (extracted; theorem and key equations).
- **Exact content:**
  - **Theorem 1:** `E = I[S⁻; S⁺]` (excess entropy = mutual information between predictive and retrodictive causal states).
  - `C_μ⁺ = E + H[S⁺|S⁻]`; the difference is **crypticity** — information stored in the present not predictive; classification of when `E` and `C_μ` coincide/differ.
  - “Out of all optimally predictive models `R̂` (with `I[R̂;→X]=E`), `C_μ ≡ H[S] ≤ H[R̂]`.”
- **Hypotheses/scope:** stationary processes, ε-machines; entropy-based.
- **Formalization scope:** none found.
- **Use:** crypticity caveat: predictability ≠ stored information; higher `E` does not always mean lower `C_μ`.

### R5-S37 — Predictive state representations
- **Citation/version:** Michael L. Littman, Richard S. Sutton, Satinder Singh, “Predictive Representations of State,” NeurIPS 2001.
- **URL:** https://papers.neurips.cc/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf
- **Read:** Reported (abstract/search).
- **Content:** predictive equivalence `P(future|h)=P(future|h′)`; predictive state = minimal sufficient statistic for prediction; PSR stores predictions of selected tests; PSR sufficiency vs minimality.
- **Use:** predictive-equivalence prior; does not give state-count minimality theorems in deterministic/CA setting.

### R5-S38 — Advice/predictions vs memory (context)
- **Citations:** Joan Boyar et al., “Online Algorithms with Advice: A Survey,” ACM Computing Surveys 50(2) (2017), https://www.cs.toronto.edu/~bor/2421s21/papers/boyar-survey.pdf ; “Online Algorithms with Predictions” tutorial, MFCS 2023 LIPIcs 272, https://drops.dagstuhl.de/storage/00lipics/lipics-vol272-mfcs2023/LIPIcs.MFCS.2023.2/LIPIcs.MFCS.2023.2.pdf ; “Memory Bounds for the Experts Problem,” arXiv:2204.09837.
- **Read:** Reported.
- **Content:** advice bits from an oracle (correct) vs learned predictions (consistency/robustness/smoothness); memory bounds for experts trade memory against regret; predictions do not automatically reduce memory and prediction data must be stored.
- **Use:** evidence that “predictability/advice replaces memory” is an active adjacent literature without state-count automata theorems.

---

## H. General reliance/terminology and unresolved items

- **R5-U01.** No prior source found: `M_total(n)=M_program+n·M_state` exact theorem; trace-language-indexed `C(R|E)` with arbitrary-vs-quotient distinction; same-per-time-alphabet/different-trace-language finite/CA witnesses; grammar-compressed CA spacetime with worst-case query costs; formal DAG-shared TN cost model; state-count predictability-memory theorem. Search-based absence.
- **R5-U02.** Unresolved: Kim–Newborn 1972 exact theorem/algorithm; Lin–Touati–Newton 1990 full text; state-assignment NP-hardness primary citation; Alur–Yannakakis 2001 full text and exact table; Wąsowski 2004 theorem; Maneth–Peternek journal theorem number; Lohrey survey theorem numbers; `cc(G)=tw(L(G))` exact theorem number in Markov–Shi; Buchfuhrer–Umans/MCSP details; TSLP-vs-DAG exponential separation primary statement.
- **R5-U03.** Formalization scope: no proof-assistant formalization found for RSM reachability/θ bounds, SLP balancing, BC-complexity, knowledge-compilation succinctness, or causal-state minimality. Round-5 Lean statements were not inspected in this lane.
