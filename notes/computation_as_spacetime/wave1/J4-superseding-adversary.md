# J4 — Superseding Adversary: A Process/Sheaf-First Attack on the Causal-Fabric Formulation

*Independent Program J4 report, Wave 1. Timeboxed synthesis. No prior internal dialectic/round notes were read. Evidence labels are used throughout: **[P]** = primary text read (full or substantial); **[A]** = abstract/metadata inspected; **[ARG]** = argument/proposal of this report; **[SPEC]** = speculative or open.*

## 0. Orientation record (AGENTS.md)

- **Conceptual question.** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? This report attacks the background picture in which the primary object is a single **entire causal fabric** of actual events with intrinsic order, local composition, and an observer-independent description.
- **Alternative explanations / competing formulations.** (i) Relational process theories with no global actual event order (local quantum laboratories, process matrices, quantum switch, relative facts); (ii) context/history-first theories (sheaf obstructions, quantum measure on histories, general-boundary amplitudes); (iii) modal/counterfactual deflation (constructor theory); (iv) agent-first epistemic deflation (QBism); (v) records-first emergent objectivity (quantum Darwinism / spectrum broadcast structures).
- **Assumptions being attacked.** Event atomism and actuality; intrinsic event identity/localization; global partial order or acyclicity; composition as local gluing/tensor factorization; a global Boolean algebra of distinctions/facts; single-world definiteness/determinism of outcome; observer/object split inside one fabric; existence/necessity of a single global fabric.
- **What would count as advance, boundary, or failure.** Advance: a precise, non-vacuous replacement that reproduces the operational successes of the causal-fabric program while making falsifiable/discriminating predictions or sharp no-go boundaries. Boundary: exact conditions under which global eventhood, global order, global sections, or tensor factorization fail. Failure: installing classical event/order structure into definitions, or using contextual/indefinite-order results merely as metaphors without a formal alternative.
- **Avoiding proxy progress.** No theorem counts, probe counts, or audit checklists are treated as progress here. The test is whether the alternative changes what is claimed to be necessary for computation and whether it makes a different prediction or a sharp equivalence.
- **Unresolved and possible redirection.** The program may survive by explicitly weakening “entire causal fabric” to a **process/sheaf/history structure** with no guaranteed global actual section. If that is done, the central question must be reformulated: what properties must a **process/record structure** possess for generative computation, and which of those properties, if any, force a global classical fabric? This report recommends that reformulation as the main adversarial challenge.

## 1. The target: eight hidden assumptions in the prevailing formulation

The program charter says “the primary mathematical object is the **entire causal fabric**,” “nothing is destroyed,” “no independent time dimension,” and “computation as a globally compatible arrangement of local constraints,” while distinguishing existence in the fabric from accessibility to an embedded observer. Read ontologically, this carries at least the following assumptions; none is forced by the operational starting point of `DIRECTION.md` (“something can be distinguished from something else; transformations can occur; transformations can depend on one another and be composed”).

| Label | Assumption | Where it enters |
|---|---|---|
| **A1** | There is a definite set of token events; each occurs or not in a single actual fabric. | “The entire causal fabric,” “nothing is destroyed.” |
| **A2** | Events have intrinsic identities/locations and form one global set. | “Event,” “region,” “spacetime.” |
| **A3** | Causal dependence is (at least locally) a partial order or acyclic dependency relation; no causal cycles or indefinite order. | “Causal order,” “dependency,” “causal past/future.” |
| **A4** | Local structure composes into a global structure by gluing/factorization; subsystems have autonomous local descriptions. | “Globally compatible arrangement of local constraints.” |
| **A5** | Distinctions/facts can be represented by a global Boolean event algebra (or a global value assignment) with a probability measure. | “Information as distinguishability and constraint”; observer-independent existence of events. |
| **A6** | A single outcome is definite for a measurement (single-world actuality), at least for the actual fabric. | “Event remains part of the causal structure”; “existence in the complete fabric.” |
| **A7** | Observers are ordinary substructures of the same fabric, and an observer-independent description of the fabric exists even if observers cannot access all of it. | “Embedded observers” and the existence/accessibility distinction. |
| **A8** | A single global fabric exists and is the right primary object for a theory of computation. | Charter mandate. |

The remainder of this report shows that **A1/A5/A6/A7 are in direct tension with established quantum no-go results if quantum theory is universal**, **A3 is an extra axiom not implied by local quantum mechanics**, and **A4/A2 are not generic in relativistic quantum field theory or diffeomorphism-invariant gravity**. The conclusion is not that the program is false; it is that its core object must be weakened or reinterpreted, and that several of its necessity claims may fail.

## 2. Four exact pressures

### 2.1 Contextuality: no global Boolean valuation of all local distinctions

The cleanest finite counterexample is the Peres–Mermin square, as simplified by Mermin **[P]** (Mermin 1990, *Phys. Rev. Lett.* 65, 3373–3376). Consider nine two-qubit observables arranged as

$$
\begin{array}{ccc}
X\otimes I & I\otimes X & X\otimes X\\
I\otimes Z & Z\otimes I & Z\otimes Z\\
X\otimes Z & Z\otimes X & Y\otimes Y
\end{array}
$$

Each row and each column is a commuting context and therefore jointly measurable. The operator products are $+I$ for all three rows and the first two columns, and $-I$ for the last column. Suppose a context-independent value $v(A)\in\{\pm1\}$ existed for each of the nine observables (the global Boolean event/value assignment of A5). Within each commuting context the values must satisfy the same product rule as the operators. Multiplying the six context equations, every observable appears exactly twice on the left, so the value-side product is $\prod_A v(A)^2=+1$. The right-hand side is $(+1)^5(-1)=-1$. Contradiction.

Mermin’s conclusion is exact: an assignment of values to the nine observables satisfying the commuting-subset functional relations is impossible **[P]**. In the sheaf-theoretic formulation of Abramsky and Brandenburger **[A]**, this is the general phenomenon: local outcome assignments can be consistent in every context, while **no global section exists**; contextuality (and non-locality as a special case) is exactly an obstruction to extending compatible local assignments to a global assignment, with Bell, Hardy and GHZ occupying successively stronger levels of a no-go hierarchy.

**Consequence [ARG].** If the fabric is required to provide one global Boolean algebra of event propositions (A5), quantum theory is a counterexample whenever all measurement contexts are included. The program can respond by restricting to one decoherent/coarse-grained context at a time; but then eventhood is relative to a coarse-graining/context, not intrinsic to the fabric. The alternative is to make **obstruction to global sections** primary and treat a “global fabric” as a derived completion that need not exist (Section 3).

### 2.2 No observer-independent event fabric: Wigner’s friend and Local Friendliness

A cluster of theorems makes A1/A6/A7 jointly untenable under universal quantum controllability.

**(a) Brukner’s no-go theorem for observer-independent facts (OIF).** Brukner **[P]** formulates the OIF postulate as: the truth values of propositions about all observers’ outcomes form a Boolean algebra $\mathcal A$ with a countably additive positive measure $p(A)\ge0$. His theorem states that four assumptions are incompatible: (1) universal validity of quantum theory (quantum predictions hold even for systems containing observers), (2) locality (settings of one observer do not influence distant outcomes), (3) freedom of choice, and (4) OIF. The proof reduces assumptions (2)–(4) to local hidden variables for a Bell–Wigner-friend scenario, hence to the CHSH bound $S\le2$, while quantum predictions give $S_Q=2\sqrt2$ **[P]**. Brukner concludes that on these assumptions there cannot be “facts of the world per se, but only relative to an observer,” citing Rovelli, QBism and neo-Copenhagen readings **[P]**.

**(b) Bong et al.’s Local Friendliness theorem.** Bong, Utreras-Alarcón, Ghafari, Liang, Tischler, Cavalcanti, Pryde and Wiseman **[P]** replace OIF with a strictly weaker assumption that only concerns performed experiments:

> **AOE (Absoluteness of Observed Events):** “An observed event is a real single event, and not relative to anything or anyone.” (p. 3)

Together with **No-Superdeterminism** and **Locality** (parameter independence), they define **Local Friendliness (LF)**. Their Theorem 1 is:

> “If a superobserver can perform arbitrary quantum operations on an observer and its environment, then no physical theory can satisfy Local Friendliness.” **[P]**

They show LF correlations are in general a strict superset of local-hidden-variable correlations (so this is strictly stronger than Bell’s theorem), derive LF inequalities, and report a proof-of-principle six-photon experiment with the friends realized as photon paths **[P]**. They are careful that this is not a loophole-free demonstration with genuine macroscopic observers, but the theorem is theory-independent conditional on the quantum prediction **[P]**.

**(c) Frauchiger–Renner.** Frauchiger and Renner **[P]** state three assumptions: **(Q)** universal validity of quantum theory (certainty when the Born rule assigns probability 1, even for systems containing agents); **(C)** consistency (agents’ predictions are not contradictory); **(S)** from the viewpoint of an agent carrying out a measurement, the measurement has one single outcome. Their no-go theorem (Section 2.3) is: *any theory that satisfies (Q), (C), and (S) yields contradictory statements when applied to the Gedankenexperiment* **[P]**. They emphasize the theorem is neutral about which assumption fails and classify interpretations accordingly: e.g. many-worlds can violate (S), consistent histories and QBism/RQM are listed as violating (Q) and/or (C) depending on reading; collapse theories violate (Q) **[P]**. Crucially, their framework explicitly treats statements about observations as **relative to an agent** and does not assume simultaneous definiteness; they note implicit assumptions (“agent,” “time”) and that non-standard understandings might evade the result, though they know no concrete examples **[P]**.

**Consequence [ARG].** A program that wants (i) observers as ordinary substructures of one fabric, (ii) observer-independent existence of events in the fabric, and (iii) universal quantum controllability/locality/freedom is selecting an inconsistent corner of the assumption space. At least one of the following must be given up: single-world absolute events (A1/A6), observer-independent truth values (A5/A7), universal quantum applicability, locality, freedom of choice, or the treatment of observers as arbitrary subsystems. This is a **trilemma**, not a refutation of every possible fabric:

1. Keep universal quantum control + locality + freedom → reject absolute observed events / single-world consistency (relative facts, branching, QBism);
2. Keep absolute events + universal validity → sacrifice locality or freedom (nonlocal/superdeterministic hidden variables), or restrict observer-scale control (collapse);
3. Keep absolute events + locality + freedom → restrict universal quantum validity at observer scale (objective collapse or an explicit classical/quantum cut).

A “complete causal fabric containing all events” with embedded observers is therefore not a neutral starting point; it requires an explicit choice in this trilemma. Note also the formal caveat: the no-go theorems rule out conjunctions of assumptions about observed-event facts and agents; they do **not** forbid an observer-independent mathematical object such as a global quantum state, process matrix, or algebra. The program must say whether “fabric” is (i) an actual-event ontology, (ii) a mathematical bookkeeping structure, or (iii) an observer-relative model. Only (i) is directly hit by the theorems; (ii) and (iii) evade them at the cost of A1/A7.

### 2.3 No global causal partial order: process matrices and the quantum switch

Oreshkov, Costa and Brukner **[P]** drop the assumption of a pre-existing global causal structure while retaining only local quantum mechanics (and closed laboratories/free choice). A general process matrix $W^{A_1A_2B_1B_2}\ge0$ gives probabilities
$$P(\mathcal M_i^A,\mathcal M_j^B)=\operatorname{Tr}\!\left[W\,(M_i^{A_1A_2}\otimes M_j^{B_1B_2})\right],$$
with normalization for CPTP local maps **[P]**. A process is **causally separable** when it is a mixture of $A\preceq B$ and $B\preceq A$ (their Eq. (6)); those are the processes compatible with a definite causal order. They define a communication task whose success probability obeys the causal inequality
$$p_{\rm succ}\le 3/4$$
for every causally ordered process, whereas a quantum process achieves $(2+\sqrt2)/4>3/4$ **[P]**. They describe this as directly analogous to a Bell violation but for signalling correlations, and note that causal order arises in a classical limit, suggesting spacetime may emerge from a more fundamental quantum structure **[P]**.

Two further primary results sharpen the computational significance:

- **Quantum switch.** Chiribella, D'Ariano, Perinotti and Valiron **[A]** introduce a transformation of black boxes whose order is controlled by a quantum bit; the resulting circuit cannot be realized by inserting the black boxes in a pre-defined causal order, and simulating it in a fixed-causal-order circuit requires postselection or an extra query.
- **Computational advantage.** Araújo, Costa and Brukner **[A]** show a problem solvable with $O(n)$ black-box queries using quantum-controlled ordering, versus $O(n^2)$ for the best known fixed-order quantum algorithm, and conjecture exponential classical difficulty. Thus indefinite causal order is not only a correlation anomaly; it is a computational resource.
- **Boundary on the adversarial thesis.** Barrett, Lorenz and Oreshkov **[A]** extend quantum causal models to cyclic causal structures and prove (i) all unitarily extendible bipartite processes are causally separable, and (ii) for unitary processes, causal nonseparability is equivalent to cyclicity of the causal structure. This is a genuine boundary: if a fundamental dynamics must be unitary and extendible, definite/cyclic order may be restored in interesting cases. The adversarial claim is therefore conditional: local quantum mechanics alone does not imply A3; additional dynamical axioms might.

**Consequence [ARG].** A definition of computation on a fixed acyclic event poset either (a) adds “causal separability/definite order” as an independent axiom, which excludes physically realizable quantum switch computations, or (b) must generalize the fabric to processes/cyclic structures/higher-order maps. In either case A3 is not a consequence of the operational premises. Moreover, the causal-inequality violation is a theory-dependent witness (assuming quantum local operations) rather than a fully device-independent proof of indefinite order; this should be stated precisely in any necessity claim.

### 2.4 No canonical event atoms/composition: AQFT, diffeomorphism invariance, and discreteness

Four standard choices for “event” each carry an obstruction:

- **Sharply localized regions / local subsystems.** In relativistic QFT, local von Neumann algebras for bounded regions are generically isomorphic to the unique hyperfinite type $\mathrm{III}_1$ factor; they are not type I algebras $B(\mathcal H)$ with a canonical tensor factor and reduced density matrix **[P]** (Yngvason 2005, abstract). A tensor-product-like type-I intermediate factor requires the **split property** as an extra condition (Doplicher–Longo 1984 **[A]**). Thus A4 (composition by tensor factorization) is not generic in relativistic QFT; locality is a net of local algebras with inclusions, not a canonical tensor product of event subsystems. (Halvorson’s survey **[A]** reviews these foundational consequences, including inequivalent representations and the particle concept.)
- **Spacetime points in a diffeomorphism-invariant theory.** Rovelli **[P]** (1991, abstract) recalls Einstein’s hole argument: spacetime points cannot be identified a priori; in a diffeomorphism-invariant theory gauge-invariant “local” observables are relational, defined using physical reference systems and their gravitational interactions. Thus A2 (intrinsic event identities/locations) is not available at the fundamental level; a fabric is at best an equivalence class under diffeomorphisms with relational observables. This supports the program’s relationalism but undercuts “the entire causal fabric” as a set of individual events.
- **Discrete event atoms with finite local valence.** Bombelli, Henson and Sorkin **[A]** prove there is no equivariant measurable map from Poisson sprinklings into Minkowski space to spacetime directions (even locally), and consequently no way to associate a finite-valency graph to a sprinkling consistently with Lorentz invariance. If a causal-set-style fabric is assumed discrete with bounded local valence, Lorentz invariance is obstructed; a Lorentz-invariant sprinkling has unbounded valency and is nonlocal at the fundamental level. This is a sharp boundary for event-atom fabrics, not a refutation of all discrete structures.
- **Histories rather than events.** Sorkin’s quantum measure theory **[P]** takes the ontology to be a single history (or set of histories) and assigns a quantum measure $|\cdot|$ to sets of histories satisfying the grade-2 sum rule $I_3(A,B,C)=0$; classical additivity is the stronger rule $I_2=0$. Amplitudes-squared and interference follow naturally; the history may be “timelessly” laid out or grow at its tips, and Sorkin leaves that open **[P]**. Here eventhood is replaced by coarse-grained history properties, not by an event poset.

**Consequence [ARG].** “Event” is not a univocal primitive across the candidate fabrics: continuum point, local algebra, causal-set element, process-local outcome, and coarse-grained history property have different mathematical properties and different obstructions. A theory of computation that assumes “events with causal relations” must specify which of these it means; the necessity claims will differ accordingly.

### 2.5 Distinction and locality are also families, not singletons

Two further hidden ambiguities are worth isolating.

- **Distinction.** If “distinguishability” is defined by a classical Boolean partition, it imports A5 and fails contextually. If it is defined operationally as a task (e.g. a set of states is distinguishable iff a non-perturbing measurement task is possible), one avoids circularity but eventhood becomes task-relative; this is precisely the constructor-theory route (Section 3.4). In quantum theory, distinguishability is constrained by no-cloning/no-broadcasting and by the fact that non-orthogonal states are not perfectly distinguishable (Wootters–Zurek 1982; Dieks 1982 **[A]**). A fabric cannot posit arbitrary copyable classical distinctions without adding a classicality axiom.
- **Locality.** At least five inequivalent conditions appear in the literature: microcausality/commutativity of spacelike local algebras (AQFT); no-signaling/parameter independence (Bong et al.’s **L** **[P]**); Bell local causality/local hidden variables (Bell 1964 **[A]**; CHSH); No-Superdeterminism/freedom of choice (Bong et al. **[P]**); and QBist epistemic locality (no agent can have spacelike-separated experiences **[P]**). A “local causal fabric” claim must say which it means; quantum theory satisfies microcausality and no-signaling while violating Bell local causality, and the Wigner-friend theorems concern the combination of L with AOE and NSD, not no-signaling alone.

## 3. The strongest adversarial replacement: Obstruction-first relational process theory (ORPT)

This section states the strongest constructive alternative I can formulate. It is deliberately a *family* of closely related formalisms rather than a completed physical theory; no claim of literature novelty is made for any component (each has prior art cited), only for the way they are combined as an adversarial test of the causal-fabric program.

### 3.1 Primitives and axioms

**Primitive 1 — Interfaces and processes.** There are local interfaces (laboratories, systems, agents) and processes with input/output types. In the quantum case, a process is a completely positive trace-nonincreasing map between local input and output algebras; general operational probabilistic theories (OPTs) provide the same structure without assuming Hilbert spaces (Chiribella, D'Ariano, Perinotti 2010 **[A]**; categorical process theories in Coecke–Kissinger 2017 **[A]**). Probability is a scalar assigned only to closed networks/diagrams; there is no global state or global event set.

**Primitive 2 — Composition without a global order.** Processes compose sequentially and in parallel. Higher-order processes (supermaps) can take processes to processes and can control their order (the quantum switch **[A]**). The theory does not assume a global partial order on all events; a causal order exists only relative to a particular process network/diagram. Cyclic causal models and process matrices are admissible generalizations (Oreshkov et al. **[P]**; Barrett et al. **[A]**).

**Primitive 3 — Context presheaf / sheaf of local descriptions.** For a family of contexts (sets of compatible local operations), let $\mathcal F(C)$ be the set of local outcome assignments/probability tables for context $C$, with restriction maps along inclusions of contexts. A **global section** is a choice of outcomes compatible with every context. Quantum contextuality is precisely the failure of a global section (Abramsky–Brandenburger **[A]**). The theory therefore replaces the axiom “a global fabric exists” with the **presheaf plus its obstruction cohomology**; a global section, when it exists and is robust, is an emergent coarse-grained object, not a postulate.

**Primitive 4 — Histories and quantum measure.** A complete history is a closed process diagram or a total set of compatible outcomes along a chosen coarse-graining. A quantum measure (or decoherence functional) assigns weights to sets of histories subject to the grade-2 sum rule (Sorkin **[P]**); probabilities for ordinary experiments arise from coarse-graining/decoherence. There is no global present; time is part of a history’s sequential composition, and “timeless” global descriptions are permitted (Sorkin explicitly leaves open whether the history is a static painting or grows **[P]**).

**Primitive 5 — Relative facts and stable facts.** Outcomes are facts relative to the interfaces that interact (Rovelli 1996 **[P]**; Di Biagio–Rovelli 2021 **[P]**). A fact becomes **stable/objective** when its relativity can effectively be ignored because many records/observers agree or because decoherence suppresses interference. Quantum Darwinism and spectrum broadcast structures provide a concrete mechanism in open-system settings: environmental fragments carry redundant records of pointer states (Zurek **[A]**; Korbicz **[A]**). Stable facts are thus derived from process dynamics + record redundancy, not primitive.

**Primitive 6 — Derived geometry.** Operational distance, causal order, duration, dimension, and common environment are to be defined only from invariants of process/record structure (e.g. signalling relations in a classical limit, communication costs, overlap/redundancy of records, causaloid-like compression **[A]**). No supplied spacetime, lattice, metric, or global event order is assumed.

### 3.2 How ORPT accounts for the target phenomena

| Phenomenon | ORPT account |
|---|---|
| Bell/CHSH, KS contextuality | Local contexts are consistent; no global Boolean section; sheaf obstruction (Abramsky–Brandenburger **[A]**; Mermin **[P]**). |
| No-signaling | Local process composition; signalling only along explicit process wires; no global signalling constraint assumed beyond local quantum mechanics (**[P]**). |
| Wigner’s friend/FR/Bong | Facts are relative to interfaces; absolute AOE fails or single-world (S) fails; stable facts emerge only when records are shared (**[P]**). |
| Indefinite causal order | Higher-order processes/supermaps; quantum switch; process matrices; cyclic causal models (**[P]**, **[A]**). |
| Classical causal order | Emergent in the classical/decoherent limit when records select a stable coarse-graining (Oreshkov et al. **[P]**; Di Biagio–Rovelli **[P]**; Zurek **[A]**). |
| Persistent objects | Stable patterns of process composition/records that survive interactions; not primitive event atoms. |
| Embedded observers | Interfaces inside the process network; each has local facts; intersubjective agreement is an achieved record redundancy, not an axiom. |
| Computation | A pattern of process composition / a higher-order network / a class of tasks; not a trajectory through a global event poset. |

### 3.3 What ORPT costs and where it may fail

- **No single actual history.** This is the main cost. If “generative computation” requires a definite sequence of actual events (e.g. an actual construction that persists), ORPT must either add an actuality/branching postulate or recast generativity as a structural property of process networks/records. It cannot claim to explain why one history is actual rather than another without extra machinery.
- **Stable facts are not automatic.** Decohrence/records require a system-environment split and a preferred coarse-graining/pointer basis; in a fully relational theory these may be emergent or ambiguous. The split property in AQFT is not automatic (**[P]**/**[A]**), and quantum Darwinism’s redundancy conditions are nontrivial to realize (**[A]**).
- **Dynamics is missing.** Process matrices characterize correlations under local quantum mechanics, not a full interacting dynamics or gravity; cyclic models are a step, but unitarily extendible bipartite processes are causally separable (Barrett et al. **[A]**), so indefinite order may be a restricted resource.
- **Interface/agent circularity.** Saying facts are relative to “interfaces” or “systems” risks circularity unless interfaces are defined structurally by their process roles. Constructor theory’s explicit task-based definition of distinguishability is one attempt to avoid this (**[P]**).
- **Operational equivalence.** Wherever a global section exists (classical/decoherent regimes), ORPT may be empirically equivalent to a causal-fabric description; the disagreement is then ontological/interpretive. That is not a defect for an adversarial test—it sharpens exactly which claims are empirical and which are metaphysical.

## 4. Rival deflationary accounts (what else could supersede the fabric?)

### 4.1 Histories-first quantum measure + general boundary

Sorkin’s quantum measure theory **[P]** and Oeckl’s general boundary formulation **[A]** are the strongest “constraint/history-first” competitors. Sorkin: ontology is a single history or set of histories; dynamics is a quantum measure satisfying $I_3=0$; amplitudes-squared are derived; no event-poset primitive. Oeckl: assign state spaces to boundaries of arbitrary spacetime regions and amplitudes to regions; no global time slice; includes non-relativistic QM and QFT; suggests 3D quantum gravity as a realization and proposes 4D quantum gravity **[A]**. Isham’s review **[A]** documents why canonical quantum gravity faces a problem of time; Page–Wootters **[A]** shows how internal clocks can recover apparent evolution from a stationary global constraint. Together these make a serious alternative: **the fundamental object is a history/region amplitude structure, not a fabric of events**.

*Cost/limit:* a history space or region structure may still presuppose a background causal/spacetime structure; Sorkin explicitly uses a truncation time in the non-relativistic construction and lists avoiding it as an open problem for quantum gravity **[P]**. Oeckl’s proposal is not a completed 4D theory **[A]**. Neither has yet given a semantics for computation or generativity.

### 4.2 Constructor theory: modal/counterfactual deflation

Deutsch and Marletto **[P]** make counterfactual tasks primitive: “All other laws of physics are expressible entirely in terms of statements about which physical transformations are possible and which are impossible, and why.” They define computation as a permutation task, a computation variable as a set of attributes for which all permutations are possible tasks, information as a clonable computation variable, and **superinformation** as the property underlying quantum no-cloning/incompatibility/entanglement **[P]**. They explicitly rule out probability in fundamental laws and do not take events, histories, or a global state as primitive **[P]**.

*Adversarial significance:* this is the strongest deflation of A1/A3/A6. If constructor theory is the right framework, “the causal fabric” is at most an emergent/derived description; computation is a task class, and coherent extended generativity should be expressed as closure of possible tasks, recoverability, and maintenance of constructors (the defining property of a constructor is that it remains capable of causing the transformation again). “Sustained organization” becomes self-maintenance/interoperability of constructors.

*Cost/limits:* constructor theory still assumes substrates, constructors, a locality principle (principle II: composite state is an ordered pair and local constructions affect only local attributes), generic resources (VI), and regular networks (VII) **[P]**. It is a framework of principles without a quantitative dynamics or geometry; “possible” is not explicitly formalized in a way that avoids modal circularity, and deriving the Born rule or spacetime from its principles remains open. It is at present a deflationary critique/alternative schema, not a demonstrated superseding physical theory.

### 4.3 QBism: agent-first deflation

Fuchs, Mermin and Schack **[P]** take **experience** as primitive; quantum mechanics is a single-user tool for an agent’s probabilities for her subsequent experience; measurement outcomes are experiences created for the agent; probability-1 assignments are judgments, not objective mechanisms; and “reality differs from one agent to another,” with a common body of reality constructed through communication **[P]**. This is the most radical denial of A7/A8: there is no observer-independent fabric at all, only agent-relative models and their communicable overlap.

*Adversarial significance:* it forces the program to ask whether “the causal fabric” is a feature of the world or of a shared predictive model. Any claimed necessity about “the fabric” must say whether it is meant to hold for every agent’s model or for an agent-independent reality. QBism also offers a dissolution of Wigner-friend paradoxes (the friend’s outcome is in her experience; Wigner’s is not yet in his) **[P]**.

*Cost/limits:* QBism does not supply an observer-independent geometry or a world-level account of generativity; it must explain why intersubjective agreement and stable computation are so robust using only communication and shared experience. It is therefore a boundary/deflationary account rather than a constructive replacement for spacetime.

### 4.4 Records-first: quantum Darwinism / spectrum broadcast structures

Zurek **[A]** describes quantum Darwinism as the proliferation of multiple records in the environment of selected pointer states, giving classical robustness, effective collapse, and a framework for Born’s rule. Korbicz’s review **[A]** compares quantum Darwinism, spectrum broadcast structures and strong quantum Darwinism, and presents a generalized spectrum broadcast structure theorem. In this picture, objective classical facts are **emergent redundant records**, not fundamental event atoms.

*Adversarial significance:* it gives a concrete mechanism for the classical/objective layer that the causal-fabric program might otherwise assume. It supports a process-first ontology with derived eventhood, and suggests a direct research question for generativity: is sustained computation a consequence of record redundancy and error correction rather than a global event order?

*Cost/limits:* quantum Darwinism assumes a system-environment split, a tensor-product structure, and a decoherence mechanism; it does not address quantum gravity or background independence; and the review notes that a mutual-information plateau alone does not establish spectrum broadcasting **[A]**. It is a middle-level constructive rival, not a fundamental replacement.

## 5. What evidence would discriminate the alternatives?

1. **Observer-independent facts vs. relative facts.** The Wigner-friend/LF and FR theorems already predict that universal quantum control plus local agency forces violation of AOE/absolute facts. A **loophole-free LF-inequality violation with genuine observer-scale control** would strengthen the case for relative facts/process-first accounts; conversely, an empirical discovery of **objective collapse or loss of quantum controllability at observer scale** would restore a single-world absolute-event fabric (at the cost of universality). Current photon-path experiments are proof-of-principle only **[P]**.
2. **Indefinite causal order.** A **fully device-independent causal-inequality violation** (not assuming the quantum process-matrix description) would show that no definite global causal order underlies the observed correlations. A computational task with an **asymptotic, fault-tolerant separation** between indefinite-order and causally separable strategies would make the resource fundamental to computation. Conversely, a theorem that all physically realizable/unitarily extendible fundamental processes are causally separable (cf. Barrett et al. **[A]**) or that indefinite-order advantages vanish under realistic noise would support a (possibly emergent) global order.
3. **Global sections/contextuality.** Bell/KS experiments already establish no global Boolean value assignment for quantum contexts; the remaining discriminator is whether any viable fabric requires one. A noncontextual hidden-variable theory would refute quantum contextuality; failure of the sheaf/obstruction formalism to reproduce quantum correlations would weaken sheaf-first accounts.
4. **Record redundancy and objectivity.** Experiments testing spectrum broadcast structures (not merely mutual-information plateaus) would show whether objective classical facts require redundant records; if stable objectivity arises without redundancy, records-first accounts lose their mechanism.
5. **Background-free history/region formulations.** A covariant quantum measure or general-boundary formulation reproducing GR + QFT without a preferred time/region structure would support histories-first alternatives; a no-go showing that a truncation/background structure is unavoidable would weaken them.
6. **Constructor theory.** A derivation of quantitative Born-rule probabilities, no-signaling, causal order, and geometry from task principles (or a proof of equivalence with process theory plus modal semantics) would make it a serious superseding framework; continued absence of quantitative derivations keeps it a deflationary critique.
7. **Generativity test (the program’s own laboratory).** Implement computational universes with (a) indefinite/cyclic causal order, (b) contextual/no-global-section local constraints, and (c) process/record dynamics without a global event poset, and test whether unbounded self-reproduction, repair, and accumulation persist. If they do, a global causal fabric is not necessary for generative computation; if they fail by a sharp obstruction, that obstruction identifies the minimal global structure the program needs. This is the most direct discriminator for the central question.
8. **Lorentz/discreteness tests.** The Bombelli–Henson–Sorkin theorem says a Lorentz-invariant sprinkling cannot yield a finite-valency graph **[A]**; observed Lorentz invariance at high precision constrains discrete event-fabric models. A detection of discreteness or Lorentz violation would reopen the event-atom route.

## 6. Unresolved questions and recommended redirection

- **What is the actuality semantics of the fabric?** Established results force a choice among (Q)/(C)/(S) and among AOE/NSD/L. The program should explicitly state whether “existence in the fabric” means actual token occurrence, truth in a branching structure, relative fact, or mathematical definability. Without this, claims of necessity are underdetermined.
- **Can generative computation be defined without a global event order?** This is the central adversarial hypothesis. Candidate definitions: closure of process networks, self-maintaining constructors, stable record amplification, or intrinsic universality of a process category. The program should test whether these require a global section/order or whether they are weaker.
- **Can the program survive as a sheaf/process theory?** If yes, “global compatibility” becomes an obstruction theory, and the main theorems should be re-proved without assuming a global section. The sheaf-theoretic framework and spectral/sheaf cohomology of contextuality provide a ready language (Abramsky–Brandenburger **[A]**).
- **What is the status of indefinite causal order in a fundamental unitary theory?** The Barrett–Lorenz–Oreshkov result **[A]** suggests a sharp boundary; the program should determine whether its fabric can be cyclic/non-poset, and whether cyclic processes can support sustained computation and self-reference.
- **How are observers and stable facts defined without circularity?** Quantum Darwinism assumes a split; AQFT’s split property is extra; RQM takes interactions as primitive; QBism takes experience as primitive; constructor theory takes tasks as primitive. A comparative formal analysis is needed.
- **What is the mathematical object for “records” in a background-free theory?** If records are the bearers of emergent eventhood, their definition cannot rely on a supplied time/environment split. This is a key bridge between the computation-as-spacetime program and quantum gravity.

## 7. Evidence ledger and bibliography

**Legend:** [P] primary text read substantially; [A] abstract/metadata verified; [ARG] argument or synthesis of this report; [SPEC] speculative.

### Primary sources read substantially

- **[P] N. D. Mermin**, “Simple unified form for the major no-hidden-variables theorems,” *Physical Review Letters* **65**(27), 3373–3376 (1990). DOI: 10.1103/PhysRevLett.65.3373. Read: full 4-page PDF. Used: Peres–Mermin nine-observable square; six commuting-context constraints; product contradiction; KS contextuality.
- **[P] Č. Brukner**, “A no-go theorem for observer-independent facts,” *Entropy* **20**(5), 350 (2018), arXiv:1804.00749. Read: full HTML (sections 1–4). Used: OIF postulate (Boolean algebra with countably additive measure); assumptions 1–4; CHSH bound 2 vs quantum $2\sqrt2$; conclusion about relative facts.
- **[P] K.-W. Bong, A. Utreras-Alarcón, F. Ghafari, Y.-C. Liang, N. Tischler, E. G. Cavalcanti, G. J. Pryde, H. M. Wiseman**, “A strong no-go theorem on the Wigner’s friend paradox,” *Nature Physics* **16**, 1199–1205 (2020), arXiv:1907.05607. Read: PDF pages 1–7. Used: Theorem 1; definitions of AOE, NSD, L; LF inequalities; proof-of-principle photon experiment; caveats.
- **[P] D. Frauchiger and R. Renner**, “Quantum theory cannot consistently describe the use of itself,” *Nature Communications* **9**, 3711 (2018), arXiv:1604.07422. Read: full PDF pages 1–3 and targeted no-go theorem/interpretation table. Used: assumptions (Q), (C), (S); theorem statement; relative-agent framing; implicit assumptions agent/time; interpretation classification.
- **[P] O. Oreshkov, F. Costa, Č. Brukner**, “Quantum correlations with no causal order,” *Nature Communications* **3**, 1092 (2012), arXiv:1105.4464. Read: full HTML introduction/results. Used: process matrix conditions; generalized Born rule; causal separability; causal inequality $p_{\rm succ}\le3/4$; quantum value $(2+\sqrt2)/4$; classical-limit remark.
- **[P] R. D. Sorkin**, “Quantum mechanics as quantum measure theory,” *Modern Physics Letters A* **9**, 3119–3128 (1994), arXiv:gr-qc/9401003. Read: full PDF. Used: grade-2 sum rule $I_3=0$; amplitudes-squared derivation; histories ontology; truncation-time caveat; interpretation open.
- **[P] D. Deutsch and C. Marletto**, “Constructor theory of information,” *Proceedings of the Royal Society A* **471**, 20140540 (2015), arXiv:1405.5563. Read: PDF pages 1–14. Used: principle I; tasks; computation as permutation task; information as clonable computation variable; superinformation; principles II, VI, VII; no probability in fundamental laws.
- **[P] C. A. Fuchs, N. D. Mermin, R. Schack**, “An introduction to QBism with an application to the locality of quantum mechanics,” *American Journal of Physics* **82**, 749–754 (2014), arXiv:1311.5253. Read: full PDF pages 1–8. Used: experience primitive; single-user probability; outcomes created in experience; agent-dependent reality; communication and common reality; locality.
- **[P] C. Rovelli**, “Relational quantum mechanics,” *International Journal of Theoretical Physics* **35**, 1637–1678 (1996), arXiv:quant-ph/9609002. Read: abstract/metadata. Used: no observer-independent state; equivalence of systems; no observer/observed distinction; systems have information about each other.
- **[P] A. Di Biagio and C. Rovelli**, “Stable facts, relative facts,” *Foundations of Physics* **51**, 30 (2021), arXiv:2006.15543. Read: abstract/metadata. Used: facts at every interaction are relative; stable facts; claim of resolving FR/Brukner/Bong; decoherence role.
- **[P] C. Rovelli**, “What is observable in classical and quantum gravity?,” *Classical and Quantum Gravity* **8**(2), 297–316 (1991). DOI: 10.1088/0264-9381/8/2/011. Read: abstract. Used: hole argument; diffeomorphism-invariant relational observables; physical reference systems.
- **[P] J. Yngvason**, “The role of type III factors in quantum field theory,” *Reports on Mathematical Physics* **55**, 135–147 (2005), arXiv:math-ph/0411058. Read: abstract/metadata. Used: local algebras generically hyperfinite type III_1; no type-I tensor factor.
- **[P] L. Hardy**, “Towards quantum gravity: a framework for probabilistic theories with non-fixed causal structure,” *Journal of Physics A* **40**, 3081 (2007), arXiv:gr-qc/0608043. Read: abstract/metadata. Used: causaloid/physical compression; no fixed background causal structure; prior alternative.

### Primary sources inspected via abstract/metadata (full text not read)

- **[A] G. Chiribella, G. M. D'Ariano, P. Perinotti, B. Valiron**, “Quantum computations without definite causal structure,” *Physical Review A* **88**, 022318 (2013), arXiv:0912.0195. Used: quantum switch cannot be realized by fixed causal order without postselection/extra query.
- **[A] M. Araújo, F. Costa, Č. Brukner**, “Computational advantage from quantum-controlled ordering of gates,” *Physical Review Letters* **113**, 250402 (2014), arXiv:1401.8127. Used: $O(n)$ vs $O(n^2)$ query separation.
- **[A] J. Barrett, R. Lorenz, O. Oreshkov**, “Cyclic quantum causal models,” *Nature Communications* **12**, 885 (2021), arXiv:2002.12157. Used: causal nonseparability iff cyclicity for unitary processes; all unitarily extendible bipartite processes causally separable.
- **[A] S. Abramsky and A. Brandenburger**, “The sheaf-theoretic structure of non-locality and contextuality,” *New Journal of Physics* **13**, 113036 (2011), arXiv:1102.0264. Used: contextuality/nonlocality as obstructions to global sections; hierarchy Bell/Hardy/GHZ.
- **[A] R. Oeckl**, “A ‘general boundary’ formulation for quantum mechanics and quantum gravity,” *Physics Letters B* **575**, 318–324 (2003), arXiv:hep-th/0306025. Used: states on boundaries of arbitrary regions; region amplitudes; no global time; 3D quantum gravity example.
- **[A] C. J. Isham**, “Canonical quantum gravity and the problem of time,” arXiv:gr-qc/9210011 (1992). Used: review of problem of time.
- **[A] D. N. Page and W. K. Wootters**, “Evolution without evolution: dynamics described by stationary observables,” *Physical Review D* **27**, 2885–2892 (1983). DOI: 10.1103/PhysRevD.27.2885. Used: internal-clock recovery of evolution from a stationary constrained global state.
- **[A] S. Doplicher and R. Longo**, “Standard and split inclusions of von Neumann algebras,” *Inventiones Mathematicae* **75**, 493–536 (1984). DOI: 10.1007/BF01388641. Used: split property; intermediate type-I factor.
- **[A] H. Halvorson**, “Algebraic quantum field theory,” in *Handbook of the Philosophy of Physics* (North-Holland, 2006), arXiv:math-ph/0602036. Used: survey of AQFT foundational consequences.
- **[A] L. Bombelli, J. Henson, R. D. Sorkin**, “Discreteness without symmetry breaking: a theorem,” *Modern Physics Letters A* **24**, 2579–2587 (2009), arXiv:gr-qc/0605006. Used: no finite-valency graph associated to a Lorentz-invariant sprinkling.
- **[A] W. H. Zurek**, “Quantum Darwinism,” *Nature Physics* **5**, 181–188 (2009), arXiv:0903.5082. Used: redundant environmental records; classical robustness; Born-rule framework.
- **[A] J. K. Korbicz**, “Roads to objectivity: quantum Darwinism, spectrum broadcast structures, and strong quantum Darwinism—a review,” *Quantum* **5**, 571 (2021), arXiv:2007.04276. Used: comparison of objectivity mechanisms; generalized spectrum broadcast structure theorem.
- **[A] G. Chiribella, G. M. D'Ariano, P. Perinotti**, “Probabilistic theories with purification,” *Physical Review A* **81**, 062348 (2010), arXiv:0908.1583. Used: general probabilistic theories; operational postulates.
- **[A] B. Coecke and A. Kissinger**, *Picturing Quantum Processes: A First Course in Quantum Theory and Diagrammatic Reasoning* (Cambridge University Press, 2017). ISBN 978-1-107-10422-8. Used: symmetric monoidal categorical process language.
- **[A] J. S. Bell**, “On the Einstein Podolsky Rosen paradox,” *Physics Physique Fizika* **1**, 195–200 (1964). Used: Bell local causality / local hidden variables.
- **[A] S. Kochen and E. P. Specker**, “The problem of hidden variables in quantum mechanics,” *Journal of Mathematics and Mechanics* **17**(1), 59–87 (1967). DOI: 10.1512/iumj.1968.17.17004. Used: original KS contextuality theorem.
- **[A] W. K. Wootters and W. H. Zurek**, “A single quantum cannot be cloned,” *Nature* **299**, 802–803 (1982). DOI: 10.1038/299802a0; **[A] D. Dieks**, “Communication by EPR devices,” *Physics Letters A* **92**(6), 271–272 (1982). DOI: 10.1016/0375-9601(82)90084-6. Used: no-cloning constraints on classical copyable distinctions.

### Arguments and proposals of this report

- **[ARG] Trilemma for embedded observers.** Combine Brukner's OIF theorem, Bong et al.'s Local Friendliness theorem, and Frauchiger–Renner's (Q)/(C)/(S) theorem to argue that the program's conjunction of observer-independent event existence, embedded observers, and universal quantum control is inconsistent unless one assumption is relinquished. The theorems rule out conjunctions about observed-event facts, not every global mathematical structure; this is stated explicitly.
- **[ARG] Process/sheaf-first alternative (ORPT).** The five/six primitives in Section 3, the replacement of “global fabric” by a context presheaf with possible empty global section, the use of quantum measure/histories, and the treatment of eventhood as derived from decoherence/records. Components have prior art; the combination and its use as an adversarial test are this report’s proposal.
- **[ARG] Generativity without global order.** The conjecture that coherent extended generative computation may be realizable in a process/record structure with no global event poset or global section, provided stable records and composable processes exist. This is a conjecture, not a theorem; Section 5 item 7 states the direct test.
- **[ARG] Necessity claims must declare their layer.** The distinction among ontic actual-event fabric, mathematical global bookkeeping, and observer-relative model is required before any claim about what computation “requires of the fabric.”

### Limits of this report

- **Timeboxed.** The literature search was stopped at the parent’s signal; the bibliography is representative, not exhaustive. Several sources were read via abstracts/metadata rather than full text and are labelled [A]. No claim of completeness or novelty is made.
- **No new theorem is proved** about the necessity or sufficiency of ORPT for generative computation; the report supplies a precise statement of the adversarial alternative and the discriminating tests.
- **Interpretive neutrality.** Established no-go theorems constrain conjunctions of operational assumptions; their bearing on “the entire causal fabric” depends on whether that phrase is read ontologically, representationally, or epistemically. The report argues the program must make that reading explicit.
