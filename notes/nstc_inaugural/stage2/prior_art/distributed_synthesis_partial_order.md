# Prior Art: Distributed Synthesis, Partial-Order/Trace Semantics, I/O Automata, Causal Consistency, Epistemic Knowledge, Clocks, Private Actions, and Resource Bounds

*Necessary Spacetime of Computation — stage 2, prior-art lane `distributed_synthesis_partial_order`.*
*Status: literature survey completed; no executable experiments run in this lane. Scope: distributed synthesis from temporal specifications; asynchronous/partial-order/true-concurrency semantics; I/O automata and message passing; causal consistency; epistemic distributed/common knowledge; local and vector clocks; private/internal actions; and resource/impossibility bounds.*

*Cross-reference: `notes/nstc_inaugural/prior_art/automata_residuals.md` already covers Moore/Myhill–Nerode residuals, Mazurkiewicz traces and Zielonka's asynchronous-automata theorem (briefly), Petri-net region synthesis, bisimulation, and Chandy–Lamport snapshots. This memo does not duplicate those entries; it goes deeper on distributed synthesis, partial-order semantics, I/O automata, consistency, epistemology, clocks, and lower bounds.*

*Verification convention: claims marked **[primary inspected]** come from a PDF or page I fetched and read in this lane. Claims marked **[metadata/secondary]** come from publisher/index/abstract records or secondary summaries; exact theorem labels are flagged when not directly inspected. Do not upgrade a metadata-only citation to load-bearing status without a primary check.*

---

## 0. Executive synthesis

1. **Distributed synthesis is the closest established "global behavior → local processes" inverse problem, and it is sharply architecture-dependent.** Pnueli–Rosner (1990) show undecidability for general architectures (already two independent processes with a common environment) and nonelementary decidability for hierarchical one-way architectures; Kupferman–Vardi (2001) extend decidability to one-way chains/rings and two-way chains/rings with CTL* specifications, hidden/internal signals, and delayed or undelayed communication; Finkbeiner–Schewe (2005) characterize all synchronous shared-variable architectures as decidable **iff they have no information fork**, with an \(O(n^2 v)\) architecture check. **[primary inspected for KV; metadata/secondary for PR and FS]**
2. **The synthesis literature assumes the architecture, process decomposition, and communication topology as inputs.** It asks whether local programs exist for a fixed architecture and temporal specification, not which architectures are admissible or Pareto-optimal for a given observed behavior. The nonelementary lower bound is a representation/complexity cost, not a physical-time or spatial lower bound.
3. **Partial-order and trace semantics remove the global interleaving as ontology, but only relative to a supplied independence alphabet or event structure.** Mazurkiewicz traces (given independence \(I\)), Pratt's pomsets, Grabowski's partial languages, Winskel's event structures, and Petri-net unfoldings all take the concurrency structure as specified. They provide the right semantic vocabulary for NSTC, but not an inverse theory that derives the process decomposition or dependence relation from behavior.
4. **I/O automata are explicitly asynchronous but still semantics-as-total-interleaving.** An execution is a finite/infinite sequence of actions; "behavior" is the external-action subsequence after deleting internal actions; fairness is a liveness assumption; composition identifies shared actions and transmits outputs instantaneously to all readers (broadcast). There is no global clock, but there is a total order of events in each execution and no primitive notion of simultaneous independent events. **[primary inspected]**
5. **Local clocks and vector clocks turn causal order into a resource-bounded representation problem.** Lamport (1978) gives the happens-before partial order, the Clock Condition \(a\to b \Rightarrow C(a)<C(b)\), and the scalar-clock implementation. Fidge (1988) and Mattern (1989) give vector clocks with exact order reflection; Mattern proves the lattice of consistent cuts is isomorphic to the lattice of possible time vectors (Theorem 9) and that \(e<e'\) iff \(C(e)<C(e')\). Charron-Bost (1991) proves a worst-case lower bound: \(N\)-process computations can have happened-before order dimension \(N\), so exact coordinatewise vector representations may require \(N\) components. **[primary inspected for Lamport and Mattern; metadata/secondary for Fidge and Charron-Bost]**
6. **"Dimension" in this literature is poset (Dushnik–Miller) order dimension, not spatial dimension.** Mattern's comparison to Minkowski space-time is an explicit structural analogy (his §9), not a derivation of metric geometry from computation. Vector-clock size is a resource cost for exact causal timestamping relative to a given process/event structure.
7. **Causal consistency gives a clean operational separation of causality, visibility, arbitration, and real-time observation.** In the Viotti–Vukolić/Burckhardt formulation, \(hb=(so\cup vis)^+\), causal visibility is \(hb\subseteq vis\), causal arbitration is \(hb\subseteq ar\), and causal consistency is their conjunction with return-value consistency. Concurrent writes may be seen in different orders by different replicas. Real-time causal consistency adds \(rb\subseteq ar\), where real time is an a-posteriori observer notion, not available to processes. **[primary inspected]**
8. **Epistemic distributed knowledge is a fixed-run, observer-relative notion with sharp impossibility theorems.** Halpern–Moses (1990) define knowledge from local histories/views, prove the knowledge, distributed-knowledge, and common-knowledge operators are S5 (Proposition 1), show coordinated attack requires common knowledge (Proposition 4), and prove common knowledge is unattainable under unreliable communication (Theorem 5), unbounded message delay (Theorem 7), and temporal imprecision (Theorem 8). They also define timestamped common knowledge (Theorem 12), showing how local clocks soften the impossibility. **[primary inspected]**
9. **Private/internal actions are where observer models diverge.** Trace semantics deletes internal actions entirely, so internal computation is invisible; epistemic models distinguish runs by full local histories (which can include internal events); I/O automata allow a hiding operator that converts visible actions into internal ones. The NSTC exact-lab observation that silent internal events create unbounded height/width ambiguity is an exact finite witness of this general phenomenon, not a new semantic principle.
10. **Resource bounds and impossibility results are model-scoped, and usually fix the architecture and one resource axis.** FLP (asynchronous deterministic consensus, one crash), Byzantine agreement (\(n>3m\) for oral messages), wait-free consensus numbers, Linial's \(\Omega(\log^* n)\) LOCAL lower bound, population-protocol finite-state limits, clock-synchronization bounds, and synchronizer overhead each expose a specific hidden assumption (timing, faults, primitive power, graph, anonymity, clock uncertainty). None yields a general spacetime geometry theorem.
11. **Bottom line for Necessary Spacetime.** These literatures provide rigorous tools for (a) local-process synthesis under fixed architecture, (b) true-concurrency and event-poset semantics, (c) trace-equivalence and internal-action hiding, (d) causal/visibility/arbitration distinctions, (e) observer-relative knowledge and its impossibilities, (f) intrinsic combinatorial measures of a given causal order (order dimension, cut lattice), and (g) model-scoped resource lower bounds. They do **not** provide an architecture-variable inverse theory with a resource vector, nor a derivation of spatial metric/dimension from computation; most also quietly assume a fixed global run space, fixed process partition, or synchronous/interleaving schedule. That remains the NSTC gap.

---

## 1. Distributed synthesis: global specification → local processes

### 1.1 Pnueli–Rosner (1990): undecidability and hierarchical nonelementary decidability

- **A. Pnueli and R. Rosner, "Distributed Reactive Systems Are Hard to Synthesize," *Proceedings of the 31st Annual Symposium on Foundations of Computer Science (FOCS)*, 1990, vol. II, pp. 746–757.** DOI: [10.1109/FSCS.1990.89597](https://doi.org/10.1109/FSCS.1990.89597). **[metadata/secondary]**
- Model: finite-state distributed reactive systems; given a distributed architecture and a propositional temporal specification, construct one finite-state program per processor so that their joint **synchronous** behavior satisfies the specification under every environment input.
- Main results as reported in the abstract/secondary literature and in the primary-inspected account of Kupferman–Vardi (2001, §1):
  - **Undecidability for general architectures.** There is an architecture — in fact a very simple one with two independent processes \(P_1,P_2\) interacting with the same environment, \(I_1\cap(O_2\cup H_2)=\emptyset\) and \(I_2\cap(O_1\cup H_1)=\emptyset\) — such that realizability of an LTL formula is undecidable; the construction encodes halting of deterministic Turing machines (reduction from Pnueli–Rosner 1979 multi-person alternating Turing machines). **[primary inspected via KV p. 1–2]**
  - **Hierarchical (one-way chain) decidability.** If processes are linearly ordered and information flows in one direction, realizability for LTL is **nonelementary decidable**. **[primary inspected via KV p. 1–2]**
- **Caveat:** exact theorem numbers inside PR90 were not inspected (publisher/IEEE text not directly fetched; the PR90 account here is mediated by KV's summary and indexed abstracts). Do not cite an internal PR90 theorem number without inspecting the paper.

### 1.2 Kupferman–Vardi (2001): broader decidable architectures with hidden signals and delays

- **O. Kupferman and M. Y. Vardi, "Synthesizing Distributed Systems," *Proceedings of the 16th Annual IEEE Symposium on Logic in Computer Science (LICS)*, 2001, pp. 389–398.** DOI: [10.1109/LICS.2001.932514](https://doi.org/10.1109/LICS.2001.932514). Inspected author PDF: [cs.rice.edu/~vardi/papers/lics01.pdf](https://www.cs.rice.edu/~vardi/papers/lics01.pdf). **[primary inspected; OCR degraded]**
- Model (from inspected text, §3): \(n\) processes \(P_i\) with input \(I_i\), output \(O_i\), and hidden/internal signals \(H_i\); strategies \(f_i:(2^{I_i})^*\to 2^{O_i\cup H_i}\). Architectures: one-way chain, one-way ring, two-way chain, two-way ring. Communication may be delayed or undelayed; each signal written by one process but readable by several (broadcast-style shared signals). Specification is CTL* (subsumes LTL).
- **Theorem 5.2** (inspected p. 8): *The synthesis problem for CTL* and one-way chains is nonelementary decidable.* The proof yields \(n\)-exp\((\,|\varphi|\,)\) size for the final automaton and uses alternating Rabin tree automata (Theorem 2.1, 3.1, 4.1–4.4). The abstract states the same decidability/nonelementary result for the four classes (one-way/two-way chains and rings), allowing hidden internal variables and communication with or without delay. **[primary inspected for Theorem 5.2 and abstract; ring theorem number not captured by OCR]**
- **Caveat:** The paper explicitly assumes processes are collaborative and the environment adversarial (p. 5, footnote 2); it also assumes a single writer per signal (\(O_i\cap O_j=\emptyset\)) and maximal environments. Communication delay is modeled by a tree transformation (`delay`), not by arbitrary asynchronous interleavings of local steps. The paper says "asynchronous" extensions are referenced but the core construction here is synchronous rounds of signal valuations.

### 1.3 Pnueli–Rosner (1989): single asynchronous reactive module

- **A. Pnueli and R. Rosner, "On the Synthesis of an Asynchronous Reactive Module," *Automata, Languages and Programming (ICALP 1989)*, LNCS 372, pp. 652–671.** DOI: [10.1007/BFb0035790](https://doi.org/10.1007/BFb0035790). **[metadata/secondary]**
- Reported result: for a **single** asynchronous module with finite-valued input/output and LTL specification, an asynchronous implementation exists iff a derived synchronous specification with scheduling variables is realizable; finite-domain realizability is decidable, with a doubly-exponential time/space bound in the original method. This is a single-module result, distinct from multi-process architecture undecidability. **[metadata/secondary; exact theorem number not inspected]**

### 1.4 Finkbeiner–Schewe (2005): information-fork criterion for all synchronous architectures

- **B. Finkbeiner and S. Schewe, "Uniform Distributed Synthesis," *LICS 2005*, pp. 321–330.** DOI: [10.1109/LICS.2005.53](https://doi.org/10.1109/LICS.2005.53). Inspected LICS archive abstract page: [lics.siglog.org/archive/2005/FinkbeinerSchewe-UniformDistributedS.html](https://lics.siglog.org/archive/2005/FinkbeinerSchewe-UniformDistributedS.html). **[primary inspected: abstract page only]**
- Architecture: directed graph, nodes are processes (environment special), communicating **synchronously** through shared variables attached to edges; a variable may appear on multiple outgoing edges, allowing broadcast.
- **Main result (abstract):** *information forks* are a comprehensive criterion characterizing all architectures with an undecidable synthesis problem. For an architecture with \(n\) processes and \(v\) variables, whether the synthesis problem is decidable can be checked in \(O(n^2\cdot v)\) time. A uniform synthesis algorithm works for all decidable cases and all \(\mu\)-regular tree specification languages including the \(\mu\)-calculus. Undecidability holds already for LTL or, alternatively, CTL.
- **Interpretation:** the obstruction is not merely "distributed" but *incomparable information*: two unknown processes can each receive environment information the other cannot infer, forcing coordination without common knowledge. This is a formal architecture-level information-flow criterion.
- **Caveat:** synchronous shared-variable model; not a partial-order/asynchronous model, and not architecture synthesis for an unspecified topology (the graph is given). Exact internal theorem numbers were not inspected.

### 1.5 Schewe (2014): undecidability with very weak specifications

- **S. Schewe, "Distributed Synthesis Is Simply Undecidable," *Information Processing Letters* 114(4) (2014), 203–207.** DOI: [10.1016/j.ipl.2013.11.012](https://doi.org/10.1016/j.ipl.2013.11.012). **[metadata/secondary]**
- Reported result: in the classical synchronous Pnueli–Rosner setting, distributed synthesis is undecidable even for the safety and reachability fragments of \(\mathrm{LTL}\cap\mathrm{ACTL}\), and for the corresponding LTL/ACTL fragments. This removes the objection that undecidability requires rich \(\omega\)-regular/LTL specifications.

### 1.6 Bounded synthesis and causal-memory synthesis

- **S. Schewe and B. Finkbeiner, "Bounded Synthesis," *ATVA 2007*, LNCS 4762, pp. 474–488.** DOI: [10.1007/978-3-540-75596-8_33](https://doi.org/10.1007/978-3-540-75596-8_33). **[metadata/secondary]**
  - Reported: given an LTL specification and a finite bound on implementation states, bounded synthesis reduces to SAT and is decidable even for architectures whose unbounded distributed synthesis problem is undecidable. The bound bounds implementation memory/states, not solver time; iterating the bound yields a semi-decision procedure, not a proof of nonexistence.
  - **NSTC relevance:** bounded synthesis is the natural bridge from synthesis to finite resource tradeoffs, but it bounds only state count and fixes the architecture; it does not model communication volume, causal depth, or clock/synchronization cost. Exact complexity claims (e.g. NP-hardness) were not audited here.
- **B. Finkbeiner and E.-R. Olderog, "Petri Games: Synthesis of Distributed Systems with Causal Memory," *Information and Computation* 253 (2017), 181–203.** DOI: [10.1016/j.ic.2016.07.006](https://doi.org/10.1016/j.ic.2016.07.006). **[metadata/secondary]**
  - Orientation only: game-based synthesis where processes have causal memory and partial-order information; relevant as a rare synthesis model with an explicit causal/partial-order memory structure. Exact theorem statements were not audited in this lane (also flagged in the stage-1 automata memo).

### 1.7 NSTC gaps from distributed synthesis

- **Architecture given, not derived.** The central NSTC question (which architectures/geometries can realize a behavior?) is the inverse of the synthesis question (given architecture, find local programs). The information-fork criterion is a *decidability* boundary, not a geometric or resource-frontier characterization.
- **Synchronous rounds vs asynchronous events.** PR90, KV01, and FS05 use synchronous rounds / shared signal valuations; PR89 handles a single asynchronous module by synchronization-variable encoding. None provides a clock-free multi-process inverse theory with concurrency as incomparability.
- **Specifications and observers are global.** The specification is temporal logic evaluated on global computation trees by an omniscient observer/environment; the local processes see only their input histories. NSTC must declare this observer split explicitly.
- **Resource cost is state bound or nonelementary blowup, not spacetime.** The nonelementary lower bound is a complexity blowup of the automata construction (KV Theorem 5.2 proof), not a physical time/space or metric lower bound.

---

## 2. Asynchronous, partial-order, and trace semantics

### 2.1 Lamport (1978): happened-before as a partial order

- **L. Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," *Communications of the ACM* 21(7) (1978), 558–565.** DOI: [10.1145/359545.359563](https://doi.org/10.1145/359545.359563). Inspected author-hosted copy: [cs.uky.edu/~manivann/cs570/Lamport.pdf](https://www.cs.uky.edu/~manivann/cs570/Lamport.pdf). **[primary inspected]**
- **Definition (p. 2 of PDF):** \(a\to b\) is the smallest relation satisfying (1) same-process order, (2) send before corresponding receive, (3) transitivity. It is an irreflexive partial order; distinct \(a,b\) are concurrent if neither \(a\to b\) nor \(b\to a\). Events in a process are defined to have an a-priori total order. **The choice of event granularity affects the ordering** (Lamport's footnote 1: interrupt setting vs interrupt handling; message receipt order may depend on implementation).
- **Clock Condition (p. 3):** for all events \(a,b\): \(a\to b \Rightarrow C(a)<C(b)\). Converse is not required (concurrent events can get different scalar times). Implementation rules IR1 (increment local counter between successive events) and IR2 (timestamp messages; on receipt advance clock past message timestamp) suffice. The total order \(\prec\) uses clock values plus a fixed process tie-breaker; it extends \(\to\) but is not unique. Different scalar clocks yield different total orders.
- **Anomalous behavior (§ after mutual exclusion):** external/causal precedence not mediated by messages (e.g., a phone call) can be missed; physical clocks are introduced to satisfy a Strong Clock Condition. Lamport explicitly notes "the entire concept of failure is only meaningful in the context of physical time" (p. 5): without physical time, a failed process cannot be distinguished from a paused one. This is a key hidden-resource caveat for NSTC's no-global-clock models.
- **NSTC relevance:** this is the canonical statement that causality is a partial order defined relative to a chosen process/event decomposition and message-passing structure, and that scalar total orders are lossy extensions. It is established prior art, not NSTC's invention.

### 2.2 Pomsets, partial languages, event structures, traces

- **V. R. Pratt, "Modeling Concurrency with Partial Orders," *International Journal of Parallel Programming* 15(1) (1986), 33–71.** DOI: [10.1007/BF01379149](https://doi.org/10.1007/BF01379149). **[metadata/secondary]**
  - Pomsets (partially ordered multisets) model concurrent processes directly as labeled partial orders rather than as sets of interleavings; compositions (sequential, parallel, nondeterministic choice) act on pomsets. NSTC relevance: establishes labeled partial orders as first-class behavior objects.
- **J. Grabowski, "On Partial Languages," *Fundamenta Informaticae* 4(2) (1981), 427–498.** DOI: [10.3233/FI-1981-4301](https://doi.org/10.3233/FI-1981-4301). **[metadata/secondary]**
  - Partial languages as sets of labeled partial orders; examines partial languages defined by Petri nets and safe Petri nets, closure operations and trace-language connections. Caveat: pagination sometimes quoted 428–498; use journal contents (427–498).
- **M. Nielsen, G. Plotkin, and G. Winskel, "Petri Nets, Event Structures and Domains, Part I," *Theoretical Computer Science* 13(1) (1981), 85–108.** DOI: [10.1016/0304-3975(81)90112-2](https://doi.org/10.1016/0304-3975(81)90112-2). **[metadata/secondary]**
  - Event structures \((E,\le,\#)\) with causal order and conflict; configurations are conflict-free, causally closed event sets. Establishes the correspondence between Petri-net unfolding processes and event structures/domains for concurrency.
- **G. Winskel, "Event Structures," in *Advances in Petri Nets 1986, Part II*, LNCS 255, Springer, 1987.** DOI: [10.1007/3-540-17906-2_31](https://doi.org/10.1007/3-540-17906-2_31). **[metadata/secondary; already cited in automata memo]**
- **A. Mazurkiewicz, "Concurrent Program Schemes and Their Interpretations," DAIMI Report PB-78, Aarhus, 1977.** DOI: [10.7146/dpb.v6i78.7691](https://doi.org/10.7146/dpb.v6i78.7691). **V. Diekert and G. Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995.** DOI: [10.1142/2563](https://doi.org/10.1142/2563). **[metadata/secondary; Mazurkiewicz also covered in automata memo]**
  - A Mazurkiewicz trace is an equivalence class of words under commutation of independent letters, determined by a fixed independence alphabet \((A,I)\). Its dependence graph is a labeled poset; linearizations are exactly the equivalent words. Foata normal form gives a canonical representative.
  - **Relationship to the NSTC exact lab:** the exact lab's observer sees the set \(L(W)\) of linear extensions of a labeled poset \(W\). For a single trace, \(L(W)\) is one commutation class. The exact lab's minimal witness \(a<b<c\), \(L=\{abc\}\), shows that a comparable pair \((a,c)\) need not be an adjacent-swap pair in any linearization. This is not a contradiction of trace theory: trace theory forms the dependence graph by transitive closure of dependence edges, and a single trace's dependence relation is not recovered merely by listing which adjacent positions can swap in observed words. It is, however, a precise warning for NSTC reconstruction: **event-level causal comparability (the transitive closure) is not equivalent to directly observed adjacent commutation, and an observed language can hide transitive causal edges.** (This is an NSTC exact-lab formulation/observation; the underlying trace/poset facts are established.)
- **Asynchronous automata (cross-reference):** Zielonka 1987, DOI [10.1051/ita/1987210200991](https://doi.org/10.1051/ita/1987210200991), and Genest–Muscholl 2006, DOI [10.1007/11787006_48](https://doi.org/10.1007/11787006_48): recognizable trace languages are recognized by finite deterministic asynchronous automata, with exponential/doubly-exponential costs; the domain map \(dom:\Sigma\to 2^P\setminus\{\emptyset\}\) (hence process decomposition and independence) is an input. See `automata_residuals.md` §3.2 for details. **[secondary/general knowledge; details in prior memo]**

### 2.3 True concurrency vs interleaving: why NSTC must declare its semantics

- **Interleaving semantics** represents a concurrent run as a total sequence of atomic actions; concurrency is modeled by having multiple possible interleavings. **Trace semantics** quotients interleavings by commutation of independent actions. **Event-structure/Petri-unfolding semantics** makes concurrency primitive (incomparable events; conflict for branching). **Pomsets** make labeled partial orders primitive.
- **Key caveat for NSTC:** an interleaving language (such as the exact lab's \(L(W)\) or an I/O-automaton trace set) does not by itself identify the partial order; different posets can have the same linear-extension language (e.g. \(L=\{aab\}\): two concurrent \(a\)'s before \(b\) vs chain \(a<a<b\)). This is exactly the exact lab's smallest non-identifiability witness. The prior-art background is the elementary order-theory fact that a finite poset is the intersection of its linear extensions, but the **language** is the set of linear extensions, and multiple labeled posets can share it; trace theory additionally fixes the independence alphabet. NSTC's inverse problem must not assume that a language determines a unique trace or event structure without additional assumptions (distinct event labels, dependence oracle, etc.).

### 2.4 NSTC gaps from partial-order semantics

- **Independence is supplied, not derived.** In Mazurkiewicz traces, \(I\) is given; in event structures, the conflict relation is given; in Petri nets, the net structure is given. Deriving process decomposition, event granularity, and independence from observed behavior is an NSTC-specific inverse problem.
- **Branching vs causal order.** Event structures carry conflict/branching; a single poset of a run does not. NSTC's current exact lab enumerates single runs (posets), so it cannot distinguish nondeterministic choice from concurrency in the way event structures can. This is a genuine modeling gap, not a solved issue.
- **No metric geometry.** Partial orders give causal precedence and incomparability; they do not by themselves supply distance, volume, dimension (except combinatorial notions such as order dimension/width/height), curvature, or boundary. Mattern's Minkowski analogy (below) explicitly imports a space-time diagram picture; it is not a theorem that causal order determines a Lorentzian metric.

---

## 3. I/O automata, message passing, and private/internal actions

### 3.1 Lynch–Tuttle (1989): I/O automata definitions and composition

- **N. A. Lynch and M. R. Tuttle, "An Introduction to Input/Output Automata," *CWI Quarterly* 2(3) (1989), 219–246; also MIT/LCS/TM-373 (November 1988).** Inspected author PDF: [groups.csail.mit.edu/tds/papers/Lynch/CWI89.pdf](https://groups.csail.mit.edu/tds/papers/Lynch/CWI89.pdf). **[primary inspected]** No DOI verified for the CWI Quarterly article; cite report/URL.
- **Action signature and model (§3.1):**
  - Partition of actions into input \(in(S)\), output \(out(S)\), internal \(int(S)\); external \(ext(S)=in(S)\cup out(S)\); locally controlled \(local(S)=out(S)\cup int(S)\).
  - An I/O automaton has signature, state set, nonempty start states, transition relation, and an equivalence relation partitioning locally controlled actions into primitive components (for fairness).
  - **Input-enabledness:** for every state \(s\) and input action \(\pi\), there is a transition \((s,\pi,s')\). The automaton cannot block input. This distinguishes I/O automata from CSP (Hoare), where input blocking is used.
  - **Executions** are alternating sequences of states and actions; finite or infinite. **Schedule** = action subsequence; **behavior** = subsequence of external actions. The semantics is explicitly a **trace semantics** (fair external action sequences). **[primary inspected, pp. 4–6]**
  - **Fairness (§3.3):** fair executions give each primitive component infinitely many opportunities to perform output/internal actions; fairness is an explicit liveness assumption, not derived from physics.
- **Composition (§3.2):**
  - Strong compatibility: \(out(S_i)\cap out(S_j)=\emptyset\), \(int(S_i)\cap acts(S_j)=\emptyset\), and no action belongs to infinitely many component signatures.
  - Composition identifies an output action of one component with input actions of all other components having that action; all such components take a step simultaneously. Outputs are transmitted **instantaneously** to all readers — a broadcast/synchronous-rendezvous communication primitive. [pp. 9–10]
  - **Proposition 1:** an execution of a composition projects to an execution of each component (and similarly for schedules/behaviors). **Proposition 2:** executions of components can be pasted into a composition execution when their action subsequences agree. **Proposition 3:** schedules/behaviors of components paste to the composition. Fair analogues: **Propositions 4–6**. **Proposition 7:** \(Scheds(A)=\prod_i Scheds(A_i)\), \(Behs(A)=\prod_i Behs(A_i)\), and fair analogues. **[primary inspected]**
  - **Hiding (§3.2):** for \(\Phi\subseteq acts(S)\), \(hide_\Phi S\) removes \(\Phi\) from input and output and adds it to internal. Hiding converts communication actions into internal actions, which then disappear from external behaviors. **[primary inspected]**
  - **Specification/implementation:** a problem is a schedule module \(P\); \(A\) implements \(P\) if same external signature and \(nb ehs(A)\subseteq nb ehs(P)\); \(A\) solves \(P\) if \(fairb ehs(A)\subseteq fairb ehs(P)\). **Proposition 11:** if \(A_i\) solves \(P_i\) for all \(i\), then the composition solves the composition of the problems. **Proposition 12:** a possibilities mapping from \(A\) to \(B\) implies \(A\) implements \(B\). **[primary inspected]**
- **Key semantic observations for NSTC:**
  - **No global clock**, but **each execution is a total sequence** of actions; concurrency is interleaving. There is no primitive simultaneous independent action (unlike Pnueli–Rosner's synchronous rounds or Mazurkiewicz traces).
  - **Communication is instantaneous broadcast** across shared action names; message delays/channels must be modeled as explicit automata (e.g., channel automata in Lynch's book), and fairness/liveness must be assumed.
  - **Internal actions are unobservable in traces**, and hiding can make any communication private. This creates an exact observer gap: trace-equivalent implementations can have arbitrary internal dynamics.
  - **Process decomposition is supplied** by the component set and signatures; the composition theorem is modular verification, not architecture discovery.
  - The model is **nondeterministic**; trace inclusion is the implementation preorder, which is coarser than simulation/bisimulation (cf. automata memo).

### 3.2 Simulations and trace inclusion

- **N. A. Lynch and F. W. Vaandrager, "Forward and Backward Simulations: I. Untimed Systems," *Information and Computation* 121(2) (1995), 214–233.** DOI: [10.1006/inco.1995.1134](https://doi.org/10.1006/inco.1995.1134). Author-hosted PDF: [pure.uva.nl/ws/files/977588/1153_12073y.pdf](https://pure.uva.nl/ws/files/977588/1153_12073y.pdf). **[metadata/secondary; PDF not fetched in this lane]**
  - Reported theorem labels (from indexed abstract/passages): **Theorem 3.10** forward simulation soundness (\(A\preceq_F B\Rightarrow A\preceq_T B\)); **Theorem 3.17** backward simulation soundness (including image-finite variant); **Theorem 3.22** completeness: if \(A\preceq_T B\), there is an intermediate \(C\) with \(A\preceq_F C\preceq_B B\).
  - **Caveat:** these are proof rules/soundness results for trace inclusion, not canonical minimality or inverse architecture theorems. Exact labels should be rechecked if used load-bearing.

### 3.3 Process algebras, CSP, CCS, Actors, and message passing

- **C. A. R. Hoare, "Communicating Sequential Processes," *Communications of the ACM* 21(8) (1978), 666–677.** DOI: [10.1145/359576.359585](https://doi.org/10.1145/359576.359585). **[metadata/secondary]**
  - CSP uses synchronous communication with input blocking/guards; distinguishes internal (silent) from external actions. I/O automata explicitly contrast their input-enabledness with CSP's blocking (Lynch–Tuttle pp. 2–3).
- **R. Milner, *A Calculus of Communicating Systems*, LNCS 92, Springer, 1980.** DOI: [10.1007/3-540-10235-3](https://doi.org/10.1007/3-540-10235-3). **[already cited in automata memo; metadata/secondary]**
  - CCS has silent/internal action \(\tau\), observational equivalence/bisimulation, and hiding. Private computation is modeled as unobservable \(\tau\)-moves; observational equivalence weakens bisimulation to ignore \(\tau\).
- **G. A. Agha, *Actors: A Model of Concurrent Computation in Distributed Systems*, MIT Press, 1986.** ISBN-13 978-0-262-01141-4 / 978-0-262-51141-4 (paperback). **[metadata/secondary]**
  - Actor model: message-driven, asynchronous, each actor has private local state and processes one message at a time; no global shared memory or clock. Relevant as the message-passing/private-state lineage, but actor systems still assume an addressed set of actors and message delivery/fairness semantics.
- **Shared-memory vs message-passing:** Lamport 1986 Part I/II (*Distributed Computing* 1(2):77–85, 86–101; DOIs [10.1007/BF01786227](https://doi.org/10.1007/BF01786227), [10.1007/BF01786228](https://doi.org/10.1007/BF01786228)) formalize asynchronous interprocess communication in terms of causal order of send/receive events and registers. Herlihy's wait-free hierarchy (below) shows that the communication primitive/type (read-write vs compare-and-swap, etc.) changes computability — a resource-model dependence NSTC must expose. **[metadata/secondary]**

### 3.4 NSTC gaps from I/O automata and message passing

- **Total interleaving vs partial order.** I/O automata are a trace model over total action sequences. Even with no global clock, a single execution has a global serialization; true concurrency (incomparable events) is not primitive. Any NSTC "partial-order architecture" claim citing I/O automata must add a bridge theorem (e.g., which interleavings correspond to the same partial run, or why independent actions commute).
- **Instantaneous broadcast composition.** Outputs are delivered simultaneously with the output step to all components sharing the action. This is a synchronization/shared-memory primitive; physical signaling costs and delays are not in the core model.
- **Private actions are completely hidden.** Trace equivalence cannot distinguish internal computations; this is exactly why exact-lab's silent-event construction has unbounded ambiguity. NSTC needs explicit resource accounting (state, internal event count, energy/time) if internal actions are to be inferred.
- **Fixed interface/decomposition.** The set of actions and their ownership are supplied; the composition theorem does not derive the component graph from behavior.

---

## 4. Local clocks, vector clocks, and order dimension

### 4.1 Lamport scalar clocks (summary)

From Lamport 1978 **[primary inspected]**:
- Happened-before \(\to\) is a strict partial order; Clock Condition \(a\to b\Rightarrow C(a)<C(b)\); IR1/IR2 implement scalar logical clocks.
- Scalar clocks do not characterize concurrency (the converse fails). A tie-breaker gives a total order extending \(\to\), but it is not unique and depends on the clock system.
- Physical clocks and a Strong Clock Condition are introduced to handle precedence not mediated by messages; physical clock synchronization has error bounds (Lamport derived a bound under bounded drift/delay assumptions).

### 4.2 Fidge (1988) and Mattern (1989): vector clocks and cut lattices

- **C. J. Fidge, "Timestamps in Message-Passing Systems That Preserve the Partial Ordering," *Proceedings of the 11th Australian Computer Science Conference*, 10(1) (1988), 56–66.** No DOI verified; inspected URL [cs.uky.edu/~manivann/cs570/Fidge.pdf](https://www.cs.uky.edu/~manivann/cs570/Fidge.pdf) (not fetched). **[metadata/secondary]**
  - Vector timestamps associated with events; reported equivalence \(e\to f \iff V(e)<V(f)\) componentwise, with incomparable vectors iff concurrent.
- **F. Mattern, "Virtual Time and Global States of Distributed Systems," in *Parallel and Distributed Algorithms* (M. Cosnard et al., eds.), North-Holland, 1989, pp. 215–226.** No DOI verified; author-hosted/edited PDF inspected: [pages.cs.wisc.edu/~remzi/Classes/739/Papers/mattern89.pdf](https://pages.cs.wisc.edu/~remzi/Classes/739/Papers/mattern89.pdf). **[primary inspected]**
  - Event structure \((E,<)\): events are send, receive, or internal; \(e<e'\) is the transitive closure of local process order and send-before-receive. **[§2, p. 121]**
  - **Definition 1:** a cut is a finite subset \(C\subseteq E\) closed under local (process) order. **Definition 2:** \(C_1\) later than \(C_2\) iff \(C_1\supseteq C_2\). **Theorem 1:** cuts form a lattice under \(\cup,\cap\). **Definition 3:** a cut is *consistent* if \(e\in C\) and \(e'<e\) implies \(e'\in C\). **Theorem 2:** consistent cuts form a sublattice. **Theorem 3:** no two cut events of a consistent cut are causally related. **Theorem 4:** for any consistent cut there is an equivalent time diagram where all cut events are simultaneous. **[primary inspected pp. 122–124]**
  - **Definition 4:** vector order \(\le,<,\parallel\) (componentwise; equal iff all components equal; \(\parallel\) = incomparable). **Definition 5:** global time of cut \(X\): \(t_X=\sup(C(c_1),\dots,C(c_n))\). **Theorem 5:** at any real-time instant, \(\forall i,j: C_i[i]\le C_j[i]\) (each process has the most accurate knowledge of its own component). **Theorem 6:** \(X\) is consistent iff \(t_X=(C(c_1)[1],\dots,C(c_n)[n])\). **[primary inspected pp. 126–127]**
  - **§8 "The structure of vector time":** **Theorem 7:** \((\mathbb{N}^n,\le)\) is a lattice. **Theorem 8:** possible time vectors of an event set \(E\) form a sublattice. **Theorem 9:** the lattice of consistent cuts and the lattice of possible time vectors are **isomorphic** (the main isomorphism). **Theorem 10:** \(\forall e,e'\in E: e<e' \iff C(e)<C(e')\) and \(e\parallel e'\iff C(e)\parallel C(e')\). **Theorem 11:** if \(e\) occurs at \(P_i\), then for \(e'\ne e\): \(e<e'\iff C(e)[i]\le C(e')[i]\). **Theorem 12:** when clock \(C_i\) ticks, \(\exists j: C_i<C_j\) (snapshot liveness). **[primary inspected pp. 127–129]**
  - **Minkowski analogy (§9, p. 128):** Mattern explicitly compares vector time to Minkowski relativistic space-time: light cones ↔ future/past cones of events, Lorentz transformations ↔ causality-preserving "rubber-band" transformations, and the lattice of cuts ↔ intersection of light cones. **Caveat:** this is a mathematical analogy/visualization, not a derivation of spatial geometry or a metric from computation; Mattern assumes a process/event structure and \(n\)-component vectors as the time domain.
- **Primary-source status caveat:** Mattern's PDF is an edited version of the 1988 workshop paper; theorem numbers are from the extracted edited version (Theorems 1–12, Definitions 1–5). Fidge's primary PDF was not fetched; the Fidge–Mattern equivalence is standard and also corroborated by Mattern Theorem 10.

### 4.3 Charron-Bost (1991): vector-clock size and poset dimension

- **B. Charron-Bost, "Concerning the Size of Logical Clocks in Distributed Systems," *Information Processing Letters* 39(1) (1991), 11–16.** DOI: [10.1016/0020-0190(91)90055-M](https://doi.org/10.1016/0020-0190(91)90055-M) (publisher page [sciencedirect.com/science/article/abs/pii/002001909190055M](https://www.sciencedirect.com/science/article/abs/pii/002001909190055M)). **[metadata/secondary; publisher 403 in this lane]**
- **Result (as reported in multiple independent secondary summaries, incl. Mattern's seminar survey and Raynal's distributed algorithms text):** for every \(N\), there is a distributed computation on \(N\) processes whose happened-before partial order has **order dimension \(N\)** (minimum number of linear orders whose intersection is the poset). Since a poset of dimension \(N\) embeds in \((\mathbb{R}^k,<)\) under componentwise order only if \(k\ge N\), any coordinatewise vector representation that exactly captures causality needs \(N\) coordinates in the worst case; standard \(N\)-component vector clocks are worst-case optimal.
- **Caveats:** (i) the lower bound concerns exact representation of the happened-before order in coordinatewise vector order, not every possible encoding (e.g. event IDs, hashing, compressed timestamps, or weaker approximate clocks); (ii) it is a worst-case statement over computations, not a claim that every \(N\)-process execution requires \(N\) components; (iii) "dimension" is Dushnik–Miller order dimension of a given poset, not spatial dimension or metric dimension. The primary PDF was not inspected; verify theorem numbering before load-bearing use.

### 4.4 Clock synchronization and synchronizer costs

- **J. Lundelius and N. A. Lynch, "An Upper and Lower Bound for Clock Synchronization," *Information and Control* 62(2–3) (1984), 190–204.** DOI: [10.1016/S0019-9958(84)80033-9](https://doi.org/10.1016/S0019-9958(84)80033-9). **[metadata/secondary]**
  - Tight bound \(\varepsilon(1-1/n)\) for \(n\) processes when message-delivery uncertainty is \(\varepsilon\) (reported from abstract/index; exact theorem number not inspected). This quantifies a fundamental cost of making local clocks agree without a global clock.
- **J. Y. Halpern, N. Megiddo, and A. A. Munshi, "Optimal Precision in the Presence of Uncertainty," *Journal of Complexity* 1(2) (1985), 170–196.** DOI: [10.1016/0885-064X(85)90010-X](https://doi.org/10.1016/0885-064X(85)90010-X) (preliminary STOC 1985 version, pp. 346–355). **[metadata/secondary]**
  - Optimal clock precision under uncertainty; relevant to the tradeoff between synchronization accuracy and communication/uncertainty.
- **B. Awerbuch, "Complexity of Network Synchronization," *Journal of the ACM* 32(4) (1985), 804–823.** DOI: [10.1145/4221.4227](https://doi.org/10.1145/4221.4227). Author-hosted PDF: [groups.csail.mit.edu/tds/papers/Awerbuch/JACM85.pdf](https://groups.csail.mit.edu/tds/papers/Awerbuch/JACM85.pdf) (not fetched). **[metadata/secondary]**
  - Synchronizers simulate synchronous algorithms/rounds on asynchronous networks, with explicit message/time overhead; different synchronizer classes trade message complexity for time. This is direct prior art that a "global clock/round" is not free: it must be simulated at a communication cost.
- **Halpern–Moses Theorems 8 and 12** (below) connect temporal imprecision to epistemic impossibility: with bounded-but-uncertain message delays and uncertain start times, no new fact becomes common knowledge; a global clock would remove temporal imprecision and permit time to be common knowledge.

### 4.5 NSTC gaps from clocks

- **Vector clocks require a given process partition and event set.** The dimension bound is relative to that partition; it does not derive decomposition.
- **Order dimension ≠ physical/spatial dimension.** Conflating Dushnik–Miller dimension with geometric dimension would be a category error; NSTC can legitimately ask whether an invariant like order dimension (or width/height/cut-lattice structure) is forced by behavior, but should label it "causal/order dimension," not spatial dimension.
- **Resource cost is exact causal representability.** Charron-Bost's bound is a resource lower bound on timestamps for an observer who must decide causality exactly. This is the closest prior art to an NSTC-style "cost of causal observability," but assumes the poset is known/given and counts vector components, not bits or messages.
- **Clock synchronization bounds show that approximate physical clocks require uncertainty/communication assumptions.** NSTC's no-primitive-clock stance must either derive such synchronization from resources or retain logical/partial-order time only.

---

## 5. Causal consistency in distributed storage

### 5.1 Ahamad et al. (1995): causal memory

- **M. Ahamad, G. Neiger, J. E. Burns, P. Kohli, and P. W. Hutto, "Causal Memory: Definitions, Implementation, and Programming," *Distributed Computing* 9(1) (1995), 37–49.** DOI: [10.1007/BF01784241](https://doi.org/10.1007/BF01784241). **[metadata/secondary; Georgia Tech PDF returned 403]**
- Reported: each process must see a serialization of its own operations and visible writes that respects causal order; reads return the latest preceding write to that location in that serialization; concurrent writes may be seen in different orders by different processes, so causal memory is weaker than sequential consistency. The paper gives a message-passing implementation and discusses when sequentially consistent programs remain correct under causal memory. Exact internal definition/theorem numbers were not inspected; the definitions below are from the inspected Viotti–Vukolić survey.

### 5.2 Viotti–Vukolić (2016): formal causal-consistency definitions

- **P. Viotti and M. Vukolić, "Consistency in Non-Transactional Distributed Storage Systems," *ACM Computing Surveys* 49(1) (2016), Article 19.** DOI: [10.1145/2926965](https://doi.org/10.1145/2926965); arXiv:[1512.00168v4](https://arxiv.org/abs/1512.00168v4); inspected author PDF: [vukolic.com/consistency-survey.pdf](https://vukolic.com/consistency-survey.pdf). **[primary inspected: extracted PDF]**
- Formal framework (§2, following Burckhardt 2014):
  - History \(H\): set of operations with process, type, object, input/output values, real-time invocation/return times `stime`, `rtime`.
  - Relations: `rb` (returns-before: \(a.rtime < b.stime\), i.e., real-time precedency), `ss` (same session/process), `so = rb ∩ ss` (session order), `ob` (same object), `concur = ob \ rb`.
  - Abstract execution \(A=(H,vis,ar)\): acyclic visibility relation `vis` (propagation of writes) and total arbitration order `ar` (conflict resolution: timestamps, consensus, central serializer, deterministic policy).
  - Happens-before: \(hb = (so\cup vis)^+\). **[Eq. 2]**
  - Return-value consistency \(\mathrm{RVAL}(F)\): every operation returns a value allowed by the replicated data type's context. **[Eq. 4]**
  - Predicates (§3.5, Table II): **CAUSAL VISIBILITY:** \(hb\subseteq vis\); **CAUSAL ARBITRATION:** \(hb\subseteq ar\); **CAUSALITY(F):** \(\mathrm{CAUSAL\ VISIBILITY}\wedge\mathrm{CAUSAL\ ARBITRATION}\wedge\mathrm{RVAL}(F)\). **[Eq. 26]**
  - **[Note]** The survey defines causal consistency with \(hb\subseteq vis\) and \(hb\subseteq ar\), where \(hb\) already includes `vis`; this is the "potential causality" reading from Lamport (1978) and Hutto–Ahamad (1990). Concurrent writes (not ordered by \(hb\)) may have different `ar`/serializations at different processes.
  - **CAUSAL+(F):** \(\mathrm{CAUSALITY}(F)\wedge\mathrm{STRONG\ CONVERGENCE}\). **[Eq. 27]** Strong convergence: reads with identical visible write sets return the same value (Eq. 17).
  - **REAL-TIME CAUSALITY(F):** \(\mathrm{CAUSALITY}(F)\wedge\mathrm{REAL\ TIME}\) where \(\mathrm{REAL\ TIME}\) is \(rb\subseteq ar\). **[Eq. 28]** Note the survey's correction: real-time causal consistency is *incomparable* with causal+ (it does not imply strong convergence), contrary to some informal classifications. **[primary inspected p. A:14]**
  - **Real time is an observer notion:** §2.1 p. A:4 explicitly says real time is used a posteriori by the modeler and is not accessible to processes during execution. This is an important hidden-observer assumption for NSTC.
- **Caveat:** this is a storage-consistency framework; processes, shared objects, and the operation set are given, and the history includes global real-time invocation/return timestamps. It is not an architecture-discovery or spacetime theory.

### 5.3 Mahajan–Alvisi–Dahlin (2011): availability/convergence tradeoff

- **P. Mahajan, L. Alvisi, and M. Dahlin, "Consistency, Availability, and Convergence," Technical Report TR-11-22, Computer Science Department, University of Texas at Austin, 2011; journal version *ACM Transactions on Computer Systems* 29(4) (2011), Article 12.** DOI: [10.1145/2063509.2063512](https://doi.org/10.1145/2063509.2063512); TR PDF [cs.utexas.edu/~dahlin/papers/cac-tr.pdf](https://www.cs.utexas.edu/~dahlin/papers/cac-tr.pdf) (fetch failed in this lane). **[metadata/secondary; abstract-level summary]**
- Reported main theorem: in an asynchronous system with omission failures and an unreliable network, **real-time causal consistency (RTC)** is the strongest consistency achievable while preserving both always-available reads/writes and one-way convergence; RTC can be implemented with both guarantees. With Byzantine failures, fork-causal consistency and stronger semantics cannot have both always-availability and one-way convergence; bounded fork-join causal consistency is introduced as an alternative.
- **Caveat:** exact theorem numbers and formal definitions of availability/convergence were not inspected in the TR PDF; the result is model-scoped (asynchronous omission/Byzantine model, read/write storage with convergence requirement). Use as orientation and verify before load-bearing citation.

### 5.4 NSTC gaps from causal consistency

- **Fixed object/process model.** Replicas, objects, operations, and sessions are given. Causal consistency does not derive the replica/process architecture.
- **Causal order vs visibility vs arbitration.** The split \(hb\), \(vis\), \(ar\) is a useful conceptual template for NSTC's separation of causal order, observation/visibility, and representation/arbitration. But in storage it is applied to operation histories, not physical events or signal propagation.
- **Real-time `rb` is an external observer relation.** The model assumes an a-posteriori real-time order to define RTC; processes do not have it. NSTC must make the same distinction between observer/analysis time and intrinsic causal time.
- **Concurrency is permitted divergence.** Causal consistency is an early established example of a semantics where causally concurrent events are genuinely unordered and different observers/processes may resolve them differently. This supports NSTC's no-global-clock stance but is not a spacetime reconstruction theorem.

---

## 6. Epistemic distributed knowledge and common knowledge

### 6.1 Halpern–Moses (1990): primary-inspected results

- **J. Y. Halpern and Y. Moses, "Knowledge and Common Knowledge in a Distributed Environment," *Journal of the ACM* 37(3) (1990), 549–587.** DOI: [10.1145/78969.78970](https://doi.org/10.1145/78969.78970) (JSTOR/ACM; earlier PODC 1984 version). Inspected author PDF: [groups.csail.mit.edu/tds/papers/Halpern/JACM90.pdf](https://groups.csail.mit.edu/tds/papers/Halpern/JACM90.pdf). **[primary inspected]**
- **Setup:** distributed system \(R\) = set of runs; each run gives each processor a local history; knowledge is interpreted relative to indistinguishability of local histories (complete-history interpretation) or views \(u(G,r,t)\) (view-based interpretation). Points are \((r,t)\).
- **Group knowledge hierarchy (§3, pp. 553–554):**
  - \(D_G\varphi\) ("distributed knowledge"): someone who knew everything each member of \(G\) knows would know \(\varphi\). Semantically, the group's joint view is the combined information; in the graph characterization, \(D_G\varphi\) holds at \((r,t)\) iff \(\varphi\) holds at all \((r',t')\) such that for each \(p_i\in G\), \((r,t)\) and \((r',t')\) share a \(p_i\)-labeled edge — i.e. the intersection of individual indistinguishability relations. **[p. 561, primary inspected]**
  - \(S_G\varphi=\bigvee_i K_i\varphi\) ("someone knows"), \(E_G\varphi=\bigwedge_i K_i\varphi\) ("everyone knows"), \(E_G^k\) iterated, \(C_G\varphi=\bigwedge_{k\ge1} E_G^k\varphi\) common knowledge.
  - **Caveat:** Halpern–Moses note their "distributed knowledge" was called "implicit knowledge" in an earlier version; Chandy–Misra's knowledge of a set corresponds essentially to distributed knowledge (footnote 3, p. 561).
- **Proposition 1 (p. 561):** under view-based knowledge interpretations, \(K_i, D_G, C_G\) all have the properties of S5. **[primary inspected]**
- **Proposition 4 (p. 565):** any correct protocol for coordinated attack has the property that whenever the generals attack, it is common knowledge that they are attacking. **[primary inspected]**
- **Theorem 5 (p. 566):** if communication is not guaranteed (conditions NG1, NG2), then for any run \(r\) and a run \(r^-\) with same initial configuration/clock readings and no messages received up to \(t\), \(C_G\varphi\) holds at \((r,t)\) iff it holds at \((r^-,t)\). **Corollary 6:** no correct coordinated-attack protocol ever attacks. **[primary inspected]**
- **Theorem 7 (p. 568):** same conclusion for systems with unbounded message delivery times (NG1' + NG2). **[primary inspected]**
- **Theorem 8 (p. 570):** if \(R\) has temporal imprecision (formal definition p. 584: for every run/time and processors there is a \(\delta>0\) and alternative run shifting one processor's timing by any \(\delta'<\delta\) while preserving others' histories), then for all runs, times, formulas: \(C_G\varphi\) holds at \((r,t)\) iff it holds at \((r,0)\). In practical systems with uncertain start times and bounded-but-uncertain message delays (Proposition 15), common knowledge cannot be newly attained. A system with a **global clock** has no temporal imprecision, so Theorem 8 is consistent with global-clock systems attaining common knowledge of clock readings. **[primary inspected pp. 570, 584–585]**
- **Theorem 9 (p. 575):** partial analogue for eventual common knowledge \(C_G^\diamond\) and \(\varepsilon\)-common knowledge; **Proposition 10 (p. 576):** eventual coordinated attack also impossible under unreliable communication; **Theorem 11 (p. 576):** asynchronous channels cannot establish \(\varepsilon\)-common knowledge within a fixed time bound; **Theorem 12 (p. 577):** timestamped common knowledge \(C_G^T\) relates to \(C_G, C_G^\varepsilon, C_G^\diamond\) when clocks are identical, within \(\varepsilon\), or each reads \(T\) at some time; **Proposition 13 / Lemma 14 / Proposition 15 (pp. 583–585):** reachability, temporal imprecision. **[primary inspected]**
- **Caveats:** (i) the model assumes a fixed set of processors, fixed protocols, runs with local histories and often real-valued time points; (ii) knowledge is factive (knowledge implies truth) and S5; (iii) common knowledge is an infinite hierarchy/idealization — it is not a finite resource; (iv) the theorems are about attainability under communication/timing assumptions, not about deriving the communication architecture.

### 6.2 Chandy–Misra (1986), Fagin et al. (1995), knowledge-based programs

- **K. M. Chandy and J. Misra, "How Processes Learn," *Distributed Computing* 1(1) (1986), 40–52.** DOI: [10.1007/BF01843569](https://doi.org/10.1007/BF01843569). Author-scanned PDF: [cs.utexas.edu/~misra/scannedPdf.dir/HowProcessLearn.pdf](https://www.cs.utexas.edu/~misra/scannedPdf.dir/HowProcessLearn.pdf) (fetch failed in this lane). **[metadata/secondary]**
  - Reported: a process knows a fact when it holds in every system computation indistinguishable to that process (same observable behavior); when a process gains knowledge, the necessary information must have flowed through a chain of message transfers, yielding communication lower bounds for distributed algorithms. Exact theorem numbers not audited.
- **R. Fagin, J. Y. Halpern, Y. Moses, and M. Y. Vardi, *Reasoning About Knowledge*, MIT Press, 1995 (paperback 2003, ISBN 978-0-262-56200-3).** **[metadata/secondary; standard reference]**
  - Kripke semantics for knowledge; distributed knowledge operator \(D_G\) corresponds to the intersection of the agents' indistinguishability relations (verified in the Stanford Encyclopedia of Philosophy entry "Epistemic Logic," §5.1; and in Halpern–Moses p. 561 for the view-based graph form). Exact chapter/section not inspected.
  - **Caveat:** \(D_G\) is a pooled-information idealization: it need not be knowledge of any individual agent, nor something any finite communication protocol has actually pooled. It is useful as an upper bound/thought experiment, not as an achievable local state without a protocol and its costs.
- **Y. Moses and M. R. Tuttle, "Programming Simultaneous Actions Using Common Knowledge," *Algorithmica* 3(1–4) (1988), 121–169.** DOI: [10.1007/BF01762112](https://doi.org/10.1007/BF01762112). **[metadata/secondary]**
  - Knowledge-based programming for simultaneous actions; formalizes how common knowledge requirements translate into protocol design.
- **R. Fagin, J. Y. Halpern, Y. Moses, and M. Y. Vardi, "Knowledge-Based Programs," *Distributed Computing* 10(4) (1997), 199–225.** DOI: [10.1007/s004460050038](https://doi.org/10.1007/s004460050038). Author PDF: [cs.cornell.edu/home/halpern/papers/kbp.pdf](https://www.cs.cornell.edu/home/halpern/papers/kbp.pdf). **[metadata/secondary]**
  - Studies when a knowledge-based program corresponds to a unique system in a given context; relevant template for synthesizing local protocols from epistemic specifications.

### 6.3 NSTC gaps from epistemic distributed knowledge

- **Fixed run space and process set.** Epistemic models assume the distributed system (processes, protocols, runs, local views) is given; they do not derive the architecture or geometry.
- **Observer relativity is explicit but tied to histories.** Knowledge is defined by indistinguishability of local histories/views. This is directly usable for NSTC's observer-relative layer, but must be paired with an account of what events appear in local histories (internal actions? message receptions? clock readings?). Halpern–Moses' complete-history interpretation includes all local events; trace semantics deletes internal actions; exact-lab's language observer sees only event-type words. These are different observer protocols and give different knowledge/identifiability results.
- **Common knowledge impossibility is a hard constraint.** Any NSTC claim that a finite observer or protocol "knows the global spacetime state" or coordinates simultaneous global actions must either assume a global clock/common-knowledge oracle or confront Theorem 5/7/8. Timestamped common knowledge (Theorem 12) shows local clocks can substitute only partially and require bounded skew.
- **No resource/geometry derivation.** Epistemic logic yields message-chain lower bounds (Chandy–Misra) and common-knowledge impossibilities, but not local-state/communication Pareto frontiers or spatial invariants. It is a semantics for knowledge, not a physical realization theory.

---

## 7. Resource bounds and impossibility results

### 7.1 Fault tolerance and consensus

- **M. J. Fischer, N. A. Lynch, and M. Paterson, "Impossibility of Distributed Consensus with One Faulty Process," *Journal of the ACM* 32(2) (1985), 374–382.** DOI: [10.1145/3149.214121](https://doi.org/10.1145/3149.214121). PDF: [groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf](https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf). **[metadata/secondary; source_check retrieved passages]**
  - Result: in a fully asynchronous message-passing system, no deterministic protocol can guarantee **termination** of consensus with even one crash fault (agreement and validity can still be maintained; the impossibility is guaranteeing termination in every execution). Model assumptions: asynchronous (unbounded delay), deterministic, crash failures, message passing. Changing timing (synchrony/partial synchrony) or randomization changes the boundary.
  - **NSTC relevance:** a canonical example that possibility depends on hidden timing/clock assumptions. A no-global-clock model cannot assume FLP's problem is solvable just because the specification is finite; conversely, FLP does not forbid spacetime organization, only deterministic wait-free consensus under that model.
- **L. Lamport, R. Shostak, and M. Pease, "The Byzantine Generals Problem," *ACM Transactions on Programming Languages and Systems* 4(3) (1982), 382–401.** DOI: [10.1145/357172.357176](https://doi.org/10.1145/357172.357176). **[metadata/secondary]**
  - Oral-messages model: agreement with up to \(m\) Byzantine traitors requires at least \(3m+1\) generals (equivalently, correct processes \(> 2/3\) of total); signatures/authentication alter the threshold. Shows that the communication primitive (unauthenticated oral vs signed messages) changes the resource bound.
- **M. Herlihy, "Wait-Free Synchronization," *ACM Transactions on Programming Languages and Systems* 13(1) (1991), 124–149.** DOI: [10.1145/114005.102808](https://doi.org/10.1145/114005.102808). **[metadata/secondary]**
  - Consensus number hierarchy for shared-memory primitives; read/write registers have consensus number 1, compare-and-swap has \(\infty\); wait-free implementations of stronger objects cannot be built from weaker primitives alone. Shows that "what communication/shared resource is available" is a first-class architecture parameter.
- **H. Attiya, A. Bar-Noy, and D. Dolev, "Sharing Memory Robustly in Message-Passing Systems," *Journal of the ACM* 42(1) (1995), 124–142.** DOI: [10.1145/200836.200869](https://doi.org/10.1145/200836.200869). **[metadata/secondary; cited in Viotti–Vukolić]**
  - Emulation of shared memory in message-passing systems with faults; relevant to the cost of translating between communication architectures (a hidden-resource issue for NSTC).

### 7.2 Locality, graph algorithms, and anonymous finite-state computation

- **N. Linial, "Locality in Distributed Graph Algorithms," *SIAM Journal on Computing* 21(1) (1992), 193–201.** DOI: [10.1137/0221015](https://doi.org/10.1137/0221015). **[metadata/secondary]**
  - Synchronous message-passing LOCAL model: in \(t\) rounds, a node's output depends only on its radius-\(t\) neighborhood (given unique IDs/port numbering and unbounded messages). Lower bound: 3-coloring an \(n\)-cycle requires \(\Omega(\log^* n)\) rounds (explicit \(\frac12(\log^* n-1)\)); tree-coloring tradeoff between rounds and colors. Tight with Cole–Vishkin upper bound.
  - **NSTC relevance:** shows how locality axioms (bounded propagation per round, supplied graph, synchronous round clock) yield geometric-looking lower bounds on a given graph metric. But both the graph metric and the global round clock are **inputs**; this is not a derivation of graph geometry from behavior. It is the closest algorithmic relative of "finite speed of light" lower bounds, and a caution: without the supplied graph and rounds, the bound does not apply.
- **D. Angluin, J. Aspnes, Z. Diamadi, M. J. Fischer, and R. Peralta, "Computation in Networks of Passively Mobile Finite-State Sensors," *Distributed Computing* 18(4) (2006), 235–253 (PODC 2004 preliminary version).** DOI: [10.1007/s00446-005-0138-3](https://doi.org/10.1007/s00446-005-0138-3). Author page: [cs.yale.edu/homes/aspnes/papers/passively-mobile-abstract.html](https://www.cs.yale.edu/homes/aspnes/papers/passively-mobile-abstract.html) (fetch failed; indexed abstract used). **[metadata/secondary]**
  - Population protocols: a population of finite-state agents interacts in pairs; transitions depend on the two agents' states; fairness or random interaction scheduling; no leader, no global clock, no fixed graph. Reported results: stable protocols compute threshold/majority/modular predicates; line of work characterizes computable predicates via Presburger/semilinear sets and gives complexity bounds for random interactions (exact statements not audited).
  - **NSTC relevance:** close to NSTC's "mobile finite-state local units with no global geometry"; shows how anonymity, finite memory, interaction fairness/randomness, and pairwise communication sharply bound what global behavior is computable. But the model assumes a fixed agent count/population and a pairwise interaction primitive; it derives no spatial layout (it explicitly has no locality geometry), which is itself a useful baseline: **local finite-state interaction can compute nontrivial global predicates without any spatial metric.**
- **E. W. Dijkstra, "Self-Stabilizing Systems in Spite of Distributed Control," *Communications of the ACM* 17(11) (1974), 643–644.** DOI: [10.1145/361179.361202](https://doi.org/10.1145/361179.361202). **[metadata/secondary]**
  - A ring of processes with finite local states and a fairness assumption converges from arbitrary initial states to a legitimate state without global synchronization. Shows that global order/legitimacy can emerge from local rules + fairness; but the ring topology and update/read model are supplied, and fairness is a strong scheduler assumption. Relevant to NSTC's "endogenous stabilization" questions, not a geometry derivation.

### 7.3 Distributed synthesis complexity as a resource bound

- **Nonelementary blowup:** KV01 Theorem 5.2 proof gives \(n\)-exp\((\,|\varphi|\,)\) final automaton size for one-way chains and cites matching nonelementary lower bound from PR90 (KV p. 8: "accompanied by a matching lower bound" per the introduction, p. 2). This is a **complexity** lower bound on representing local strategies, not a spacetime lower bound. **[primary inspected for KV; PR90 lower bound mediated]**
- **Bounded synthesis:** Schewe–Finkbeiner 2007 (above) makes the state bound explicit and gives a decision procedure per bound; it is the closest prior art to a resource-parametrized synthesis, but only one resource (state count) and fixed architecture. **[metadata/secondary]**

### 7.4 NSTC gaps from resource bounds

- **Model-scoped, single-axis bounds.** FLP, Byzantine, wait-free, Linial, population protocols, clock sync each fix a model and vary one axis (timing/faults/primitives/rounds/agents/uncertainty). None yields a unified Pareto theory over local memory, communication, causal depth, parallelism, synchronization, and geometry.
- **Hidden free resources.** Global rounds (Linial), instantaneous broadcast (I/O automata composition), fairness (Dijkstra, population protocols), unique IDs/port numbering (Linial), shared-object atomicity (Herlihy), and reliable delivery under bounds (Lamport) are all supplied rather than derived. NSTC should list these in its assumption ledger.
- **Exact finite resource tradeoffs are largely absent.** Asymptotic worst-case bounds dominate; exact finite tradeoff surfaces (e.g., state vs communication vs causal depth for a given observed language) are where the stage-2 exact-lab extension can contribute.

---

## 8. Established literature vs independent rediscovery vs new formulation vs speculation

### 8.1 Established (safe to cite as prior art)

- Distributed synthesis: undecidability for general/independent architectures and nonelementary decidability for hierarchical chains (Pnueli–Rosner 1990); CTL* decidability and nonelementary bound for chains/rings with hidden signals/delays (Kupferman–Vardi 2001, Theorem 5.2 and §5); information-fork criterion and \(O(n^2 v)\) architecture test (Finkbeiner–Schewe 2005, abstract); undecidability for safety/reachability fragments (Schewe 2014); bounded synthesis reduction (Schewe–Finkbeiner 2007).
- Partial order/traces: happened-before partial order and scalar clock condition (Lamport 1978); pomsets (Pratt 1986); partial languages (Grabowski 1981); event structures/Petri unfoldings (Nielsen–Plotkin–Winskel 1981; Winskel 1987); Mazurkiewicz traces and trace languages (Mazurkiewicz 1977; Diekert–Rozenberg 1995); asynchronous automata and Zielonka's theorem (Zielonka 1987; Genest–Muscholl 2006).
- I/O automata: definitions (input-enabledness, internal actions, schedules, behaviors, fairness), composition propositions, hiding, implementation/solution preorders (Lynch–Tuttle 1989, Propositions 1–7, 11–12); simulation soundness/completeness for trace inclusion (Lynch–Vaandrager 1995, reported Theorems 3.10, 3.17, 3.22).
- Clocks: vector clocks and cut lattices (Mattern 1989, Definitions 1–5, Theorems 1–12); worst-case vector dimension \(N\) (Charron-Bost 1991); clock-synchronization bound \(\varepsilon(1-1/n)\) (Lundelius–Lynch 1984); synchronizer costs (Awerbuch 1985).
- Causal consistency: definitions of visibility/arbitration/happens-before and causal/real-time causal/causal+ (Viotti–Vukolić 2016, Eqs. 2, 4, 17, 26–28; Ahamad et al. 1995); RTC strongest achievable with always-availability + one-way convergence under omission failures (Mahajan–Alvisi–Dahlin 2011).
- Epistemic: S5 for \(K_i,D_G,C_G\) (Halpern–Moses Prop. 1); coordinated attack requires common knowledge (Prop. 4); common knowledge unattainable under unreliable/unbounded/imperfect-timing communication (Theorems 5, 7, 8; Cor. 6; Prop. 10); timestamped common knowledge (Theorem 12); message-chain knowledge gain (Chandy–Misra 1986, abstract-level).
- Resource bounds: FLP; Byzantine \(n>3m\); wait-free consensus hierarchy; Linial \(\Omega(\log^* n)\); population-protocol finite-state limits; Dijkstra self-stabilization.

### 8.2 Independent rediscovery / restatement (no priority claim)

- NSTC's use of "partial order of events," "no primitive global clock," "observer-relative local views," "incomparable events are concurrent," and "hiding internal actions" are all established ideas in the above literature (Lamport, trace theory, I/O automata, Halpern–Moses). NSTC should cite them rather than present them as new.
- The exact lab's minimal non-identifiability witness \(L=\{aab\}\) is an exact rediscovery of the elementary fact that multiple posets share a linear-extension language (and that concurrency vs sequentiality is not observable from a language alone). Its value is the exhaustive finite census and exact witness, not the underlying principle.
- The exact lab's finding that internal/silent events cause unbounded ambiguity is a finite exact instance of the general fact that trace semantics/hiding erases internal actions (I/O automata hiding; CCS \(\tau\); trace equivalence). Again, novelty lies in the exact finite quantification and replayable witness.
- The distinction between causal dependence and adjacent-swap trace dependence is standard trace theory (dependence graph transitive closure); the exact-lab observation that transitive comparable pairs need not be adjacent-swap pairs is an exact diagnostic of naive reconstruction, not a refutation of trace theory.
- Mattern's vector-time lattice isomorphism and Charron-Bost's order-dimension lower bound are established prior art that NSTC may use; any NSTC claim about "intrinsic dimension from causality" must distinguish itself from these and not repackage order dimension as physical dimension.

### 8.3 New formulations / plausible new territory (NSTC-specific, to be developed and verified)

- **Architecture-variable inverse realization with resource vectors.** Combining distributed synthesis (given architecture) with an outer search over architectures and an explicit cost vector (local states, messages/communication events, causal depth/width, synchronization/clock assumptions) and computing Pareto frontiers for finite observed behaviors. The existing literature does not supply this.
- **Observer-relative partial-order semantics without a global run space.** Defining behavior as a set of observations/projections from local processes with explicit observability of messages, internal events, clocks, and failures, then characterizing which causal orders/architectures are consistent with the observations. Epistemic logic and exact_lab are ingredients; the integrated inverse theory is new.
- **Deriving decomposition and independence.** Given a behavior language or set of observed histories, infer (or prove non-identifiable) the process decomposition, event granularity, and independence/conflict structure, rather than taking them as inputs. Trace theory, Zielonka automata, and I/O automata all assume them.
- **Exact finite Pareto/lower-bound experiments** connecting order dimension, width/height, local-state counts, communication events, and observer knowledge on small event structures. This is a concrete NSTC experimental program, not an existing theorem.
- **A "no hidden clock/common knowledge" audit discipline** for NSTC statements: every theorem must declare whether the observer has a global clock, common knowledge oracle, synchronous rounds, instantaneous broadcast, or a-posteriori real-time order (`rb`). This is a methodological contribution grounded in the above prior art.

### 8.4 Speculation (label explicitly; do not present as established)

- That Dushnik–Miller order dimension of causal histories could serve as an intrinsic "dimension of computational spacetime." It is a legitimate combinatorial invariant, but calling it spatial dimension requires new physical interpretation and derivation from admissible realization axioms; as of current literature it is only an order-theoretic dimension.
- That vector-clock lower bounds imply lower bounds on physical space dimension or signal bandwidth. Charron-Bost's bound is about exact coordinatewise causal representation; no bridge to physical dimension exists.
- That common-knowledge unattainability implies a unique "emergent spacetime" or a particular geometry. It implies constraints on coordination/observation under timing assumptions; geometry is an additional hypothesis.
- That nonelementary distributed-synthesis lower bounds reflect physical time/space costs. They reflect representation blowup in synchronous shared-variable architectures.
- That the \(hb/vis/ar\) causal-consistency split maps directly onto causal structure/observation/geometric embedding. It is a promising analogy, but storage operations are not spacetime events.

---

## 9. Gaps relevant to Necessary Spacetime of Computation

1. **Fixed architecture/process decomposition throughout the synthesis and automata literature.** Distributed synthesis fixes the architecture graph; I/O automata fix the component action signatures; Zielonka/trace theory fixes the distributed alphabet/domain map; causal consistency fixes replicas/objects; epistemic logic fixes processes and protocols. NSTC's "allow the architecture itself to vary" is a genuine inverse problem not solved by these results.
2. **Hidden synchrony/interleaving.** Pnueli–Rosner and Finkbeiner–Schewe are synchronous round models. I/O automata are asynchronous but their runs are **total interleaving sequences**; Mazurkiewicz traces/event structures take dependence/conflict as given. No model here derives a unique partial order from an interleaving language without extra assumptions; NSTC must state its concurrency semantics and bridge theorems explicitly.
3. **Observer protocol multiplicity.** Trace semantics hides internal actions; I/O automata behavior is external actions only; epistemic knowledge uses local views/full local histories; causal consistency uses an external real-time observer for `rb`; exact-lab uses linear-extension language over event types. These are different observers. NSTC must not mix them: e.g., an observer that cannot see internal actions has different knowledge/identifiability than one that sees local histories or clock readings.
4. **Private actions create unbounded ambiguity unless charged.** In trace-based models, internal computation can be arbitrary without changing external behavior. NSTC's exact-lab already shows unbounded height/width ambiguity from silent events. A resource-aware theory must charge internal events (memory, time, energy) or prove impossibility of recovering them.
5. **No derived geometry.** Linial's locality bound uses a supplied graph and synchronous rounds; Arrighi–Dowek's causal graph dynamics use a supplied graph/metric; Mattern's Minkowski analogy is an analogy; Charron-Bost's dimension is order dimension of a given poset. No theorem here derives a metric, spatial dimension, curvature, or neighborhood from computation/behavior alone.
6. **Vector-clock dimension = order dimension, not physical dimension.** Charron-Bost's \(N\) lower bound is a worst-case cost for exact causal timestamping in coordinatewise vectors; it applies to a given process/event structure and exact representations only. NSTC can use it as a combinatorial obstruction/resource bound, not as a geometric dimension theorem.
7. **Global observer assumptions in consistency and epistemology.** Causal consistency's `rb`/real-time order and Halpern–Moses' run space/time points are external-observer/modeler notions; common knowledge theorems assume no global clock (or explicit temporal imprecision). NSTC claims about global behavior, convergence, or simultaneity must declare which observer/clock/common-knowledge assumptions are in force; otherwise they may smuggle in exactly the primitive global clock the program forbids.
8. **Epistemic common knowledge is unattainable in practical distributed systems**, and timestamped common knowledge requires bounded clock agreement. This is both a limitation and a guide: NSTC should formalize observer knowledge with explicit synchronization resources, and expect impossibility/efficiency tradeoffs rather than free global knowledge.
9. **Resource bounds are model-scoped and single-axis.** FLP (timing/faults), Byzantine (fault ratio/authentication), wait-free (shared primitive), Linial (rounds/graph/IDs), population protocols (finite-state/anonymity/fairness), bounded synthesis (state cap), clock sync (uncertainty) each fix the rest of the model. A unified, architecture-variable, multi-resource Pareto theory is absent.
10. **Partial-order branching and conflict.** Single-poset semantics (linear extensions of one world) cannot distinguish nondeterministic choice from concurrency; event structures and Petri nets can. NSTC's inverse theory must decide whether it models single causal runs or branching event structures — a genuine open modeling choice.
11. **Distributed synthesis limits are decidability/complexity, not physical realization.** Information forks and nonelementary blowups are results about synchronous shared-variable architectures and temporal specifications; they do not give lower bounds on physical resources or characterize geometric organization. Translating them into NSTC terms requires an explicit model bridge.
12. **Finite exact resource tradeoffs are underdeveloped.** The literature gives asymptotic worst-case bounds and decidability thresholds; exact finite Pareto fronts (states vs messages vs causal depth vs order dimension vs observer knowledge) for small systems are largely uncharted and are where NSTC's exact laboratory can make independently replayable contributions.

---

## 10. Suggested next actions for the NSTC program

1. **Build a semantic bridge table** linking three observer models on the same finite worlds: (a) linear-extension language (exact_lab), (b) I/O-automaton external traces with internal action hiding, (c) epistemic local-history views. Compute exactly where identifiability/knowledge differs; this directly tests gaps 3–4.
2. **Test trace/dependence reconstruction on exact_lab posets.** For each small labeled poset, compute the minimal adjacent-swap dependence relation (as in exact_lab), its transitive closure, the Dushnik–Miller order dimension, width, and height; compare with Charron-Bost's worst-case bound and identify which invariants are determined by the language \(L(W)\). Use exact integers/Fraction; this is an exact combinatorial experiment, not physical dimension.
3. **Define an architecture-variable finite synthesis/realization problem** (processes, local states, message events, causal dependency, observer) and solve it exhaustively on tiny instances; compare with the information-fork criterion on the same architecture set (does an information fork correspond to an exact non-realizability/ambiguity witness in the finite setting?).
4. **Formalize observer knowledge in the exact-lab model.** For finite event structures with local views, check whether common knowledge of a fact is attainable; compare with Halpern–Moses Theorems 5/7/8 by making temporal imprecision/communication assumptions explicit. State whether the observer has a global clock.
5. **Audit the metadata-only citations flagged below** (especially Pnueli–Rosner 1990 theorem numbers, Charron-Bost theorem statement, Ahamad et al. definitions, Mahajan et al. theorem statement, population-protocol complexity claims, Lynch–Vaandrager theorem labels) against primary PDFs before using them as load-bearing in the manuscript or Lean.
6. **Write an assumption-ledger entry** for every NSTC distributed model: process decomposition (given/derived), event granularity, communication primitive (instantaneous broadcast, async message passing, shared registers), schedule/fairness, failure model, observer access (internal events, local clocks, global real-time order), and resource metric. The above prior art shows each one changes the theorem.

---

## 11. Access and verification ledger

### 11.1 Primary texts fetched and inspected in this lane

- **Kupferman–Vardi 2001**, author PDF `https://www.cs.rice.edu/~vardi/papers/lics01.pdf` (10 pp.; OCR degraded but readable): abstract, §1 (PR90 undecidability/nonelementary), §3 architecture definitions, §5 and **Theorem 5.2** (CTL* one-way chains nonelementary decidable). Ring theorem number not captured.
- **Lynch–Tuttle 1989**, author PDF `https://groups.csail.mit.edu/tds/papers/Lynch/CWI89.pdf` (30 pp.; OCR): §§2–3 definitions (action signature, input-enabledness, executions, schedules, behavior, fairness, composition, hiding), Propositions 1–7 and 11–12.
- **Halpern–Moses 1990**, author PDF `https://groups.csail.mit.edu/tds/papers/Halpern/JACM90.pdf` (39 pp.; OCR): §§3, 7–8; Proposition 1 (p. 561), Proposition 4 (p. 565), Theorem 5 (p. 566), Corollary 6, Theorem 7 (p. 568), Theorem 8 (p. 570), Theorem 9 (p. 575), Proposition 10, Theorem 11, Theorem 12 (p. 577), Proposition 13, Lemma 14, Proposition 15 (pp. 583–585), distributed-knowledge graph characterization (p. 561).
- **Lamport 1978**, author-hosted PDF `https://www.cs.uky.edu/~manivann/cs570/Lamport.pdf` (8 pp.; OCR): happened-before definition, Clock Condition, IR1/IR2, total order, anomalous behavior, physical clocks.
- **Mattern 1989**, edited author PDF `https://pages.cs.wisc.edu/~remzi/Classes/739/Papers/mattern89.pdf` (15 pp.; OCR): Definitions 1–5, Theorems 1–12, Minkowski analogy §9.
- **Viotti–Vukolić 2016 survey**, author PDF `https://vukolic.com/consistency-survey.pdf` (35 pp.; text extraction): §2 framework (Eqs. 2, 4, 17), §3.5 causal models (Eqs. 26–28), real-time causal remark p. A:14, Table II summary, Appendix B references.

### 11.2 Metadata/abstract/secondary only (not primary-inspected; flags in text)

- Pnueli–Rosner 1990 (PR90): DOI 10.1109/FSCS.1990.89597; undecidability/nonelementary account mediated by KV01 and indexed abstract. Exact PR90 theorem numbers not inspected.
- Pnueli–Rosner 1989: DOI 10.1007/BFb0035790; result mediated by search/index records (single-module async reduction, doubly exponential).
- Finkbeiner–Schewe 2005: DOI 10.1109/LICS.2005.53; LICS archive abstract page inspected (information fork, O(n²v), μ-regular, LTL/CTL undecidability). Internal theorem numbers not inspected.
- Schewe 2014: DOI 10.1016/j.ipl.2013.11.012; result from indexed abstract/summary.
- Schewe–Finkbeiner 2007: DOI 10.1007/978-3-540-75596-8_33; bounded-synthesis summary from indexed sources.
- Finkbeiner–Olderog 2017: DOI 10.1016/j.ic.2016.07.006; orientation only (also in stage-1 memo).
- Ahamad et al. 1995: DOI 10.1007/BF01784241; Georgia Tech PDF 403; definitions summarized via Viotti–Vukolić and indexed abstract.
- Mahajan–Alvisi–Dahlin 2011: TOCS DOI 10.1145/2063509.2063512; TR-11-22 URL fetch failed; main theorem from indexed abstract/summary; exact theorem number not inspected.
- Charron-Bost 1991: DOI 10.1016/0020-0190(91)90055-M; publisher 403; order-dimension \(N\) result corroborated by multiple secondary summaries (Mattern seminar survey, Raynal text, UT Austin notes). Exact theorem number not inspected.
- Fidge 1988: no DOI verified; conference citation only; Fidge–Mattern vector-clock equivalence corroborated by Mattern Theorem 10.
- Pratt 1986 DOI 10.1007/BF01379149; Grabowski 1981 DOI 10.3233/FI-1981-4301; Nielsen–Plotkin–Winskel 1981 DOI 10.1016/0304-3975(81)90112-2; Winskel 1987 DOI 10.1007/3-540-17906-2_31; Diekert–Rozenberg 1995 DOI 10.1142/2563; Hoare 1978 DOI 10.1145/359576.359585; Lamport 1986 Part I DOI 10.1007/BF01786227, Part II DOI 10.1007/BF01786228; Milner 1980 DOI 10.1007/3-540-10235-3; Agha 1986 ISBN metadata.
- Chandy–Misra 1986 DOI 10.1007/BF01843569; author PDF fetch failed; knowledge-chain result from indexed abstract/summary.
- Fagin et al. 1995 book: metadata/ISBN; distributed-knowledge relation intersection verified via Stanford Encyclopedia "Epistemic Logic" and Halpern–Moses p. 561; exact book section not inspected. Fagin et al. 1997 DOI 10.1007/s004460050038; Moses–Tuttle 1988 DOI 10.1007/BF01762112.
- Lynch–Vaandrager 1995: DOI 10.1006/inco.1995.1134; theorem labels (3.10, 3.17, 3.22) from indexed abstract/passages, not primary PDF in this lane.
- FLP 1985: DOI 10.1145/3149.214121; source_check retrieved JDK/PDF passages (status "unclear" requiring manual review; statement consistent with standard). Primary PDF not fetched in this lane.
- Lamport–Shostak–Pease 1982 DOI 10.1145/357172.357176; Herlihy 1991 DOI 10.1145/114005.102808; Attiya–Bar-Noy–Dolev 1995 DOI 10.1145/200836.200869; Linial 1992 DOI 10.1137/0221015; Dijkstra 1974 DOI 10.1145/361179.361202; Awerbuch 1985 DOI 10.1145/4221.4227; Lundelius–Lynch 1984 DOI 10.1016/S0019-9958(84)80033-9; Halpern–Megiddo–Munshi 1985 DOI 10.1016/0885-064X(85)90010-X — all metadata/abstract-level, exact theorem numbers mostly not inspected.
- Angluin et al. 2006 population protocols: DOI 10.1007/s00446-005-0138-3; author abstract page fetch failed; results characterized from indexed abstract/summary; exact complexity/Presburger characterization not audited.

### 11.3 source_check calls in this lane

- Charron-Bost order-dimension claim: status **unclear (confidence 0.30)**; passages retrieved but automated support assessment unavailable; manual review confirms the secondary summaries agree on worst-case \(N\)-dimension. Treat DOI and exact theorem number as needing primary verification.
- Pnueli–Rosner undecidability/hierarchical claim: status **unclear (confidence 0.30)**; retrieved passage states "undecidable, already for two independent processes receiving separate inputs from the environment"; corroborated by KV01 pp. 1–2 inspected.
- FLP claim: status **unclear (confidence 0.30)**; retrieved passage states termination is the failed guarantee; corroborated by standard statements.

### 11.4 Known provenance limitations

- Several publisher PDFs returned HTTP 403 (Georgia Tech Ahamad; ScienceDirect Charron-Bost; Weizmann Pnueli–Rosner). Where exact theorem labels are not inspected, this memo says so rather than inventing labels.
- OCR of older PDFs (Kupferman–Vardi, Lynch–Tuttle, Halpern–Moses, Lamport, Mattern) is degraded; quoted formulas and theorem numbers were cross-checked against context, but exact typography may differ from the published versions.
- No executable experiments were run in this lane; all numerical/combinatorial claims about NSTC's exact laboratory refer to `experiments/nstc_inaugural/exact_lab/` and the stage-1 manuscript, not to new runs here.
- No commit was made in this lane; the only file written is this memo.

---

## 12. Bottom line for NSTC synthesis

The prior art is rich and directly relevant, but it is **not** a theory of necessary computational spacetime:

- **What it gives NSTC:** formal semantics for asynchronous local processes (I/O automata), true concurrency (traces, pomsets, event structures), partial-order causality and timestamping (Lamport; vector clocks; cut lattices; order dimension), observer-relative knowledge and its limits (Halpern–Moses; Chandy–Misra; Fagin et al.), consistency semantics separating causality/visibility/arbitration/real-time (Viotti–Vukolić; Ahamad et al.; Mahajan et al.), synthesis/decidability boundaries for fixed architectures (Pnueli–Rosner; Kupferman–Vardi; Finkbeiner–Schewe; Schewe), and model-scoped impossibility/resource bounds (FLP; Byzantine; wait-free; Linial; population protocols; clock synchronization; synchronizers).
- **What it does not give:** an architecture-variable inverse realization theory; derivation of process decomposition/independence/event granularity from behavior; a cost-aware Pareto theory over local state, communication, causal depth, synchronization, and observation; a derivation of metric/spatial dimension/geometry from computation; or a resolution of the observer/clock/common-knowledge assumptions embedded in each model.
- **Best-supported NSTC position:** use these literatures as the rigorous foundation and constraint set, state every hidden clock/synchronization/observer/architecture assumption explicitly, and target the genuinely open inverse problem at finite, exactly checkable scale before any geometric interpretation.
