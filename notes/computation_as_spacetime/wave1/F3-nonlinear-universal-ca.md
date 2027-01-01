# F3 — Nonlinear, Asynchronous and Computationally Universal Cellular Automata as Complete Causal Fabrics

*Independent angle F3, wave 1. Written from `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` without consulting prior dialectic/round notes. Timeboxed; no new simulations were run. All literature claims are labelled by evidence status.*

## 1. Orientation record

**Conceptual question (`DIRECTION.md`).** What must a causal fabric be like for coherent, extended, generative computation to exist within it? The charter's version is sharper: the primary object is the entire causal fabric; there is no supplied global time, lattice or schedule; time is intrinsic to causal relationships; an event's membership in the fabric is distinct from its accessibility to an embedded observer.

**Alternative explanations and competing formulations.** (i) Computation is a property of a supplied global lattice plus a local rule (standard CA). (ii) Computation is a property of an asynchronous partial order of events, with the schedule part of the causal fabric (event structures, occurrence nets, asynchronous CA). (iii) Computation is a property of a persistent domain plus collision algebra (domain–particle–interaction, glider systems). (iv) Computation is a property of a globally order-independent network (abelian networks), where schedule is irrelevant because local processors commute. These are not equivalent; F3's job is to locate where they coincide and where they cannot.

**What would count as an advance / boundary / failure.** An advance is a set of intrinsic definitions (coherent structure, effective dependence, causal cone, generative closure) that can be evaluated without supplied coordinates, labels or schedules, plus a clear statement of which computational power they force. A boundary result is a concrete rule or theorem showing that a tempting necessity claim fails (e.g. "universality requires bidirectionality", "order-independence implies universality", "universality implies generativity"). Failure would be importing a lattice/clock/glider ontology and calling it emergent, or equating a universal rule with a generative or self-maintaining world.

**Avoiding the metric trap.** No count of rules, particles, theorems or simulations is treated as progress. The load-bearing output is whether the proposed distinctions (syntactic vs. effective dependence, rule universality vs. sustained generativity, intrinsic vs. observer-recovered structure) change the central question.

**Unresolved.** How to define an object without choosing a background domain; whether every locally finite causal fabric supporting universality must contain a persistent domain; and whether asynchronous order-independence can coexist with full computational universality.

## 2. Proposed definitions

### 2.1 Causal fabric

A **causal fabric** is a triple
\[
\mathcal F=(E,\preceq,\mathcal R)
\]
where \(E\) is a set of events, \(\preceq\) is a partial order of causal reachability (reflexive, transitive, antisymmetric; \(e\preceq e'\) means \(e\) can affect \(e'\)), and \(\mathcal R\) is a local admissibility structure specifying which finite sets of events and local values may coexist. No global time coordinate, spatial lattice, cell identity or update schedule is assumed. For a synchronous CA, the natural event poset is the causal closure of \((x,t)\mapsto(x\pm 1,t+1)\); here the slicing and coordinates are a *presentation*, not part of the abstract fabric. For an asynchronous CA, events are actual state changes, and the schedule is part of \(\mathcal R\) unless explicitly declared irrelevant.

**Local finiteness.** Each event has a finite immediate causal past (equivalently, bounded causal in-degree); a fabric is *locally finite* if every causally bounded interval \([u,v]\) is finite. **Finite propagation** means the causal future of a finite set is bounded in every finite interval. These replace supplied locality assumptions and are the minimum needed for causal cones to be more than a global fan-out. *(Proposed.)*

### 2.2 Syntactic and effective causal cones

The **syntactic past cone** of event \(v\) is \(J^-(v)=\{u:u\preceq v\}\), and the **future cone** is \(J^+(v)=\{w:v\preceq w\}\). This is defined by the rule's dependence support and is an upper bound on possible influence.

The **effective dependence** of \(v\) relative to a context \(c\) is the set of events \(u\in J^-(v)\) whose variation, holding the rest of \(c\) fixed, can change the outcome at \(v\). A set \(A\subseteq J^-(v)\) is *jointly effective* in \(c\) if varying \(A\) jointly changes \(v\), while no proper subset does (synergy/non-additivity). Effective dependence is context-dependent, need not be transitive, and is generally not a fixed subgraph. It is the causal-fabric analogue of an intervention-sensitive dependence, distinct from realized correlation: two events may be correlated through a shared past without either affecting the other. *(Proposed; see the hand checks in §3.1.)*

### 2.3 Domain, coherent structure, signal, oscillator, interaction

A **domain** \(D\) is a causally self-similar region of a fabric: a family of admissible finite ribbons/substructures with finitely many local phases and a causal automorphism group (order-preserving correspondences) acting transitively on a set of repeated reference elements. In a synchronous presentation, \(D\) recovers the usual "spatially homogeneous invariant configuration set" of Rupe and Crutchfield; their definition requires time- and space-shift invariance and finite recurrence, and is formulated for a supplied lattice \(\mathbb Z^d\) *(primary-read: arXiv:1801.00515, §III.A, pp. 8–11)*. For a general fabric, the translation group is replaced by its intrinsic causal automorphisms.

A **\(D\)-coherent structure** is an admissible substructure \(X\) whose boundary conditions lie in \(D\), such that: (i) it is spatially localized relative to the domain (there is a finite causal interval containing all sites where \(X\) differs from \(D\)); (ii) it is temporally persistent: its causal future contains a uniquely determined descendant \(X'\) of the same schema, whose local values differ from the transported schema only within a bounded future cone; (iii) it has a definite phase/orientation class relative to the domain's automorphism group. This is a proposed coordinate-free lift of the definition of Rupe and Crutchfield *(primary-read: arXiv:1801.00515, §III.B, p. 11: spatial locality plus Lagrangian temporal persistence within the depth-1 future lightcone)*.

A **signal** is a coherent structure with a nontrivial transport class: its descendant lies in a different domain-relative location, and the class includes a characteristic relative displacement per recurrence. An **oscillator** is a coherent structure with zero transport class and nontrivial internal recurrence (a nontrivial period relative to the domain). Relative position and relative phase are defined by comparing the structure's associated reference elements through the domain; absolute coordinates are not required. In Rule 110 this is explicit: Cook replaces absolute \((x,y)\) coordinates, which are "almost impossible to work with", by domain-relative \(\uparrow\) distance (mod 6) and \(\uparrow\!\!/\) distance (mod 4), with glider widths conserved mod 14 *(primary-read: Cook 2004, pp. 13–17 and p. 15)*.

An **interaction** between coherent structures is a minimal future cone in which the incoming structures' future cones meet and the outgoing boundary data admits a new coherent structure (or a finite set of them). The **interaction signature** is the partial relation on schemas and relative-phase classes recording which input classes and relative phases produce which outputs. A **bound state** is a coherent structure whose decomposition into incoming structures is not unique or is only recovered at a finer phase resolution; Rule 54's \(\beta\) particle is described as a bound state of the colliding \(\gamma^+\) and \(\gamma^-\), with \(\gamma^++\gamma^-\to\beta\) *(primary-read: Rupe & Crutchfield 2018, §IV.B, pp. 16–17)*.

### 2.4 Computational universality, generativity, self-maintenance

- **Simulation-universal (Turing-universal).** There is a domain \(D\), a finite perturbation encoding of inputs, and computable encoder/decoder such that every halting Turing machine outcome appears as a coherent structure in the causal future, with the halting condition checkable in the fabric. Baburin et al. formalize the asynchronous version using ultimately periodic backgrounds, an encoder, a decoder and a finite halting pattern *(primary-read: arXiv:2502.05989, Def. 19, p. 78:12)*.
- **Intrinsically universal.** A fabric can simulate every fabric of the same dimension/class under uniform bulk encodings, space/time rescaling and translation. This is strictly stronger than Turing universality *(primary-read abstract: Ollinger 2009, arXiv:0906.3213; primary-read discussion: Baburin et al. 2025, §5, p. 78:11–12)*.
- **Generative.** A fabric is generative if its coherent-structure schemas are closed under interaction in a productive way: there is at least one interaction producing a new coherent structure (not merely annihilation), and from a domain-bounded initial perturbation the fabric can produce structures which themselves take part in further interactions. Generativity is a property of the collision algebra and the domain, not of the local rule alone.
- **Self-maintaining.** A domain can absorb or repair bounded damage and return to a domain region, while possibly emitting coherent structures. This is strictly stronger than generativity and is not established by universality. Rule 110's universality lives on a specially prepared ether with encoded gliders; Rupe and Crutchfield note that ECA 110 is the only ECA proven to support universal computation "on a specific subset of initial configurations", not on generic initial conditions *(primary-read: arXiv:1801.00515, §IV.C, p. 17)*. So universal rule \(\neq\) generative every-trajectory world.

## 3. Tests on concrete rules

### 3.1 Effective dependence is not the syntactic dependency graph: Rule 110 and Rule 90

Cook's Rule 110 is the radius-1 binary rule with local table
\[
F(000)=0,\ F(001)=1,\ F(010)=1,\ F(011)=1,\ F(100)=0,\ F(101)=1,\ F(110)=1,\ F(111)=0
\]
*(primary-read: Cook 2004, p. 1)*. Hand-inspection of the table already gives a clean test of effective dependence.

- In context \((0,1,0)\), \(F=1\). Flipping the left neighbor gives \((1,1,0)\mapsto 1\); flipping the right neighbor gives \((0,1,1)\mapsto 1\). Both immediate neighbors are effectively inert at that site, even though both lie in the syntactic past cone.
- In context \((1,1,1)\), \(F=0\). Flipping the left neighbor gives \((0,1,1)\mapsto 1\), flipping the right gives \((1,1,0)\mapsto 1\), and flipping the center gives \((1,0,1)\mapsto 1\). All three positions are effective.

Thus effective dependence is context-dependent and is not obtained by deleting edges from the rule's dependency graph. For a second, purely additive control, Rule 90's local function is \(F(\ell,c,r)=\ell\oplus r\) *(standard additive ECA; hand check)*: the center is syntactically in the neighborhood but is effectively inert in every one-step context. This supports a general point: the syntactic causal cone \(J^-(v)\) is a **bound**; realized effective dependence must be defined relative to interventions or contexts, and a single trajectory cannot identify it (shared-past correlations can mimic influence).

Consequence for the central question: a causal-cone or light-cone reconstruction from a fabric recovers only syntactic possibility unless it includes sufficient independent contexts or interventions. This is why a single observed spacetime field underdetermines the effective causal structure even when the domain and particle classes are recoverable.

### 3.2 Rule 110: relative invariants and collision engineering without absolute coordinates

Cook's construction supplies a concrete existence proof that a nonlinear, 2-state, radius-1 rule can be a universal causal fabric of glider interactions. Key structural results, all primary-read:

- **Ether and gliders.** Rule 110's generic asymptotic background is an "ether" of small white triangles; gliders are periodic localized deviations (Fig. 3–4, pp. 12–13). The glider table gives periods as \((t,x)\) displacement pairs and widths; the sum of widths is conserved mod 14, and odd-width particles are conserved mod 2 (pp. 13–14).
- **Relative phase replaces coordinates.** Cook works with \(\uparrow\) distance mod 6 and \(\uparrow\!\!/\) distance mod 4, explicitly because absolute coordinates are nearly unusable (pp. 15–17). The number of ways two gliders can collide is the absolute determinant of their \((\uparrow A,\uparrow B)\) period vectors (p. 14).
- **Crossing and spacing preservation.** When \(\bar E\) gliders cross \(C_2\) gliders, the spacings within each family are preserved (pp. 18–20). This solves the one-dimensional data-crossing problem and makes spacing a stable encoding.
- **Data conversion.** \(A_4\) collisions convert \(\bar E\)'s into \(C_2\)'s in two usable "short" and "big" reactions (pp. 20–24), with spacing relations that make the conversion invert spacings in a controlled way.
- **Historical record without accessibility.** Each acceptance/rejection emits a pair of "invisibles" which pass through tape data and ossifiers unharmed; they constitute "a permanent record of everything that has happened", with the gap between them encoding the event (p. 26). This is a precise example of the charter's distinction: events and records persist in the fabric even when no local agent can read them; the encoding exists but is not accessible to the gliders it passes through.
- **Universality and undecidability.** The construction emulates a cyclic tag system, hence a universal Turing machine, with fixed periodic boundary conditions; questions such as whether a given glider appears or whether the evolution becomes periodic are undecidable (pp. 8–11, 24–37).

**Boundary.** Universality holds for a specially prepared ether and encoded glider configuration; it is a theorem about a subset of initial conditions. It is not a theorem that every Rule 110 history is organized, nor that the rule maintains/repairs its ether against arbitrary damage. Rule 110 therefore supports **coherent extended computation** and a rich collision algebra, but does not by itself establish **sustained generativity** in the DIRECTION sense.

### 3.3 Rule 54: domain-relative objects, oscillators and a bound state

Rupe and Crutchfield analyze ECA 54 as "artificial particle physics" *(primary-read: arXiv:1801.00515, §IV.B, pp. 13–17)*. The domain has explicit symmetries with spatial period 4, temporal period 4 and recurrence time 2. The coherent structures include a stationary \(\alpha\) particle of temporal period 4, left/right moving \(\gamma^\pm\) particles of period 2, and a \(\beta\) particle of period 4 produced by \(\gamma^++\gamma^-\to\beta\). The paper reports that \(\beta\) acts as a bound state of the two \(\gamma\)'s and contains an internal phase slip of the surrounding domain. This is a concrete test of the proposed object definitions: object types are domain-relative, oscillators and signals are distinguished by transport class, and decomposition is not unique (the same region may be described as a \(\beta\) or as a bound pair of \(\gamma\)'s depending on the chosen temporal/phase resolution).

### 3.4 Asynchronous fabrics: local clocks are simulable, but one-way fabrics collapse

Baburin, Cook, Grötschla, Plesner and Wattenhofer provide the sharpest primary results for F3 *(primary-read: arXiv:2502.05989v3)*:

- An asynchronous CA blindly updates an arbitrary subset \(D_t\) of cells; a schedule must update every cell infinitely often (Defs. 2–3, pp. 78:3–4). The adversarial view requires robustness against every schedule.
- **Invariant histories** are the key schedule-independence property: after erasing repeated consecutive states, each cell's state sequence is the same under all schedules (Def. 4, p. 78:4). Commutativity plus monotonicity characterizes a natural subclass (Theorem 7, p. 78:4, citing Gács).
- **Flip automata networks (FANs)** have invariant histories by construction (Def. 8 and Prop. 9, p. 78:5). Neighboring-active ACA duality (Lemma 11, p. 78:6) ties a large subclass of ACAs to FANs.
- **Global clocks are simulable at a local cost.** A synchronous CA with \(q\) states and von Neumann/Moore neighborhood is simulated by an ACA with \(4q\) states in real time (Prop. 16, pp. 78:8–9), and a 1D first-neighbor CA by an ACA with \(3q\) states in \(1.5\)-linear time (Prop. 17, p. 78:10), using mountain-valley timer encodings. This improves the earlier quadratic overheads (Nakamura's \(3q^2\) construction, surveyed in Fatès 2014, §5.1, pp. 12–13).
- **One-way asynchronous automata are not universal.** Observation 20 and Theorem 21 (p. 78:13) show they are computationally equivalent to finite-state machines, via Lemmas 22–23. This is a genuine boundary: in an asynchronous adversarial setting, unidirectional causal influence cannot sustain universal computation. In synchronous CAs one-way universal automata do exist (p. 78:12, Fig. 6), so the obstruction is the combination of one-way dependence and schedule freedom, not one-way dependence alone.
- **Small universality.** Theorem 24: a 6-state first-neighbor universal ACA; Theorem 25: a 3-state von Neumann universal ACA (p. 78:14).

**What this says about schedules.** Defining simulation via invariant histories (Def. 15, p. 78:8) requires that synchronous configurations appear as complete encoded rows in the invariant history, so an observer can reconstruct the evolution even without knowing the update schedule. That is a positive reconstruction theorem *given an encoder, decoder, unpacking and timing factors*. It does not say an embedded observer with no encoding can recover the rule or the schedule. And when invariant histories hold, the schedule itself is behaviorally invisible: only the partial order/compressed per-cell history is recoverable.

Fatès's survey makes the pluralism explicit: there is no agreed definition of asynchronism; "full" vs. "partial" and stochastic vs. nondeterministic schemes differ; questions remain about equivalences between schemes and about a good definition of simulation between asynchronous systems *(primary-read via searchable full text: arXiv:1406.0792v2, §2 and Questions 1, 4; pp. 2–3, 12–14)*. It also documents phase transitions with synchrony rate and warnings about grid regularity (e.g. directed-percolation-type scaling and ECA 178 as a different class), which show that robustness of organization under schedule perturbation is a nontrivial, not automatic, property.

### 3.5 Abelian networks: order-independence without a clock, and its price

Bond and Levine define an **abelian processor** as one whose state transition and output letter counts depend only on the multiset of input letters, not their order (Def. 2.1), and an **abelian network** as a network of such processors (Def. 2.2). Their results *(primary-read: arXiv:1309.3445v3)*:

- **Least action principle** (Lemma 4.3, pp. 14–15): any legal execution processes no more letters of any type than any complete execution.
- **Halting dichotomy** (Lemma 4.4, p. 15): either no finite complete execution exists, or every legal execution is finite, a complete legal execution exists, and all complete legal executions have the same letter counts (the **odometer**, Def. 4.5, p. 15).
- **Order independence** (Theorem 4.6, p. 16): halting status, final processor states, total runtime and detailed local runtimes do not depend on the order in which processors act.
- **Monotone integer programs** (Theorem 4.9, pp. 17–18): halting networks compute the least fixed point of a monotone integer program; non-halting inputs have no feasible vector.

This is a clean proof that a causal fabric can have deterministic global output without a global schedule. But it also exposes a tradeoff. The local abelian axiom is strong: processors see inputs as multisets, which rules out order-sensitive conditional pathways of the kind a universal glider collision / cyclic tag system exploits. The paper's examples (sandpile, rotor networks, oil-and-water, mobile agents) do not establish Turing or intrinsic universality, and the authors explicitly note the practical deficiency that "determining when a network has finished computing requires some computational overhead" (p. 18). For F3 the lesson is: **schedule-independence is achievable, but it is not free and not equivalent to universality**; a fabric may have one without the other. Whether a universal abelian network exists, or whether universality forces some non-abelian residual, is an open boundary question.

### 3.6 Game of Life (literature lead, not independently audited)

Conway's Game of Life is the canonical 2D nonlinear rule with coherent gliders and collision-based logic; Rendell's pages report a Turing machine and a universal Turing machine built from glider collisions, and secondary LifeWiki material describes Turing completeness. I was unable to retrieve the Rendell pages in this timebox (fetch blocked), so these remain **leads only**; I do not use them for exact theorem/page claims. They are relevant to F3 because they show that universality can be carried by a 2D collision algebra with no supplied wires, using gliders, eaters, guns and still lifes as intrinsic objects. A careful F3 follow-up should verify the primary construction and test how much of its object ontology survives asynchronous updating (cf. Adachi–Peper–Lee, "Asynchronous Game of Life", *Physica D* 194 (2004) 369–384, a lead via Fatès's reference [67]).

## 4. What can and cannot be reconstructed without coordinates, labels, schedules

| Feature | Reconstructible from fabric? | Qualification |
|---|---|---|
| Causal partial order, past/future cones | Yes, by definition | Only syntactic reachability; effective dependence needs contexts/interventions |
| Domain and its symmetry/periods | Partly | Requires choosing the domain; Rupe–Crutchfield recover domain symmetries from local causal states but assume a supplied \(\mathbb Z^d\), lightcone template, speed \(c\), finite horizons \(h^\pm\) and statistical stationarity |
| Relative positions and phases | Yes, relative to a domain | Rule 110's mod-6/mod-4 distances are intrinsic domain-relative invariants; absolute \((x,t)\) coordinates are not |
| Absolute coordinates, labels, simultaneous present | No | They are presentation choices; causal order gives no unique slicing |
| Update schedule | No when histories are invariant; partly otherwise | Commutative/fan/invariant-history fabrics erase schedule information; non-commutative fabrics make the schedule part of the causal explanation |
| Generating rule | Not uniquely | Hidden cellular automata/transducers can generate fields no finite-radius CA generates (Rupe–Crutchfield p. 10); reflection/complement/rescaling give alternative presentations |
| Object decomposition | Not uniquely | \(\beta\) as bound state of \(\gamma^\pm\); different filters (DPID vs. local causal states) agree strongly but not exactly; horizons change the state set |
| Dimension / topology | Not without additional axioms | A supplied CA lattice provides \(d\); from an abstract event poset alone, embedding dimension is not determined |
| Accessible vs. merely existing record | Distinguish | Rule 110 invisibles preserve a complete history but are transparent to other gliders; observability requires an interaction |

Two further limits are worth stating sharply. First, Rupe and Crutchfield's claim that local causal states are "objective" because lightcones are preserved under Euclidean isometries *(primary-read: p. 23)* establishes only isometry-invariance in a supplied spacetime, not invariance under causal-fabric automorphisms or under changes of dimension/topology. Second, Baburin et al.'s invariant simulation shows a synchronous CA can be *encoded inside* an asynchronous one with a finite-state overhead, but the encoding and decoding maps are external constructions; it is not a theorem that an embedded observer can discover the synchronous presentation from the asynchronous fabric alone.

## 5. Proposed structural hypothesis for F3

**Hypothesis (F3).** For a locally finite, finite-propagation causal fabric to support coherent, extended, computationally universal organization, it must contain, at least in some region:

1. **A persistent background/domain** with enough residual symmetry to define relative position and phase and to store data redundantly (Rule 110 ether; Rule 54 domain; Life still lifes).
2. **A productive collision algebra**: coherent structures whose interactions yield coherent structures (not only annihilation), including at least one mechanism for signals to cross or combine without destroying all carried distinctions (Rule 110 spacing-preserving \(\bar E\)/\(C_2\) crossing; Rule 110 invisibles; spacing encoding).
3. **Conditional causal pathways / feedback**, or a substitute that makes schedules irrelevant without flattening conditional control. In an adversarial asynchronous 1D setting, one-way fabrics fail (Baburin et al. Thm 21); bidirectional communication appears necessary there, while synchronous one-way universality shows that synchrony can substitute for bidirectionality.
4. **Unbounded addressable structure or growing storage** to encode unbounded computations; finite-state collapse otherwise.
5. **Locality and finite propagation** so that cones, domains and stable objects are well defined.

These are proposed as a working characterization, not a theorem. The sharp boundary cases above show that (3) is formulation-dependent, (2) and (4) can be present without generativity, and order-independence (abelian networks) is an orthogonal axis rather than a sufficient condition.

**Generativity is not universality.** A universal fabric may remain trapped in a single prepared domain and fail to generate new object types or repair damage. A generative fabric may have a productive collision algebra but no universal programmability. A self-maintaining fabric may have robust recovery but only finite-state dynamics. Keeping these four grades separate—universal, intrinsically universal, structurally generative, self-maintaining—is the main guard against mistaking a large number of glider reactions for progress on the DIRECTION question.

## 6. Open problems and next tests

1. **Intrinsic local causal states.** Replace the supplied lattice/lightcone template with causal intervals and order-automorphism orbits; prove agreement with the Rupe–Crutchfield construction when a regular domain exists, and test on asynchronous event posets of Rule 110 and Life.
2. **Minimal causal axioms.** Determine the weakest form of local finiteness + domain + collision closure that forces universality or blocks it. The one-way asynchronous collapse is a model boundary result; analogies in event structures/occurrence nets may yield a general no-go theorem.
3. **Order-independence vs. universality.** Establish whether an abelian network (or a bounded extension with non-abelian control) can be Turing- or intrinsically universal. A negative result would identify a genuine tradeoff between schedule-independence and universality.
4. **Schedule-robust Rule 110 and Life.** Test whether the Rule 110 ether and glider algebra survive typical/adversarial asynchrony, and whether local timers (3q/4q construction) preserve the relative invariants. Use interventions to separate syntactic cones from effective dependence rather than measuring correlations only.
5. **Record accessibility.** Formalize the Rule 110 "invisible" phenomenon as a distinction between existence in the complete fabric and recoverability by a bounded observer; connect to the charter's observer substructure.

## 7. References and evidence status

- **[primary-read]** Matthew Cook, "Universality in Elementary Cellular Automata", *Complex Systems* 15(1) (2004), 1–40. PDF: https://content.wolfram.com/uploads/sites/13/2018/02/15-1-1.pdf. Read: Rule 110 table (p. 1), glider system definition (§2.3, pp. 8–9), gliders/ether (pp. 12–14), relative distances and widths (pp. 15–19), spacing preservation (pp. 19–20), data conversion (pp. 20–24), invisibles (p. 26), undecidability (pp. 35–37).
- **[primary-read]** Adam Rupe and James P. Crutchfield, "Local Causal States and Discrete Coherent Structures", *Chaos* 28, 075312 (2018); arXiv:1801.00515v1; DOI 10.1063/1.5021130. Read: lightcones and local causal equivalence (§II.B, Eqs. (1)–(3), pp. 4–6), domain definition (§III.A, pp. 8–11), coherent-structure definition (§III.B, p. 11), Rule 54 structures and \(\beta\) bound state (§IV.B, pp. 15–17), ECA 110 caveat (p. 17), isometry claim (p. 23).
- **[primary-read]** Ivan Baburin, Matthew Cook, Florian Grötschla, Andreas Plesner and Roger Wattenhofer, "Universality Frontier for Asynchronous Cellular Automata", MFCS 2025, LIPIcs 345, 78:1–78:25; DOI 10.4230/LIPIcs.MFCS.2025.78; arXiv:2502.05989v3. Read: Defs. 1–6 and Thm 7 (pp. 78:3–78:4), FANs Def. 8/Prop. 9/Lemma 11 (pp. 78:5–78:6), Defs. 12–15 (pp. 78:7–78:8), Props. 16–17 (pp. 78:8–78:10), Def. 19/Obs. 20/Thm 21/Lemmas 22–23 (pp. 78:12–78:14), Thms 24–25 (p. 78:14).
- **[primary-read]** Benjamin Bond and Lionel Levine, "Abelian Networks I. Foundations and Examples", arXiv:1309.3445v3 (12 Feb 2016), to appear *SIAM J. Discrete Math.* Read: Defs. 2.1–2.2 (pp. 2–3), Lemmas 4.1/4.3/4.4 (pp. 14–15), Def. 4.5 and Thm 4.6 (pp. 15–16), Thm 4.9 (pp. 17–18), concluding remarks (p. 18).
- **[primary-read via searchable full text]** Nazim Fatès, "A Guided Tour of Asynchronous Cellular Automata", *Journal of Cellular Automata* 9(5–6) (2014), 387–416; arXiv:1406.0792v2. Read: §2 definitions and Open Questions 1, pp. 2–3; §5.1–5.4 computing/order-independence, pp. 12–14; survey caveats on phase transitions and grid regularity. Also source for Adachi–Peper–Lee (2004) bibliographic lead.
- **[abstract read; framework lead]** Nicolas Ollinger, "Intrinsically Universal Cellular Automata", EPTCS 1 (2009), 199–204; DOI 10.4204/EPTCS.1.19; arXiv:0906.3213. Used only for the standard distinction between Turing and intrinsic universality.
- **[primary PDF retrieved, not audited before timebox]** Glynn Winskel, "Event Structures", in *Petri Nets: Central Models and Their Properties*, LNCS 255 (1987), 325–392, https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf; Peter Gács, "Deterministic computations whose history is independent of the order of asynchronous updating" (2001), https://www.cs.bu.edu/faculty/gacs/papers/commut.pdf (cited via Baburin et al. Thm 7); Pablo Arrighi and Gilles Dowek, "Causal graph dynamics", arXiv:1202.1098 (ICALP 2012, 54–66); Jérôme Durand-Lose, "Small Turing universal signal machines", arXiv:0906.3225. These are relevant neighboring formalisms (event posets, schedule-independent CA, graph rewriting with bounded propagation, collision-based signal machines), but are presented here as bibliographic leads, not as audited evidence.
- **[lead only; fetch failed]** Paul Rendell, "A Turing Machine in Conway's Game of Life", https://rendell-attic.org/gol/tm.htm, and "Universal Turing Machine", https://rendell-attic.org/gol/utm/index.htm. Search snippets report glider-collision constructions; not independently verified in this timebox.

## 8. Self-assessment

The strongest F3 findings are (i) the Rule 110 primary source shows that nonlinear glider collisions can implement universal computation with only domain-relative invariants (no absolute coordinates), and simultaneously shows universality is restricted to a prepared domain, not generic generativity; (ii) the asynchronous CA primary source gives both a schedule-independence notion (invariant histories) and a sharp boundary (one-way asynchronous CAs collapse to finite-state), plus a concrete linear-overhead simulation of synchrony by local timers; (iii) abelian networks give a clean, proved order-independence mechanism with a nontrivial price and no universality guarantee; (iv) effective dependence cannot be read off syntactic causal cones—Rule 110 and Rule 90 are hand-checkable counterexamples—so the causal-fabric theory must include interventions or contexts. What remains weakest is the coordinate-free definition of domain/object and the status of generativity; both are stated as proposals and open problems rather than proved results.
