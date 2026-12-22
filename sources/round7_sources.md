# Lane 8 — Round 7 structured source ledger

Structured entries: exact version, theorem/definition numbers and hypotheses, URL, what was read (direct vs reported), corrections/version notes, formalization scope. Claim rows: `sources/round7_claims.tsv`. Narrative: `sources/round7_findings.md`.

Legend: **Direct** = read in extracted primary text; **Reported** = abstract/metadata/search snippet or explicit citation in an inspected source; **Inference** = this lane's derivation.

Validation note: `source_check` calls for R7-S01, R7-S18, R7-S17, R7-S10, R7-S12 and R7-S06 returned **unclear (confidence 0.30)** because automated semantic-support assessment was unavailable. Retrieved passages were checked manually against the extracted primary PDFs; this is a tool limitation.

---

## Track A — synchronous, asynchronous, interface, event and time models

### R7-S01 — de Alfaro & Henzinger, Interface Automata
- **Citation/version:** Luca de Alfaro, Thomas A. Henzinger, “Interface Automata,” Proceedings of the 8th ACM SIGSOFT International Symposium on Foundations of Software Engineering (FSE 2001); preliminary version. PDF 17 pp.
- **URL:** https://www.csd.uoc.gr/~hy565/docs/pdfs/papers/interface_automata.pdf (also https://web.cs.wpi.edu/~heineman/html/teaching_/CS562/p109-de_alfaro.pdf)
- **Read:** Direct (full PDF extracted; OCR noisy but theorem statements legible).
- **Model/definitions:**
  - Def. 1: interface automaton `P = (V_P, V_init_P, A^I_P, A^O_P, A^H_P, T_P)`; not required input-enabled; inputs in `A^I_P \ A^I_P(v)` are illegal inputs; not required nonblocking; size `|P| = |V_P| + |T_P|`.
  - Def. 2: execution fragment.
  - Def. 3: composable (internal actions disjoint; input/input and output/output disjoint; internal vs all disjoint); `shared(P,Q) = A^I_P ∩ A^O_Q ∪ A^O_P ∩ A^I_Q`.
  - Def. 4: product `P × Q`; shared actions synchronize, all others interleave asynchronously.
  - Def. 5: `Illegal(P,Q)`.
  - Defs. 6–9: environment, legal environment, compatibility, compatible states, composition `P ⊗ Q`.
  - Defs. 10–14: closure, externally enabled actions, alternating simulation, refinement `P ≼ Q`.
- **Exact statements:**
  - **Theorem 1:** Composition of interface automata is associative: for all P,Q,R, either both `P⊗Q⊗R` and `P⊗(Q⊗R)` are undefined because some automata are not composable, or `P⊗Q⊗R = P⊗(Q⊗R)`.
  - **Theorem 2:** Given P,Q, compatibility can be decided and `P⊗Q` computed in time linear in `|P|` and `|Q|`.
  - **Theorem 3:** Refinement is a preorder (reflexive and transitive).
  - **Theorem 4:** If `Q` and `R` are composable and `A^I_Q ∩ A^O_R ⊆ A^I_P ∩ A^O_R`, and if P and R are compatible and `P ≼ Q`, then Q and R are compatible and `P⊗R ≼ Q⊗R`. (Side condition on input action sets; OCR partly garbled — record the condition, not verbatim punctuation.)
  - **Theorem 5:** Checking refinement between interface automata is PTIME-complete.
  - **Theorem 6/7 (single-threaded interface automata, STIA):** composition properties; not needed for this audit.
- **Key quotes:** “while the environment assumption of an automaton can express which inputs may occur, it cannot express which inputs must occur. Thus, the automaton that produces no inputs is the best for showing compatibility. There are several ways of enabling interface automata to specify inputs that must occur; among them, synchronicity, adding fairness, or adding real-time constraints. Such extensions are beyond the scope of this work.” (discussion after Theorem 1, p. 11).
- **Hypotheses/scope:** finite action alphabets; composability; optimistic environment semantics (there exists a legal environment); no liveness, fairness, real-time, or global clock; inputs may block (illegal inputs).
- **Correction:** A search-level summary claimed composition is not associative; contradicted by Theorem 1. Later literature (Chilton et al. 2014; Bujtor–Vogler 2015; Vogler–Lüttgen 2020; Round 4 ledger) reports limits on unconditional compositionality of alternating-simulation refinement, not associativity of composition.
- **Formalization scope:** none found.

### R7-S02 — Alur & Henzinger, Reactive Modules
- **Citation/version:** Rajeev Alur, Thomas A. Henzinger, “Reactive Modules,” Memorandum No. UCB/ERL M98/41, 22 June 1998, Electronics Research Laboratory, UC Berkeley, 43 pp.; preliminary version LICS 1996, pp. 207–218; journal: Formal Methods in System Design 15(1):7–48 (1999).
- **URL:** https://www2.eecs.berkeley.edu/Pubs/TechRpts/1998/Archive/ERL-98-41.pdf
- **Read:** Direct (full PDF extracted).
- **Model/definitions:**
  - Discrete reactive system: variables change in a sequence of rounds; variable classes `priv X_P`, `intf X_P`, `extl X_P`, `ctrl X_P`, `obs X_P`; events such as clock ticks modeled by toggling boolean variables.
  - Def. 1: atom (controlled/read/awaited variables, executable initial/update actions).
  - Def. 2: module: atoms partition controlled variables; await dependency `>-P` acyclic; every round has one environment subround and one per atom in a consistent order; initial and update rounds.
  - Synchrony spectrum: pure asynchrony (interleaving), observable asynchrony (I/O automata), atomic synchrony (Mealy/CSP), nonatomic synchrony (synchronous languages). The model uses nonatomic synchrony but restricts it for nonblocking.
- **Exact statements:**
  - **Proposition 1:** For every module P, trace language `L_P` is prefix-closed and contains traces of arbitrary length (no deadlock; deadlock represented by self-loop).
  - **Proposition 3:** For compatible P,Q, a finite observation sequence `σ` belongs to `L_{P||Q}` iff its projection to `obs X_P` is in `L_P` and its projection to `obs X_Q` is in `L_Q` (parallel composition behaves like language intersection).
  - **Proposition 5:** Assume-guarantee rule: if `P1||Q2 ≼ Q1` and `Q1||P2 ≼ Q2`, under compatibility and external-variable conditions, then `P1||P2 ≼ Q1||Q2`.
  - **Proposition 7:** `P ≼ Q` (environment-faithful implementation) implies `(next Y for P) ≼ (next Y for Q)` for a round marker Y (round abstraction/stutter reduction compositional).
  - **Proposition 8:** `P ≼ Q` implies `(trigger Z for P) ≼ (trigger Z for Q)` for a trigger Z (event reduction compositional).
  - **Propositions 12–13:** fairness/composition analogues for fair modules.
- **Key quotes (Sec. 6):** “The notion of round is global: when two modules are composed, the rounds of both component modules are taken to overlap perfectly in time, none being shorter or longer than the other.” “Reactive modules have a global notion of round, and applications of next and trigger only change what a module does within a round. In Signal, the notion of round (or clock) is local to a module (or signal), is part of its semantics, and can be changed by applying operators such as when and default.”
- **Hypotheses/scope:** compatible modules; fair modules for Prop. 12–13; environment-faithful implementation for Props. 7–8; global round is part of semantics, not charged; no cost model.
- **Formalization scope:** none found.

### R7-S03 — Lynch & Tuttle, An Introduction to Input/Output Automata
- **Citation/version:** Nancy A. Lynch, Mark R. Tuttle, “An Introduction to Input/Output Automata,” CWI Quarterly 2(3):219–246, September 1989; also MIT/LCS/TM-373 (November 18, 1988). PDF 30 pp.
- **URL:** https://groups.csail.mit.edu/tds/papers/Lynch/CWI89.pdf
- **Read:** Direct (full PDF extracted).
- **Model/definitions:** action signature partition into `in(S)`, `out(S)`, `int(S)`; automaton with action signature, states, nonempty start states, transition relation, partition `part(A)` of local actions; not input-blocking: every input action is enabled in every state (input-enabled). Execution schedule/behavior; trace semantics (`behs(A)`).
- **Composition:** strongly compatible action signatures; composition identifies an output action of one with input actions of others; simultaneous performance (broadcast); output of one component determines when shared action occurs; all other actions interleave asynchronously. Results: **Proposition 1** (execution projects to component executions), **Proposition 2** (component executions can be pasted if schedules match), **Proposition 3** (schedules/behaviors paste).
- **Hypotheses/scope:** asynchronous concurrent discrete-event systems; “Although I/O automata can be used to model synchronous systems, they are best suited for modeling systems in which the components operate asynchronously.” No global clock; input-enabledness removes input blocking (unlike interface automata); nondeterminism allowed; fairness defined in Sec. 3.3.
- **Formalization scope:** none found.

### R7-S04 — Winskel, Event Structure Semantics for CCS and Related Languages
- **Citation/version:** Glynn Winskel, “Event Structure Semantics for CCS and Related Languages,” April 1983 (typeset by Alexander Katovsky, April 2011), 56 pp.; based on / related to [NPW79, NPW81, Win80]. (The ICALP 1982 paper of the same title is the conference version; this PDF is the typeset 1983 document.)
- **URL:** https://www.cl.cam.ac.uk/~gw104/eventStructures82.pdf
- **Read:** Direct (extracted text).
- **Exact definitions/statements:**
  - **Definition 1.1 (event structure):** pair `(E,F)` with `F ⊆ P(E)` satisfying coherent (`⋃X ∈ F` for compatible `X`), stable (`⋂X ∈ F` for nonempty compatible `X`), coincidence-free (distinguishable events), finitary (each event in a config has a finite sub-config); `full` if `E = ⋃F`.
  - **Example 1.2:** concurrent events and incompatible ways for an event to occur.
  - **Example 1.3 (ticking clock):** events `ω` and configurations `∅,{0},{0,1},...,ω`; an event structure modeling a clock ticking `0,1,2,...`. (Clock is representable but not free.)
  - **Proposition 1.8:** for `x ∈ F`, define causal dependency `e ≤_x e'` iff every `y ⊆ x` containing `e'` contains `e`; `[e]_x` is the least config containing `e` inside `x`; equivalent axioms and prime-algebraic domain properties.
  - **Definition 1.11 / Proposition 1.13:** prime event structures `(E, ≤, #)`; configurations = left-closed consistent subsets.
  - **Synchronization algebra:** binary operation on labels with `*` for asynchronous occurrence; parallel composition derived from product in `E`; “synchronization algebras are very general so the class is very broad, handling synchrony and asynchrony in a common framework.”
- **Quotes:** “The semantics does not simulate concurrency by non-deterministic interleaving.” “We do not serialize, or interleave, event occurrences.”
- **Hypotheses/scope:** labelled event structures; concurrency via configurations; no global time; composition via synchronization algebra; no cost/minimization theorem.
- **Formalization scope:** none found.

### R7-S05 — Lee & Sangiovanni-Vincentelli, The Tagged Signal Model
- **Citation/version:** Edward A. Lee, Alberto Sangiovanni-Vincentelli, “The Tagged Signal Model: A Preliminary Version of a Denotational Framework for Comparing Models of Computation,” Memorandum No. UCB/ERL M96/33, 4 June 1996, 28 pp.
- **URL:** https://ptolemy.berkeley.edu/papers/96/denotational/denotationalERL.pdf
- **Read:** Direct (full PDF extracted).
- **Model/definitions:**
  - Event = value–tag pair `(v,t) ∈ V × T`; signal = set of events (functional signals: partial function `T → V`); process = set of possible behaviors (relations on signals); system = intersection of processes/connections.
  - Tags may be partially or totally ordered; timed system = totally ordered tag set; synchronous events share the same tag; synchronous signals have the same set of tags; synchronous system if all signals are synchronous.
  - Causal functional process (timed): `F(s_1) = s_2` requires output tag `t` determined by input tags `< t`; `Δ`-causal; strictly causal; in untimed partial-order setting: monotonicity and continuity (Kahn), prefix order, cpo.
- **Quotes:** Abstract: “Each event is a value-tag pair, where the tags can come from a partially ordered or totally ordered set. Timed models are where the set of tags is totally ordered. Synchronous events share the same tag...” Sec. 2.2: “For specification, however, the global ordering of events in a timed system may be overly restrictive... often the tags should not mark time.” Sec. 4.4: “The language Signal is called a synchronous language, but in general, it is not even timed.” Sec. 4.4: “the ‘synchronous languages’... are synchronous if we consider V where ⊥ denotes the absence of an event.”
- **Hypotheses/scope:** denotational meta-framework; no complexity/cost model; no bit accounting; process composition by intersection.
- **Formalization scope:** none found.

### R7-S06 — Kokar & Baclawski, Modeling Combined Time- and Event-Driven Dynamic Systems
- **Citation/version:** Mieczyslaw M. Kokar, Kenneth Baclawski, “Modeling Combined Time- and Event-Driven Dynamic Systems,” Northeastern University, Boston, 17 September 2000, 18 pp.
- **URL:** https://www.ccs.neu.edu/home/kenb/pub/2000/04/public.pdf
- **Read:** Direct (full PDF extracted).
- **Exact statements:**
  - **Definition 2 (general dynamic system):** 8-tuple `(T, I, O, Q, P, F, g, ≤)` with `T` totally ordered time set; global state transition `F(t1,t0,q,p)` satisfying consistency, semigroup, causality; output `g(t,q)`.
  - **Sec. 2.3:** time-invariant if `T` is a totally ordered Abelian group, `F` depends only on `t1 − t0`, `g` is time-independent. Quote: “For every time-varying system there is an equivalent time-invariant system obtained by replacing the state space Q of the time-varying system by T × Q. In other words, the variation on time can be transformed into a variation of state by simply incorporating the time set as an additional state variable. Incorporating the time set as a state variable does simplify the model, but at the cost of reducing the modeling power.”
  - **Sec. 2.4:** time-driven vs event-driven: “physical time is a global variable that has exactly the same value at any level of the system”; in event-driven systems “every component has a different notion of time, since the time for a component is determined by the event stream that is presented to it”; “there need not be a clock at all in the usual sense”; event stream “drives the clock rather than the other way around.”
- **Hypotheses/scope:** general systems ontology; not finite-state; no bit-cost theorem; `Q ↦ T×Q` is a modeling/equivalence statement.
- **Inference (this lane):** for finite horizon `T` and finite `Q`, `|T×Q| = |T|·|Q|`; adding `ceil(log2 T)` bits suffices for an explicit time counter. This is the closest prior to `b_stat ≤ b_free + ceil(log2 T)`, but not stated as a realization-cost theorem.
- **Formalization scope:** none found.

### R7-S07 — Benveniste, Caspi, Edwards, Halbwachs, Le Guernic, de Simone, The Synchronous Languages 12 Years Later
- **Citation/version:** Proc. IEEE 91(1):64–83, January 2003; DOI 10.1109/JPROC.2002.805826.
- **URL:** https://www.cs.columbia.edu/~sedwards/papers/benveniste2003synchronous.pdf
- **Read:** Direct (full PDF extracted).
- **Exact content:**
  - Sec. I: “The synchronous languages Signal, Esterel, and Lustre are built on a common mathematical framework that combines synchrony (i.e., time advances in lockstep with one or more clocks) with deterministic concurrency.”
  - Synchrony divides time into discrete instants; reactions are atomic; parallel composition is conjunction of reactions/constraints; “no free lunch”: composition may yield a relation/constraint; four approaches: (1) microsteps, (2) acyclic (Lustre), (3) unique fixpoint (Esterel), (4) relation or constraint (Signal).
  - Esterel: “whose execution is synchronized to a single, global clock”; signals globally broadcast; present/absent coherence.
  - Signal: multiclock; each signal has an associated clock; program activation clock is supremum of clocks of signals; “the ‘ambient’ sequence of reactions is implicit (not visible to the designer).”
  - Lustre: flows over a basic clock; slower clocks via activation conditions.
- **Hypotheses/scope:** synchronous paradigm; global or local clocks as semantics; no resource accounting for clocks; not a transducer-realization cost paper.
- **Formalization scope:** none found.

### R7-S08 — Lamport, Time, Clocks, and the Ordering of Events in a Distributed System
- **Citation/version:** Leslie Lamport, Communications of the ACM 21(7):558–565, July 1978; DOI 10.1145/359545.359563.
- **URL:** https://research.cs.wisc.edu/areas/os/Qual/papers/lamport-clocks.pdf
- **Read:** Direct (full PDF extracted).
- **Exact content:** “happened before” relation `→` is the smallest relation satisfying process order, message send→receive, transitivity; it is an irreflexive partial order; concurrent events; logical clocks; Clock Condition; total ordering via logical clocks; physical clocks needed for physical time and Strong Clock Condition. Quote: “In a distributed system, it is sometimes impossible to say that one of two events occurred first. The relation ‘happened before’ is therefore only a partial ordering of the events in the system.” “If the specification is in terms of physical time, then the system must contain real clocks.”
- **Hypotheses/scope:** distributed systems with message passing; no global clock; no complexity/cost model.
- **Formalization scope:** none found.

### R7-S09 — Kahn 1974 (not read; covered via R7-S05)
- **Citation/version:** Gilles Kahn, “The Semantics of a Simple Language for Parallel Programming,” Information Processing 74, North-Holland, 1974.
- **URL:** https://www1.cs.columbia.edu/~sedwards/papers/kahn1974semantics.pdf (PDF extraction empty in this lane).
- **Read:** Reported; Kahn networks and Kahn's determinacy result are also presented in R7-S05 Sec. 5.2 (monotonicity/continuity, determinacy under certain conditions).
- **Use:** historical reference only; no claim in this brief relies on Kahn's primary text.

---

## Track B — additive CA, prediction, compression, universality, conjugacy

### R7-S10 — Martin, Odlyzko, Wolfram, Algebraic Properties of Cellular Automata
- **Citation/version:** Olivier Martin, Andrew M. Odlyzko, Stephen Wolfram, “Algebraic Properties of Cellular Automata,” Communications in Mathematical Physics 93(2):219–258, March/June 1984; DOI 10.1007/BF01223745. PDF read is a 1993 LaTeX compilation (pages 71–110).
- **URL:** https://www-users.cse.umn.edu/~odlyzko/doc/arch/cellular.automata.pdf (also https://content.wolfram.com/sw-publications/2020/07/algebraic-properties-cellular-automata.pdf)
- **Read:** Direct (full extracted; theorem statements read).
- **Model/hypotheses:** `N` sites on a circle (periodic boundary conditions); site values in finite commutative ring `Z_k` (mostly `k` prime or prime power `p^a`); additive nearest-neighbour rule (or radius `r`); characteristic polynomial `A^{(t)}(x) = Σ a_i^{(t)} x^i`; `Φ(x) = a_{-1}x + a_0 + a_{+1}x^{-1}`; evolution `A^{(t)} = Φ A^{(t-1)} mod (x^N−1)` (Eq. 2.5).
- **Exact statements:**
  - Eq. (3.3): for Rule 90 (`Φ = x + x^{-1}`, Eq. 3.2): `Φ^t = (x+x^{-1})^t = Σ_{i=0}^t C(t,i) x^{2i−t}`; for `t < N/2`, nonzero positions given by binary digits of `t` and values by binomial coefficients mod 2.
  - Lemma 3.1: odd-weight configs never generated.
  - **Theorem 3.1:** fraction of configurations that can occur only initially is `1/2` for `N` odd, `3/4` for `N` even.
  - **Theorem 3.2:** reachable configurations have exactly 2 predecessors (N odd) or 4 (N even).
  - **Theorem 3.3:** N odd: single-arc tree rooted at each cycle node.
  - **Theorem 3.4:** N even: balanced quaternary tree of height `D_2(N)/2`, roots in-degree 3; `D_2(N)` = largest power of 2 dividing N.
  - **Theorem 3.5:** N odd: maximal cycle length `Ç_N = 2^{sord_N(2)} − 1` (suborder function).
  - **Lemma 4.1:** composite `k = Π p_i^{a_i}` decomposes by CRT.
  - **Lemma 4.2:** cycle lengths divide the single-site cycle length.
  - **Lemma 4.3:** `N` multiple of `p`: `Ç_N = p · Ç_{N/p^a}` (with remark).
  - **Theorem 4.1:** for `N` not a multiple of `p`, `Ç_N = Ç~_N = p^{ord_N(p^a)} − 1`; `Ç_N = p^{sord_N(p^a)} − 1` if `Φ` symmetric; proof uses `a^{p^a} = a mod p` and `Φ^{p^a ord_N(p)} = Φ(x^{...})` (implicit Frobenius).
  - **Lemma 4.4:** `A` reachable in one step iff `Γ_1(x) = (x^N−1, Φ(x))` divides `A`; **Corollary:** reachable in `j` steps iff `Γ_j(x) = (x^N−1, Φ^j(x))` divides `A`.
  - **Theorem 4.2:** fraction reachable = `p^{−deg Γ_1}`.
  - **Theorem 4.3:** state transition diagram = cycles with identical `p^{deg Γ_1}`-ary trees; fraction on cycles `p^{−D_p(N) deg Γ_1}`; tree height `6 D_{p^a}(N)/c 7` (OCR bracket); balance conditions (a)/(b).
  - **Theorems 4.4–4.6:** composite k: period lcm, prime-power relation, reachability product/tree heights.
  - **Theorems 4.7–4.8:** multidimensional cubic lattice (type I/II neighbourhood): lcm period formulas and `p^{ord_N1...Nd(p^a)}−1` / symmetric suborder variant.
  - Section 4E: higher-order additive CA recurrence; second-order `Φ_2 = −1` reversible for all N,k.
- **Corrections/notes:** the word “Frobenius” is not used; there is no separate Frobenius theorem. The paper does not study SLP-compressed inputs, single-cell query complexity, binary time, or infinite-line boundaries. The 1993 compilation page numbers differ from CMP 93:219–258; cite CMP for publication.
- **Formalization scope:** none found.

### R7-S11 — Neary & Woods, P-completeness of cellular automaton Rule 110
- **Citation/version:** Turlough Neary, Damien Woods, “P-completeness of cellular automaton Rule 110,” BCRI preprint 04/2006 (April 2006), 12 pp.; published ICALP 2006, LNCS 4051, pp. 132–143. Thesis version: Definition 4.1.1 / Theorem 4.1.2 (search snippet).
- **URL:** https://dna.hamilton.ie/assets/dw/NearyWoodsBCRI-04-06.pdf ; ICALP proceedings TOC https://mural.maynoothuniversity.ie/id/eprint/15737/1/DW_P-completeness.pdf
- **Read:** Direct (preprint full PDF); thesis theorem numbering reported via search.
- **Definition 1 (Rule 110 prediction):** given an initial Rule 110 configuration, a cell index `i`, and a natural number `t` **written in unary**. Is cell `p_i` in state 1 at time `t`?
- **Theorem 1:** Rule 110 prediction is logspace complete for P.
- **Proof structure:** in P by direct simulation in `O(t^2)`; hardness from TM → clockwise TM (Lemma 1: `O(T^2)` time) → cyclic tag system (Lemma 2: `O(|Q| T^2 log T)` time) → Rule 110 (Cook's construction); reduction computable in logspace.
- **Hypotheses/scope:** fixed Rule 110 (2-state, nearest-neighbour, 1D); bounded initial configuration (they state “we require only a bounded initial configuration”); `t` unary; asks one cell. Not about SLP-compressed inputs or binary `T`.
- **Corrections:** do not omit “unary.” The result is not an EXPTIME/PSPACE binary-time classification.
- **Formalization scope:** none found.

### R7-S12 — Cook, Universality in Elementary Cellular Automata
- **Citation/version:** Matthew Cook, “Universality in Elementary Cellular Automata,” Complex Systems 15(1):1–40, 2004; DOI 10.25088/ComplexSystems.15.1.1.
- **URL:** https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf
- **Read:** Direct (full PDF extracted).
- **Content:** The paper has no numbered theorem; its main result is the proof of Wolfram's 1985 conjecture that Rule 110 is capable of universal computation. It builds: tag systems (Sec. 2.1) → cyclic tag systems (Sec. 2.2) → glider systems (Sec. 2.3) → Rule 110 (Sec. 4). Section 4.6 discusses undecidable questions for Rule 110 (e.g., whether a given finite initial condition leads to periodicity, given a fixed repeating pattern to the left and right). Sections 3–4 give the glider catalogue and spacing/alignment constraints.
- **Hypotheses/scope:** infinite 1D binary row; Rule 110 local rule; universality in the standard/weak sense (can simulate any TM/program with quick encoding/decoding); construction uses fixed repeating background patterns to the left and right.
- **Correction/caveat:** no intrinsic universality claim; no complexity-class theorem; no SLP input. Neary–Woods separately supply P-completeness with bounded initial configuration.
- **Formalization scope:** none found.

### R7-S13 — Epperlein, Classification of Elementary Cellular Automata up to Topological Conjugacy
- **Citation/version:** Jeremias Epperlein, “Classification of Elementary Cellular Automata up to Topological Conjugacy,” AUTOMATA 2015 (21st IFIP WG 1.5 International Workshop), Springer proceedings, pp. 99–112; DOI 10.1007/978-3-662-47221-7_8. Talk PDF: “Topological Conjugacy of Elementary Cellular Automata,” Dresden, June 4, 2015, 36 slides. Dissertation: “Topological Conjugacies Between Cellular Automata,” TU Dresden, 2017 (PDF URL reported; fetch failed HTTP 522).
- **URL:** https://math.utu.fi/automata2015/wp-content/uploads/sites/5/2015/06/talk-automata-2015.pdf ; chapter DOI https://doi.org/10.1007/978-3-662-47221-7_8 ; dissertation https://files01.core.ac.uk/download/pdf/236376428.pdf (not fetched)
- **Read:** Direct (talk PDF); published chapter pagination/DOI reported from metadata; dissertation not fetched.
- **Exact content from talk:**
  - Slide 2: Theorem (Curtis, Hedlund, Lyndon 1969): `F: A^Z → A^Z` is a CA (defined by a block map) iff continuous and commuting with the left shift `σ`.
  - Slide 5: Strong conjugacies: `Φ` must be (1) a CA, (2) the reflection `τ(x)_i = x_{−i}`, or (3) a composition of a CA and `τ`. Definition: two CA are strongly conjugate if conjugate by one of (a)–(c).
  - Slides 6–29: periodic point counts, labelled De Bruijn graphs, invariants `|Per_n(F)|`, `|D(Per_n(F))|`, etc.
  - Slide 31: Lemma: the only CA conjugate to `σ` are `σ` and `σ^{−1}`. Corollary: `W_170 = σ` and `W_15 = σ ∘ ν` (ν flips bits) are conjugate, but not strongly conjugate; conjugacy is given by flipping every second bit. Rule 77 and 232, and 23 and 178, are conjugate by the same homeomorphism.
  - Slide 32: Theorem (Kurka, Nasu): bipermutive CA with radius `r` are conjugate to the one-sided full shift on `|A|^{2^r}` symbols (exponent OCR-garbled in the talk extraction; verify exact exponent in the published text before quoting).
  - Slide 35: “Exactly 83 equivalence classes up to topological conjugacy” among the 256 ECA; rule 4 and 12 are not topologically conjugate but are conjugate on their eventual image; rule 200 and 76 are not topologically conjugate but are conjugate if topology is neglected.
- **Hypotheses/scope:** 256 elementary CA (radius 1, binary, two-sided full shift); topological conjugacy = conjugacy by homeomorphism; strong conjugacy as above; finite enumeration/classification.
- **Corrections/notes:** 83 is weak topological conjugacy, not strong/block conjugacy. The number of strong/block classes was not found. Epperlein's “strong” allows reflection; Kari–Jalonen's “strong” (R7-S14) is shift-commuting only.
- **Formalization scope:** none found.

### R7-S14 — Kari & Jalonen, On the Conjugacy Problem of Cellular Automata
- **Citation/version:** Jarkko Kari, Joonatan Jalonen, “On the Conjugacy Problem of Cellular Automata,” arXiv:1906.00796v1 [math.DS], 31 May 2019, 21 pp.; extended version of a SOFSEM 2018 conference paper (Jalonen–Kari, LNCS 10706, pp. 227–238, reported).
- **URL:** https://arxiv.org/pdf/1906.00796
- **Read:** Direct (full PDF extracted).
- **Definitions:** CA = continuous map commuting with shifts (Curtis–Lyndon–Hedlund Theorem, ref. [4] = Hedlund 1969); homomorphism `H` with `HF = GH`; strong homomorphism also commutes with shifts; strong factor/subsystem/conjugacy.
- **Exact statements:**
  - **Proposition 1:** entropy is monotone under subsystem/factor; conjugacy preserves entropy.
  - **Theorem 1:** nilpotency of 1D one-sided CA with spreading state and radius 1 is undecidable (Kari 1992; Aanderaa–Lewis 1974).
  - **Theorem 2:** the following two sets of pairs of 1D one-sided CA are recursively inseparable: (i) `h(F) > h(G)`; (ii) `F` and `G` strongly conjugate with zero topological entropy. Proof reduces Theorem 1.
  - **Corollary 1:** for 1D one- and two-sided CA, undecidable whether `F` and `G` are (strongly) conjugate, whether `F` is a (strong) factor of `G`, whether `F` is a (strong) subsystem of `G`.
  - **Proposition 8:** for 1D SFTs `X,Y ⊆ (A×A)^M`, undecidable whether `X,Y` are conjugate via `φ×φ`.
  - **Theorem 4:** same recursive inseparability for **reversible** 2D two-sided CA.
  - **Corollary 2:** undecidability of (strong) conjugacy/factor/subsystem for reversible 2D two-sided CA.
  - **Corollary 3:** variant `F` vs `F^2` for reversible 2D CA.
  - **Proposition 11:** for every `d ≥ 1` there is a reversible CA with `0 < h < ∞`.
- **Hypotheses/scope:** full shifts; 1D one-sided/two-sided CA; 2D reversible two-sided CA; not restricted to ECA or radius 1; no complexity/compressed-input claims.
- **Correction/terminology:** “strong” = shift-commuting (block) conjugacy; “weak” = arbitrary homeomorphism. Strong/block conjugacy is undecidable for 1D CA. The undecidability is general, not a statement about the finite ECA family.
- **Formalization scope:** none found.

### R7-S15 — Dennunzio, Formenti, Manzoni, Mauri, Porreca, Computational Complexity of Finite Asynchronous Cellular Automata
- **Citation/version:** Alberto Dennunzio, Enrico Formenti, Luca Manzoni, Giancarlo Mauri, Antonio E. Porreca, “Computational Complexity of Finite Asynchronous Cellular Automata,” preprint submitted to Elsevier, 12 November 2015, 15 pp. (journal version not verified).
- **URL:** https://aeporreca.org/papers/computational-complexity-of-finite-asynchronous-cellular-automata.pdf
- **Read:** Direct (full PDF extracted).
- **Model:** finite d-dimensional ACA/fully-ACA with periodic boundary conditions; local rule given explicitly; updating sequence `υ = (υ_t)` (sets of positions updated at each step; fully-ACA = singletons); existential (`∃-update`) vs universal over `(n,k)`-universal sequences (`∀-update`).
- **Exact statements:**
  - **Theorem 5:** ∃-update reachability for finite ACA (resp. fully-ACA) is PSPACE-complete.
  - **Theorem 6:** ∀-update reachability is PSPACE-complete.
  - **Corollary 7:** ∃-update reachability in polynomial time (t unary) is NP-complete; ∀-update is coNP-complete. (Contrast: synchronous bounded reachability is P-complete, citing Sutner [20].)
  - **Theorem 8:** ∃/∀-update preimage existence for finite fully-ACA is in L.
  - **Theorem 9/10:** one-dimensional finite ACA preimage problem is NL-complete (∃ and ∀).
  - **Theorem 12:** 2D ACA ∃-update preimage is NP-complete; **Theorem 13:** ∀-update preimage is `coNP^NP`-complete (`Π_2^P`).
  - **Lemma 4:** simulation of a space-`n` NDTM by an `n`-cell ACA/fully-ACA with polynomial slowdown over `(n,k)`-universal sequences (`k` polynomial in `n`).
- **Hypotheses/scope:** finite configurations, periodic boundaries; time bound `t` unary for bounded problems; asynchronous updating adds nondeterminism; no compressed input, no global time.
- **Formalization scope:** none found.

### R7-S16 — Sutner, On the Computational Complexity of Finite Cellular Automata
- **Citation/version:** Klaus Sutner, “On the Computational Complexity of Finite Cellular Automata,” Journal of Computer and System Sciences 50(1):87–97, 1995; DOI 10.1006/jcss.1995.1009.
- **URL:** https://www.sciencedirect.com/science/article/pii/S0022000085710094
- **Read:** Reported (abstract/metadata and citations in R7-S15; full text not fetched).
- **Content:** studies finite CA problems; orbit reachability can be P-complete, NP-complete, or PSPACE-complete depending on CA type; the 1D finite CA reachability problem is PSPACE-complete; 1D preimage existence NL-complete and higher-dimensional preimage NP-complete (as cited in R7-S15 intro/[20]).
- **Hypotheses/scope:** finite CA; reachability (some `t`), not fixed-time prediction.
- **Correction:** do not conflate with bounded-time prediction; unary bounded reachability is P-complete in the synchronous setting (per R7-S15).
- **Formalization scope:** none found.

### R7-S17 — Buss, Papadimitriou, Tsitsiklis, On the Predictability of Coupled Automata
- **Citation/version:** Sam Buss, Christos H. Papadimitriou, John Tsitsiklis, “On the Predictability of Coupled Automata: An Allegory about Chaos,” FOCS 1990 (31st Annual Symposium on Foundations of Computer Science, St. Louis, Oct 1990); PDF “finalfocs,” 12 pp.
- **URL:** https://mathweb.ucsd.edu/~sbuss/ResearchWeb/cellular/finalfocs.pdf
- **Read:** Direct (full PDF extracted).
- **Model:** `n` identical automata `M` with a symmetric global control rule `R` given by a first-order sentence over state multiplicities `N(q_i)`; `STATE PREDICTION-R`: given `n`, `M`, initial state vector `S(0) ∈ K^n`, and an integer `T > 0`, determine `S(T)`. Predictable = time polynomial in number of states, number of automata, and `log T` (i.e., `T` is binary-encoded).
- **Exact statements:**
  - **Theorem 1:** if `R` is constant-free, `STATE PREDICTION-R` can be solved in polynomial time.
  - **Proposition 1:** if the number of states of `M` or number of copies is bounded by a constant, polynomial for all `R`.
  - **Theorem 2:** if `R` is not constant-free, `STATE PREDICTION-R` is PSPACE-complete.
  - **Section 4 (claimed in abstract):** testing constant-freeness is undecidable.
- **Hypotheses/scope:** coupled automata with global control rule, not a cellular automaton; binary-`T`-like prediction; multiplicity-based symmetric rules.
- **Use:** closest prior for PSPACE-completeness of prediction with binary/compact time in an automaton-array model; not a CA theorem.
- **Formalization scope:** none found.

### R7-S18 — Markey & Schnoebelen, A PTIME-complete matching problem for SLP-compressed words
- **Citation/version:** Nicolas Markey, Philippe Schnoebelen, “A PTIME-complete matching problem for SLP-compressed words,” Information Processing Letters 90(1):3–6, 2004; preprint dated 8 January 2004.
- **URL:** https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/MarSch-IPL2004.pdf
- **Read:** Direct (full PDF extracted).
- **Exact statements:**
  - SLP definition: ordered nonterminals `N_1,...,N_m`, rules `N_i → a` or `N_i → N_j N_k` (`j,k < i`), start `N_m`.
  - **Proposition 1:** deciding whether `w(P)` is recognized by FSA `A` can be done in time `O(|P| · |A|^3)` (Plandowski–Rytter).
  - **Theorem 2:** deciding whether `w(P)` is accepted by FSA `A` is PTIME-complete; PTIME-hardness already occurs for a **fixed FSA** `A_5` (5 states; 3 letters suffice, 2 suffice by `c = bbababab`), via reduction from NAND-CIRCUIT-VALUE.
  - **Theorem 5:** deciding whether `w(P)` equals a given string `p` is in LOGDCFL (hence in AC^1 / low in NC).
  - **Theorem 6:** deciding whether `w(P)` matches a combined pattern `p_0 ? ... ? p_m` is in LOGCFL.
- **Hypotheses/scope:** SLP-compressed words; fixed or input FSA; no CA.
- **Formalization scope:** none found.

### R7-S19 — Lohrey, Word Problems and Membership Problems on Compressed Words
- **Citation/version:** Markus Lohrey, “Word Problems and Membership Problems on Compressed Words,” SIAM Journal on Computing 35(5):1210–1240, 2006; DOI 10.1137/S0097539704445950. (Also “Word Problems on Compressed Words,” 2004 preprint/SIAM-related version.)
- **URL:** https://epubs.siam.org/doi/abs/10.1137/S0097539704445950 ; PDF https://www2.informatik.uni-stuttgart.de/fmi/ti/veroeffentlichungen/pdffiles/Lohrey2006siam.pdf (direct fetch failed)
- **Read:** Reported (search snippets; `source_check` retrieved passages but returned unclear confidence 0.30; manually checked).
- **Exact statements reported:**
  - **Corollary 6.7:** there is a fixed deterministic context-free language whose compressed membership problem is PSPACE-complete (proof uses a deterministic linear language; “every deterministic linear language is deterministic context-free”).
  - For a fixed finite monoid `M`, the compressed word problem is in P; it is P-complete if `M` is non-solvable and in DET (hence NC²) if `M` is solvable (reported from Lohrey's compressed-word-problem work/survey; exact theorem number not verified in the 2006 paper).
  - General compressed word/membership problems depend on the target algebra/language; no uniform tractability.
- **Hypotheses/scope:** SLP input; fixed target language/monoid; no CA.
- **Corrections:** Round 5 said “fixed deterministic linear language”; the 2006 wording is “fixed deterministic context-free language,” with deterministic linear used in the proof. Record both and verify before quoting verbatim.
- **Formalization scope:** none found.

### R7-S20 — Chen, Verbin, Yu, Data Structure Lower Bounds on Random Access to Grammar-Compressed Strings
- **Citation/version:** Shiteng Chen, Elad Verbin, Wei Yu, “Data Structure Lower Bounds on Random Access to Grammar-Compressed Strings,” arXiv:1203.1080v2 [cs.CC], 3 May 2012, 14 pp. (published version not verified; likely SODA 2013).
- **URL:** https://arxiv.org/pdf/1203.1080
- **Read:** Direct (full PDF extracted).
- **Model:** SLP/CFG of size `n` generating a binary string of length `L` (up to `2^n`); data structure in cell-probe model with word size `w`; query returns `i`-th character.
- **Exact statements:**
  - **Definition 1:** grammar random access problem.
  - **Theorem 1:** for 2-sided-error data structure for `SD_N`, `t ≥ Ω(N/(w + log S))`.
  - **Theorem 2:** for `BLSD_{B,N}`, `t ≥ Ω(min(N log B / log S, B^{1−ε} N / w))`.
  - **Theorem 3:** grammar random access `t ≥ Ω(n/(w + log S))` and `Ω(log L/(w + log S))`; bit-probe `w=1`, `S=poly(n)`: `t ≥ Ω(n/log n)`, in terms of `L` `Ω(log L/log log L)`.
  - **Theorem 4:** with `w = ω(log S)`, `t ≥ (n/w^{1+ε})^{1−ε}` and in terms of `L` `t ≥ (log L/(log S · w^ε))^{1−ε}`; with `w=log L`, `S=poly(n)`, there is `δ>0` with `t ≥ n^{1/2−δ}`, i.e. `(log L)^{1−δ}`.
  - **Theorem 5:** any data structure using `O(n polylog n)` space requires `Ω(log n/log log n)` query time.
  - **Lemma 7:** Bille et al. [3, Theorem 1]: `O(n)` space, `O(log L)` query time in word RAM with words of size `log L`.
  - **Lemma 8:** `O(n)` space, `O(n log n/log L)` trivial cell-probe bound.
  - **Corollary 1:** in cell-probe with `w=log L`, `O(n)` space and `O(√n log n)` query time (gap between lower/upper in cell-probe model).
- **Hypotheses/scope:** cell-probe/word RAM; SLP grammar; lower bounds hold for binary alphabet and randomized two-sided-error structures. Not CA-specific.
- **Formalization scope:** none found.

### R7-S21 — Bille et al., Random Access to Grammar-Compressed Strings and Trees
- **Citation/version:** Philip Bille, Gad M. Landau, Rajeev Raman, Kunihiko Sadakane, Srinivasa Rao Satti, Oren Weimann, “Random Access to Grammar-Compressed Strings,” SODA 2011, DOI 10.1137/1.9781611973082.30 (arXiv:1001.1565); journal “Random Access to Grammar-Compressed Strings and Trees,” SIAM J. Comput. 2015, DOI 10.1137/130936889.
- **URL:** https://arxiv.org/abs/1001.1565
- **Read:** Reported (Round 5; and as Lemma 7 inside R7-S20: `O(n)` space, `O(log L)` access).
- **Content:** SLP random access `O(log N)` time with `O(n)` space; substring `O(log N + m)`; tree navigation `O(log N)`.
- **Formalization scope:** none found.

### R7-S22 — Goles, Meunier, Rapaport, Theyssier, Communication Complexity and Intrinsic Universality in CA
- **Citation/version:** Eric Goles, Pierre Guillon? (Round 3 listed “Goles, Meunier, Rapaport, Theyssier,” arXiv:0912.1777v4; verify author list before quoting). Published version TCS 412 (2011) 2–20? (not verified in this lane).
- **URL:** https://arxiv.org/abs/0912.1777
- **Read:** Round 3 direct (per `sources/round3_findings.md`); not re-fetched in this lane.
- **Content used:** Definition 6 intrinsic universality via sub-automaton/rescaling; Corollary 3: intrinsically universal CA cannot be expansive, linear, or reversible; linear CAs (including 90, 102, 170) are not intrinsically universal; intrinsically universal CA has maximal communication complexity. (Round 3 finding F10.)
- **Formalization scope:** none found.

### R7-S23 — Hedlund, Endomorphisms and Automorphisms of the Shift Dynamical System
- **Citation/version:** G. A. Hedlund, “Endomorphisms and Automorphisms of the Shift Dynamical System,” Mathematical Systems Theory 3(4):320–375, 1969.
- **URL:** DOI likely 10.1007/BF01691062 (not fetched).
- **Read:** Reported (cited as [4] in R7-S14; cited as “Curtis, Hedlund, Lyndon (1969)” in R7-S13).
- **Content:** theorem that cellular automata = continuous shift-commuting maps (Curtis–Lyndon–Hedlund theorem).
- **Formalization scope:** none found.

### R7-S24 — Kari, Theory of Cellular Automata: A Survey (not used as primary)
- **Citation/version:** Jarkko Kari, “Theory of cellular automata: A survey,” Theoretical Computer Science 334(1–3):3–33, 2005.
- **URL:** https://ibisc.univ-evry.fr/~hutzler/Cours/IMBI_MPS/Kari05.pdf (fetch failed)
- **Read:** Not read (fetch failed). Not used for claims; Martin–Odlyzko–Wolfram and Kari–Jalonen cover the needed primary statements.
- **Formalization scope:** not applicable.

---

## Cross-cutting unresolved / formalization scope

### R7-U01 — No prior exact combined model found
- No prior source found defining a clock-free time-invariant interactive transducer with declared protocol/interface, blocking/quiescence, feedback, and a minimum realization cost charging clock/interface. No source states `b_stat ≤ b_free + ceil(log2 T)` as a realization-cost theorem; closest is `Q ↦ T×Q` (R7-S06, Sec. 2.3) plus synchronous-clock primitives (R7-S02, R7-S07). Search-based.

### R7-U02 — No prior SLP-CA prediction theorem found
- No prior source found for fixed radius-one CA prediction with an SLP/grammar-compressed initial row, cell index, and binary `T`; no published binary-`T` CA prediction completeness theorem found. Closest: R7-S11 (unary P-complete), R7-S16 (reachability PSPACE), R7-S18 (fixed FSA P-complete), R7-S19 (fixed DCFL PSPACE), R7-S20 (random access lower bounds), R7-S10 (additive closed form).

### R7-U03 — Formalization scope
- No Lean/Coq/Isabelle formalization found for interface automata, I/O automata, reactive modules, event structures, tagged-signal model, `Q ↦ T×Q` augmentation, additive CA theorems, Rule 110 P-completeness, compressed-membership/random-access bounds, ECA 83-class classification, or Kari–Jalonen undecidability. Nearest: Preoteasa–Tripakis Isabelle feedback (Round 4); Mathlib Myhill–Nerode; CSLib minimal DFA/W-state/Kolmogorov counting. Search-based, not proof-assistant verified in this lane.

### R7-U04 — Fetch/verification gaps
- Direct fetches failed: R7-S19 Lohrey 2006 PDF (search/source_check only); R7-S16 Sutner 1995 (abstract only); R7-S13 Epperlein published chapter/dissertation (talk read); R7-S24 Kari 2005 survey; R7-S09 Kahn 1974 text extraction empty; R7-S23 Hedlund 1969; R7-S21 Bille et al. journal (reported via R7-S20).
- `source_check` returned unclear (0.30) for R7-S01, R7-S18, R7-S17, R7-S10, R7-S12, R7-S06; passages checked manually.
- Theorem numbers marked “reported” are not independently verified: Sutner 1995 (no numbering used), Lohrey finite-monoid dichotomy theorem number, Epperlein published chapter pagination, Neary–Woods thesis theorem numbers (search snippet; ICALP/preprint numbering read directly), Kurka–Nasu exponent in R7-S13, Hedlund theorem number.
