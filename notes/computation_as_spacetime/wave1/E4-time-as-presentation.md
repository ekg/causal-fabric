# E4 — Time as Presentation

**Program:** Computation as Spacetime, Wave 1, independent angle E4.
**Question:** Is conventional time evolution one possible presentation of a more fundamental computational causal structure? What follows for admissible temporal directions, partial vs. total orders, gauge/time-reparameterization invariance, and intrinsic clocks?

**Evidence tags used below:** `[P]` primary text read directly; `[S]` bibliographic/secondary verification (source not fully read in this timebox); `[D]` derived here; `[I]` interpretive hypothesis, not established.

---

## 0. Orientation record (required by `DIRECTION.md`)

1. **Conceptual question.** The central question is what a causal fabric must possess for coherent, extended, generative computation to exist. E4 asks a narrower structural question: when we write down a "time evolution" (a state space, a slicing into instants, an update map), which parts of that description belong to the fabric and which are a choice of presentation? If time evolution is a presentation, then "what exists" is the entire relational structure, not a global state at a present instant. The relevant necessary conditions are therefore conditions on the order of dependence, on admissible re-presentations, and on embedded clocks.
2. **Alternative explanations / competing formulations.** (a) *Time-first*: a global time coordinate, foliation, or background clock is fundamental and causal order is derived from it. (b) *Order-first*: causal partial order (poset, event structure, causal set) is fundamental; total time orders, foliations, and clocks are presentations. (c) *Constraint-first*: a time-reparameterization-invariant theory with a vanishing Hamiltonian; time evolution is recovered relationally from a clock subsystem (Wheeler–DeWitt / Page–Wootters / Rovelli partial observables). (d) *State-first*: a deterministic global update on a state space; the history (not a static state) is the fundamental object, and the causal fabric is the dependency closure of updates. (e) *Branching/multiway*: nondeterministic or multiway structures where conflict and alternative histories are not temporal incomparability. (f) *Operational/agent-first*: observations are correlations among partial observables; time is a bookkeeping device internal to observers. Main analysis assumes a classical, definite, acyclic causal fabric; quantum indefinite causal order and closed timelike curves are treated as boundary contrasts.
3. **What counts as advance / boundary / failure.** Advance: a precise criterion for when two dynamical descriptions present the same causal fabric; a distinction between benign gauge (reparameterization/refoliation of a fixed order) and underdetermination (clock ambiguity that changes both order and law); a defensible account of what an intrinsic clock can mean. Boundary: explicit finite counterexamples where presentations coincide and where they cannot; a boundary between order (ordinal time) and duration (metric/clock rate). Failure: treating a chosen linear extension, foliation, or synchronous update schedule as intrinsic without proof; or concluding from clock ambiguity that all temporal structure is arbitrary.
4. **Avoiding the checklist trap.** This report is a conceptual and structural analysis, not a count of theorems or certificates. The load-bearing outputs are definitions, two elementary lemmas, and the counterexample table in §5–§6. No Lean formalization or numerical certificate is claimed here.
5. **Unresolved.** A gauge-invariant definition of "new organization" or generativity without a preferred time; infinite/non-separable fabrics and the existence of real-valued time functions; canonical intrinsic clocks; whether order dimension bounds computational power; whether quantum indefinite causal order or causal loops can be admitted as a "fabric" in the relevant sense. These are recorded in §8.

---

## 1. Working definitions: fabric, skeleton, presentation

**Causal fabric.** A causal fabric is a set of events \(E\) together with a dependency relation and whatever local data make an event a particular event (interfaces, values, local rule). In the minimal case used for temporal analysis we take the **causal skeleton** to be a partially ordered set (poset) \((E,\le)\): \(\le\) is reflexive, transitive, antisymmetric, and is read as "\(e\) can influence / is a prerequisite for \(f\)." Antisymmetry excludes causal loops. This is the causal-set convention `[P]` (Bombelli et al. 1987, p. 522) and the distributed-systems "happened-before" convention `[P]` (Lamport 1978, p. 559). In computational fabrics \(\le\) is the transitive closure of "event \(f\) consumes a distinction produced or preserved by \(e\)" (read-from / data-flow / message edges); in relativity it is causal precedence.

**Causal skeleton vs. full fabric.** The skeleton is the dependency order. The **full fabric** also contains local event content (labels, values, interfaces, rule instances). This distinction matters: two dynamics with the same dependency graph can differ in local laws. "Same causal fabric" will mean strong isomorphism of the full event structure unless explicitly qualified as "same skeleton."

**Event structures (more general).** For nondeterministic or concurrent systems the right object is often an event structure \((E,\le,\mathrm{Con})\): \(\le\) is a causal partial order, \(\mathrm{Con}\) is a consistency (compatibility) predicate on finite subsets, and a **configuration** is a down-closed consistent subset (a possible history or state) `[P]` (standard definition; Winskel 1987 `[S]`, expository notes read). Two events are **concurrent** if they are compatible and causally incomparable; two events are in **conflict** if they cannot both occur. Conflict is not temporal incomparability: nondeterministic alternatives are not "simultaneous." A single run of such a system is a maximal configuration, whose causal skeleton is a poset; the full event structure is a branching object.

**Temporal presentation.** A temporal presentation of a fabric is a structure \((T,\tau,\{F_{t,t'}\})\) where:
- \(T\) is a totally ordered index set (discrete, dense, or continuous);
- \(\tau:E\to T\) is a surjection with \(e<f\Rightarrow \tau(e)<\tau(f)\) (strictly order-preserving); equivalently, \(\tau\) is a **time function / layering**;
- for each \(t\le t'\), \(F_{t,t'}\) is a description of how the data on the slice \(\tau^{-1}(t)\) generate the data on \(\tau^{-1}(t')\), whose read-from dependency closure is \(\le\).

If \(\tau\) is injective, it is a **linear extension** (total order presentation) of the fabric. If fibers have more than one event, it is a **layering / foliation**; each fiber must be an antichain. A **dynamical description** is a presentation together with a factorization of \(F\) into local transitions and a scheduling of those transitions. Two descriptions present the same full fabric if there is a label-preserving order isomorphism of event structures; they present the same skeleton if their dependency closures are isomorphic.

---

## 2. Admissible temporal directions

"Temporal direction" is used in at least four distinct senses in the literature and in this program. Separating them avoids equivocation.

### 2.1 Linear extensions (global total time orders)

A **linear extension** of a poset \(P=(E,\le)\) is a total order \(L\) on \(E\) such that \(e\le f\Rightarrow e\le_L f\). The set \(\mathrm{Lin}(P)\) is the set of admissible global time orders.

**Lemma 1 (Szpilrajn).** Every partial order extends to a linear order. `[S]` (Szpilrajn 1930; for finite \(P\), immediate by topological sorting/induction `[D]`).

**Lemma 2 (recovery of the fabric from its presentations).** For every poset \(P\),
\[
P=\bigcap_{L\in\mathrm{Lin}(P)} L .
\]
`[D]` Proof: If \(e\le f\) in \(P\), every linear extension has \(e\le_L f\). If \(e,f\) are incomparable in \(P\), then the transitive closure of \(P\cup\{(e,f)\}\) is still a partial order (adding \(e<f\) creates a cycle only if \(f\le_P e\), which is excluded), so by Lemma 1 it has a linear extension \(L_1\) with \(e<_1 f\); similarly there is \(L_2\) with \(f<_2 e\). Hence no pair of incomparable elements lies in the intersection. ∎

**Consequence.** A single total order is never faithful to a fabric with any incomparability: it adds comparisons. The fabric is recovered only from the *whole family* of admissible total orders. This is the formal content of Lamport's statement that "it is only the partial ordering which is uniquely determined by the system of events" `[P]` (Lamport 1978, p. 561).

**Order dimension.** The minimum number of linear extensions whose intersection is \(P\) is the **Dushnik–Miller dimension** of \(P\) `[S]` (Dushnik & Miller 1941). Dimension 1 iff \(P\) is total; an antichain of \(n\ge 2\) elements has dimension 2; the diamond in §5 has dimension 2. Dimension is a candidate invariant of how far a fabric is from a single time order. Whether it has computational significance is open.

**Can any total order be admissible?** Not for a fixed fabric. Two total orders \(L_1,L_2\) can both present the same fabric \(P\) iff they agree on every pair comparable in \(P\) (i.e., both are linear extensions of \(P\)). If they disagree on a pair that is comparable in \(P\), they cannot both present \(P\). This is the formal "cannot" criterion for total-order presentations.

### 2.2 Layerings, foliations, and time functions

A **layering** is an order-preserving surjection \(\tau:E\to T\) onto a total order \(T\), with each fiber an antichain. Every linear extension induces a layering by taking fibers to be singletons; every layering can be refined to a linear extension by choosing a total order inside each fiber `[D]`. So layerings are quotients of linear extensions: they identify some incomparable events as "simultaneous."

In a continuous spacetime, an admissible foliation is a family of spacelike (achronal) hypersurfaces; a **time function** is a scalar increasing strictly along future-directed causal curves. In canonical gravity the foliation is described by a lapse \(N\) and shift \(N^a\), and the Hamiltonian constraint generates normal deformations: "many-fingered time," because different spatial points may be advanced independently `[S]` (DeWitt 1967; Isham 1992 §3.3.2, §3.4; Brown–Kuchař 1995 §IV.B `[P]`). A global time function is extra structure, not automatic: stably causal spacetimes admit one, and spacetimes with closed timelike curves do not.

**Real-valued clocks are extra structure.** A merely total order need not admit an order-embedding into \((\mathbb R,<)\): the long chain \(\omega_1\) cannot. A real-valued time function is a stronger assumption than a total order; laminar/order-theoretic "time" is ordinal, not metrical. This distinction is central to §4.

### 2.3 Temporal orientation and time reversal

For a directed poset \(P\), the opposite order \(P^{\mathrm{op}}\) reverses every causal arrow. \(P\) and \(P^{\mathrm{op}}\) have the same **comparability graph** (same undirected causal connectivity); they differ as directed fabrics. A reversible dynamics \(F\) and its inverse \(F^{-1}\) generate opposite orientations on the same undirected dependency graph. Whether they are "the same fabric" depends on whether temporal orientation is intrinsic or a gauge/choice.

If only an undirected causal-connectibility relation is supplied, a **temporal orientation** is a transitive orientation of that graph. There may be many such orientations: the comparability graph \(K_3\) of a three-event chain admits six total orders; the antichain admits none. In relativistic spacetimes, temporal orientability is a separate condition — existence of a continuous nowhere-zero timelike vector field; when it holds, there are two global choices of future cone, and a temporal orientation is a choice of one of them `[S]` (Malament 2012, §2.2, p. 128). The directed causal order is then part of the geometry, but the choice of which cone is "future" is not fixed by the order alone.

Mild qualification: the causal order of a spacetime is not in general a partial order if closed timelike curves are present; Bombelli et al. explicitly impose "noncircular" (\(x\le y\le x\Rightarrow x=y\)) to exclude them `[P]` (p. 522). Thus acyclicity is an axiom of the poset/event-structure model, not a theorem about arbitrary relativistic spacetimes.

### 2.4 Partial vs. total orders, and "no global present"

- A **total causal order** (a chain) has a unique linear extension and no concurrency. It is a special, degenerate fabric: every event is causally comparable to every other, so there is no independent subsystem or extended parallel structure.
- A **partial order** has incomparable events. In computational fabrics, incomparable means "neither causally affects the other" — concurrent, not necessarily spatially separated. In relativity, incomparable means spacelike separated — no signalling either way, though correlations may exist.
- A **total presentation order** can be imposed on any partial fabric by choosing a linear extension; this is an arbitrary extra choice, not causal structure (Lamport's logical clocks; a tie-breaking process order produces a total order of events, and different clock choices give different total orders `[P]`, p. 561).
- There is **no canonical global present**. A consistent global state is a **down-set** (order ideal) of the event poset. Chandy–Lamport record such a state without a common clock; the recorded state \(S^*\) need not be identical to any global state that occurred in the original run, but Theorem 1 shows it occurs in a permuted computation of the same events `[P]` (Chandy & Lamport 1985, pp. 63–64, 72). A cut is a presentation-dependent "now"; different cuts are not related by an intrinsic time order.

This answers one part of the central question: a fabric supporting extended concurrent computation cannot be a total causal order; it must have incomparability, and hence multiple admissible total presentations.

---

## 3. Gauge and time-reparameterization invariance

### 3.1 Monotone reparameterization

Let a history be a chain \(C\) with a time label \(\tau:C\to\mathbb R\). A **reparameterization** is a strictly increasing bijection \(f:\mathbb R\to\mathbb R\); replacing \(\tau\) by \(f\circ\tau\) leaves the order on \(C\) unchanged. A decreasing \(f\) reverses order and maps the history to one with the opposite temporal orientation; it is not an admissible future-preserving reparameterization unless time reversal is a symmetry.

In a **parametrized system**, the action is invariant under \(\tau\mapsto\tau'(\tau)\) with \(d\tau'/d\tau>0\). The relativistic particle is the canonical example: trajectories are parametrized by an arbitrary real parameter \(\tau\), the theory is reparametrization-invariant, and this leads to the constraint \(H(X,P)=0\) `[P]` (Isham 1992, §5.2.1, p. 72, eqs. 5.2.1–5.2.3). Different parameterizations of the same worldline are gauge-equivalent presentations of the same unparametrized history.

In canonical gravity the analogous statement is stronger: the spacetime diffeomorphism group acts as gauge; the Hamiltonian constraint \(H_\perp(x)\approx 0\) generates normal deformations; physical states satisfy the Wheeler–DeWitt equation and the "frozen formalism" has no external time parameter `[P]` (Isham 1992, §5.1.2, p. 66; §5.1.5, p. 68). A foliation is a gauge choice (a slice through the same spacetime), not an intrinsic sequence of global states.

### 3.2 What is invariant: complete observables

Rovelli's distinction is the clean operational statement `[P]` (Rovelli 2002, §§II–III, V):
- A **partial observable** is a quantity with a measuring procedure yielding a number; its value is not predicted by the theory (e.g., a clock reading \(t\), a position \(q\), a proper time \(\tau_b\), a satellite clock \(\tau_s\)).
- A **complete observable** is a quantity whose value (or probability distribution) is predicted: a relation between partial observables, e.g., \(q(t)\), or "the reading of clock \(S\) when clock \(B\) reads \(\tau\)."

In a generally relativistic context, "the distinction between dependent and independent partial observables is lost": predictions are relations \(f(q^a;\alpha)=0\) among partial observables, and a complete observable is a function on the space of solutions modulo gauge `[P]` (Rovelli 2002, pp. 3–5). The reading of a clock can be predicted only relative to another clock. This is the precise sense in which time evolution is a relational presentation: the gauge-invariant content is the family of correlations (complete observables), not a trajectory against an external \(t\).

**Intrinsic time function vs. material clock.** Brown and Kuchař make the distinction concrete. There is "no natural candidate for the intrinsic time" in vacuum gravity; "intrinsic clocks are strange contraptions" `[P]` (Brown & Kuchař 1995, p. 2). Coupling incoherent dust introduces a privileged dynamical reference frame and proper-time foliation; the dust time \(T\) is a spacetime scalar, the Hamiltonian constraint can be resolved as \(\mathcal H^\uparrow = P + h[g,p]=0\), and one obtains a functional Schrödinger equation with many-fingered time `[P]` (ibid., §§I, IV.B, eqs. 4.6–4.18). The dust is a *material subsystem* that supplies the clock and frame; its introduction changes the physical system and its observables. This is not a gauge choice but a physical reference system.

### 3.3 The clock-ambiguity warning

There is a more radical possibility: if the only fundamental datum is a constrained state with no designated clock, then different choices of clock subsystem can yield different effective laws. In a finite-dimensional discrete superspace, Albrecht and Iglesias write \(S=C\otimes R\), expand \(|\psi\rangle=\sum_{ij}\alpha_{ij}|t_i\rangle_C|j\rangle_R\), and show that by choosing a different tensor decomposition/basis ("clock" and "rest") and a unitary transformation, the *same* state can be reinterpreted as any initial state evolving under any Hamiltonian `[P]` (Albrecht & Iglesias 2008, §II.A, pp. 2–3). They call this the **clock ambiguity**, and propose quasi-separability/locality as extra conditions that could select a physical sector `[P]` (ibid., §III.D).

This is a genuine boundary on the claim "time evolution is only a presentation":
- **Benign gauge**: reparameterizing/refoliating a *fixed* causal order or event structure; the order and complete observables are invariant.
- **Underdetermination**: re-factorizing a single state into clock + rest when neither the order nor the clock subsystem is fixed; here the "presentation" can change the effective law. This is not gauge invariance of a fabric; it is absence of enough fabric structure to define a presentation at all.

Page–Wootters (1983) is the constructive antecedent: a stationary global state plus an internal clock gives conditional evolution without an external time `[S]` (not directly accessed; as summarized in Albrecht & Iglesias §II and widely discussed). The mechanism shows how relational evolution can arise; the clock ambiguity shows that the mechanism alone does not select a unique law. For E4 the lesson is that **a causal fabric must supply more than a global quantum state and a constraint**: it must supply the order/dependence structure (or a selection principle such as locality) that makes clock choice a presentation rather than a redefinition of physics.

### 3.4 Relational/thermal time (boundary option)

A still more radical option is **thermal time**: Connes and Rovelli propose that in a generally covariant quantum theory the physical time flow is given by the modular automorphism group of a state (Tomita–Takesaki), which for a Gibbs state agrees with Hamiltonian evolution up to inverse temperature `[S]` (Connes & Rovelli 1994, CQG 11:2899–2918; abstract/search). This makes time state-dependent and algebraic rather than geometric. It is an interesting candidate for an intrinsic clock, but it requires a von Neumann algebra, a state, and KMS/modular assumptions; it is not a consequence of causal order alone.

---

## 4. What can an "intrinsic clock" mean?

Four distinct notions are often conflated.

1. **Structural/logical clock.** A map \(c:E\to L\) into an ordered label set \(L\) such that \(e<f\Rightarrow c(e)<c(f)\) (a **strictly order-preserving** map). Lamport's clock condition is exactly one direction: \(a\to b\Rightarrow C(a)<C(b)\), and "we cannot expect the converse" because concurrent events would then be forced to share a time `[P]` (Lamport 1978, p. 560). A logical clock is intrinsic if definable from the fabric (e.g., the height/rank \(c(e)=\sup\{\text{length of chain ending at }e\}\) for a finite poset). It provides an ordinal timestamp, not a unique total order and not a metric.
2. **Material clock subsystem.** A designated sub-fabric \(C\subseteq E\) (or a family of events) whose own events form a chain and whose readings change monotonically along that chain. It is a physical system embedded in the fabric, coupled to what it measures. In GR its readings are proper times along worldlines; different worldlines need not agree (twin paradox), and its readings are partial observables. Rovelli: a clock reading can be predicted only relative to another clock `[P]` (p. 4). Page–Wootters: conditioning on clock states yields the effective evolution of the rest `[S]`. Brown–Kuchař dust: the clock is a material field with a back-reaction and a privileged foliation `[P]`.
3. **Intrinsic time function / foliation.** An order-preserving map \(\tau:E\to T\) whose fibers are slices (antichains). This is extra structure: it chooses which incomparable events are "at the same time." In a causal set, the order alone determines conformal geometry (Malament) but not the conformal factor; adding "volume = number" fixes the scale `[P]` (Bombelli et al. 1987, pp. 521–522). A time function is not uniquely determined by the order; even in Minkowski spacetime, many inequivalent spacelike foliations give different Hamiltonian evolutions of the same causal structure.
4. **State-dependent/thermal clock.** A one-parameter automorphism group of an algebra determined by a state (modular flow) `[S]` (Connes & Rovelli 1994). This is intrinsic to the algebraic/state description, but not to the causal order; it makes the clock depend on the global state.

**Criteria for a good intrinsic clock.** From the above, a minimal list `[D]/[I]`:
- **Chain condition:** the clock's own event set is totally ordered; otherwise it has no single reading.
- **Monotonicity/fidelity:** causally later events never get earlier readings (\(e<f\Rightarrow c(e)<c(f)\)); ideally injective up to a declared resolution on the sub-fabric of interest.
- **Embedding and coupling:** the clock is a subsystem of the fabric, not an external parameter; it interacts with what it times and can be read by other subsystems.
- **Non-disturbance/resource:** reading the clock must not destroy the organization being timed (or its back-reaction must be included). A clock that consumes the system is a transformation, not a passive reference.
- **Comparability on overlap:** where two clocks share events/messages, their readings must agree in order (and, for calibrated clocks, within a declared tolerance); a fabric may have many clocks that are elsewhere incomparable.
- **Resolution vs. coverage tradeoff:** high-resolution clocks need many events along a chain; a single chain cannot cover a partially ordered fabric. Hence a *network* of clocks, not one global clock, is the natural intrinsic timekeeping structure.
- **No perfect universal clock:** a clock that is both perfectly accurate and coupled to everything would require causal access to incomparable events, violating the order. Perfect global simultaneity is not available in a nontrivial partial order.

**The diamond (minimal local-clock example).** Let \(E=\{a,b,c,d\}\) with \(a<b<d\), \(a<c<d\), \(b\parallel c\). There are two maximal chains \(a<b<d\) and \(a<c<d\). A clock on the first chain can date \(b\) relative to \(a,d\); a clock on the second can date \(c\); neither determines whether \(b\) or \(c\) came "first," because they are causally incomparable. The two linear extensions \(a<b<c<d\) and \(a<c<b<d\) are both admissible; the layering \(\{a\},\{b,c\},\{d\}\) identifies them as simultaneous. The fabric has two maximal local clocks and no intrinsic global clock. This is the simplest counterexample to the assumption that a partial order automatically supplies a global present.

---

## 5. Explicit examples: two dynamical descriptions presenting the same fabric

| # | Fabric (skeleton) | Presentation 1 | Presentation 2 | Why same |
|---|---|---|---|---|
| E1 | Two incomparable events \(a\parallel b\) | Word \(ab\) (sequential schedule a then b) | Word \(ba\) | Mazurkiewicz trace \([ab]_I=\{ab,ba\}\) with \((a,b)\in I\); both linear extensions of the 2-antichain `[P]` (trace theory; Mazurkiewicz 1989 `[S]`) |
| E2 | Any poset \(P\) | Linear extension \(L_1\) | Linear extension \(L_2\) | Both extend \(P\); they agree on all \(P\)-comparable pairs. Lamport: any total order extending \(\to\) can be produced by suitable logical clocks; only the partial order is unique `[P]` (p. 561) |
| E3 | A distributed computation's event poset | Original run \(e_0,e_1,\ldots\) | Permuted run \(\mathrm{seq}'\) (swap independent events) | Chandy–Lamport Theorem 1: the recorded consistent cut \(S^*\) is a state of a permuted computation of the same events `[P]` (p. 72) |
| E4 | Diamond \(a<b<d\), \(a<c<d\), \(b\parallel c\) | Layering \(\{a\},\{b,c\},\{d\}\) | Layering \(\{a\},\{b\},\{c\},\{d\}\) or the other order | Both order-preserving; same skeleton; different "simultaneity" `[D]` |
| E5 | Chain \(a<b<c\) | Clock readings \((0,1,2)\) | Clock readings \((0,2,4)\) (or \((0,0.5,1)\)) | Related by strictly increasing reparametrization; same order. Durations differ, so if metric/duration is *not* part of the fabric this is gauge; if it is, they are different fabrics `[D]` |
| E6 | Disjoint union of two chains (two independent processes toggling) | Synchronous rounds: slices \(\{a_n,b_n\}\); global update \(F(a,b)=(1-a,1-b)\) | Asynchronous schedule \(a_1,b_1,a_2,b_2,\ldots\); intermediate state \((1-a,b)\) appears | Same causal skeleton (two disjoint chains); intermediate asynchronous states are cut artifacts not present in synchronous slices; macro-map can agree `[D]` |
| E7 | Product-order grid \(E=\mathbb N^2\), \((m,n)\le(m',n')\iff m\le m',n\le n'\) (locally finite causal set) | Foliation \(\tau_1(m,n)=m+n\) | Foliation \(\tau_2(m,n)=2m+n\) | Both strictly order-preserving, fibers antichains; different weighted "time" and simultaneity; same causal order `[D]` |
| E8 | Undirected comparability graph of a chain | Forward evolution \(F\) | Inverse evolution \(F^{-1}\) | Same undirected dependency graph, opposite orientation. They present the same fabric only if orientation is not intrinsic/gauge; otherwise they present \(P\) and \(P^{\mathrm{op}}\) `[D]` |
| E9 | A causally invariant rewriting system | Any single-way evolution under update order 1 | Any single-way evolution under update order 2 | By definition all yield isomorphic causal graphs; Gorard calls update-order changes discrete gauge transformations and causal invariance discrete general covariance `[P]` (abstract) |
| E10 | Constrained state \(|\psi\rangle\in C\otimes R\) with \(H|\psi\rangle=0\) | Evolution relative to clock \(C\) (conditional states \(\langle t_i|\psi\rangle\)) | Evolution relative to a different clock split/basis | Same global state; different effective Hamiltonians. Benign only if extra structure fixes the clock/order; otherwise clock ambiguity `[P]` (Albrecht–Iglesias §II) / `[S]` (Page–Wootters) |

**Notes on E5–E7.** E5 is the cleanest separation of order from duration: if the fabric is only \((E,<)\), a monotone reparameterization is pure gauge; if the fabric carries a metric, counting measure, or clock rates, it is not. E6 shows that "the global state at a time" is a cut-dependent notion even when the fabric is trivially two independent chains; the synchronous description is a *choice of layering*, not a consequence of the dynamics. E7 is a discrete toy analogue of choosing different spacelike foliations of one spacetime: the order is fixed, the foliation is a presentation.

**Notes on E9.** "Causal invariance" in the Wolfram-model sense means all single-way evolutions have isomorphic causal graphs irrespective of update order. The Wolfram Physics Project bulletin "Confluence and Causal Invariance" (2020) shows that causal invariance and confluence are not equivalent and neither implies the other `[P]` (bulletin text). We reproduce two elementary abstract examples in §6 (N5) rather than relying on the bulletin's images. Gorard's stronger claim — equivalence with discrete general covariance — is a framework-internal result `[P]` (abstract), not a general theorem about all fabrics.

---

## 6. Explicit examples: two dynamical descriptions that cannot present the same fabric

**N1. Disagreeing on a comparable pair.** \(P_1:a<b<c\); \(P_2:a<c<b\). Both are total orders on three events, but \(b<c\) in \(P_1\) and \(c<b\) in \(P_2\). As directed fabrics they are not isomorphic; no order-preserving bijection maps one to the other. If one forgets direction, both orient the same \(K_3\) comparability graph; that is exactly the information lost by replacing a poset with its comparability graph.

**N2. Adding a causal dependency.** \(P_1\): \(a<b\), \(a<c\) with \(b\parallel c\); \(P_2\): \(a<b<c\). \(P_2\) has a causal relation \(b<c\) that \(P_1\) lacks. A total order \(a<b<c\) can be a linear extension of \(P_1\) (a presentation of \(P_1\)), but \(P_2\) *as a causal fabric* is not \(P_1\). "Same linear extension" does not imply "same causal fabric"; conversely, two presentations can agree as total orders while presenting different fabrics if the total order is mistaken for the causal order. This is the central equivocation E4 must avoid.

**N3. Orientation reversal.** \(P:a<b<c\) versus \(P^{\mathrm{op}}:c<b<a\). Same comparability graph; opposite directed causal relation. If temporal orientation is intrinsic (directed order), they cannot present the same fabric. If the fabric is undirected and time reversal is a symmetry, they are two orientations of the same undirected structure; whether that counts as "same fabric" is a decision about what is intrinsic.

**N4. Non-commuting local updates (same local rule, different schedule, different fabric).** Two Boolean cells with local rule "copy the neighbor": \(a\leftarrow b\), \(b\leftarrow a\).
- *Synchronous:* \(a_t=b_{t-1}\), \(b_t=a_{t-1}\). The causal fabric has \(a_t\parallel b_t\) (each depends on the previous other cell), and the global map swaps \((a,b)\mapsto(b,a)\), preserving the distinction between the two bits.
- *Sequential in-place* (update \(a\), then update \(b\) reading the new \(a\)): \(a_t=b_{t-1}\), \(b_t=a_t=b_{t-1}\). The causal fabric has \(b_{t-1}<a_t<b_t\); the map copies \(b\) into both cells, erasing \(a\).

The local rule is the same in both; the causal order and the computation differ. This is a concrete "cannot": the two descriptions are not presentations of one fabric. The condition for schedule independence is that updates on concurrent events commute (Mazurkiewicz independence); otherwise the schedule is part of the physics/content, not a gauge choice. `[D]`

**N5. Confluence is not causal invariance (and vice versa).**
- *Confluent, not causally invariant:* rules \(a\to d\), \(a\to b\), \(b\to d\). From \(a\), one path has one event (\(a\to d\)); the other has two events (\(a\to b\to d\)). Both terminate at \(d\) (confluent), but the causal graphs have different vertex counts/structures, so update order changes the causal fabric. `[D]`
- *Causally invariant, not confluent:* rules \(a\to b\), \(a\to c\) with \(b,c\) terminal. Each single-way evolution has one event; the causal graphs are isomorphic (one vertex), but the final states \(b\) and \(c\) differ. `[D]`

These illustrate the bulletin's point that causal invariance is about isomorphism of causal graphs, while confluence is about a common final state `[P]` (Wolfram Physics Bulletins 2020). They show that "same final state" is not the right criterion for "same causal fabric"; and that "same causal graph" need not mean "same computational outcome." For E4, a generative fabric must specify which notion of equivalence is required for its presentations.

**N6. Causal loops fail the partial-order model.** If events \(a,b\) satisfy \(a<b\) and \(b<a\), antisymmetry fails; there is no linear extension and no total time order. Bombelli et al. exclude this explicitly ("no closed timelike curves") `[P]` (p. 522); spacetimes with closed timelike curves (e.g., Gödel spacetime `[S]`, Malament 2012 §3.1) are not posets under causal precedence. If such fabrics are admitted, the poset/event-structure formalism must be replaced by something else (or the loops treated as identifying events).

**N7. Indefinite causal order.** Oreshkov, Costa and Brukner drop the assumption of a definite global causal structure while keeping local quantum mechanics. They define a causal structure as a partial order with no causal loops `[P]` (Appendix A, p. 6), derive the causal inequality \(p_{\rm succ}\le 3/4\), and exhibit a process matrix \(W\) achieving \(p_{\rm succ}=(2+\sqrt2)/4>3/4\) `[P]` (pp. 1–2, 5, eqs. 2, 7, 8). They also prove that all *classical* local processes are causally separable `[P]` (p. 5). Thus: within a classical computational fabric, a definite causal order (and hence a poset presentation) may be natural; within local quantum mechanics it is not forced. If indefinite causal order is admitted, "time evolution" is not a presentation of a fixed poset; the causal structure itself is not a partial order. This is a boundary on the E4 framework, not a refutation of it for classical fabrics.

---

## 7. What E4 implies for coherent, extended, generative computation

The following are hypotheses and structural conclusions `[I]/[D]`, not theorems about all possible fabrics.

1. **Acyclicity and a definite dependency order.** A fabric must support an antisymmetric, transitive dependency relation if "past" and "future" are to be well defined. Causal loops, if allowed, destroy the partial-order presentation and require a different formalism. This is a condition on the fabric, not derived from computation alone.

2. **Nontrivial partiality.** A fabric supporting extended concurrent computation must have incomparable events (otherwise it is a chain, with no independent subsystems). Therefore it necessarily has multiple admissible linear extensions/layerings: a unique total time order is incompatible with extended concurrency. The set \(\mathrm{Lin}(P)\), or the family of layerings, is the intrinsic "temporal presentation space"; the fabric is recovered from it as their intersection (Lemma 2).

3. **Locally total, globally partial, and overlapping.** A single chain gives no concurrency; an antichain gives no coherence or causal propagation. The interesting region is in between: a fabric made of many locally total chains (processes, observers, clocks) that overlap at shared events/messages and generate a globally partial order. Coordination is achieved through these overlaps, not through a global clock. The diamond and the disjoint-union example are the minimal positive and negative controls. This suggests a **causal-thickness condition** (enough overlapping chains to compare and propagate organization) as a candidate for sustaining generativity; it is not yet sharply quantified.

4. **Gauge-invariant content must be invariant under admissible re-presentation.** Any claimed intrinsic computation must be unchanged under:
   - monotone reparameterization of a chain's labels (if only order is intrinsic);
   - replacement of one linear extension by another (if the fabric is partial);
   - replacement of a foliation by another admissible foliation;
   - schedule changes that swap independent (commuting) events.
   The invariant content is the causal skeleton plus local data modulo isomorphism, and the complete observables (relational correlations). If a computation's outcome depends on a scheduling choice that does not correspond to any causal dependency, the description has not separated representation from content. This is the precise form of "time evolution is one presentation."

5. **Causal invariance vs. confluence.** For rewriting/update systems, a sufficient condition for update order to be pure gauge is causal invariance (isomorphic causal graphs for every update order) `[P]` (Gorard abstract). This is stronger than confluence and not implied by it `[P]` (Wolfram bulletin); confluence is neither necessary nor sufficient for a unique causal fabric. A generative fabric that is not causally invariant must treat the update order as part of its causal content.

6. **Intrinsic clocks are local, embedded, and relational; no global clock is needed—or possible—in a nontrivial partial order.** A clock is a chain/sub-fabric with monotone readings; it yields a partial observable; predictions are correlations. A fabric may contain many clocks whose readings are incomparable away from shared events. A single global clock is an extra structure (a chosen layering or a total extension) and should not be assumed; if assumed, it must be derived or declared. Conversely, a fabric with no overlapping chains/clocks lacks the means to coordinate local computations. Coherent timing is a network property, not a global one.

7. **Order is not duration.** The causal order alone yields ordinal precedence (and, in the relativistic case, conformal geometry), not a metric or scale. Intrinsic durations require extra structure: a counting/volume measure (causal sets), a metric, a clock rate, or a material reference system. A theory that claims to derive duration from order alone is missing a structure; a theory that adds "volume = number" or a physical clock must say so explicitly. This is a boundary on "time as order."

8. **Temporal orientation is an extra choice or a symmetry, not a consequence of order.** If the fabric is directed, the arrow is intrinsic; if only undirected connectivity is given, one must supply an orientation. Time reversal maps \(P\) to \(P^{\mathrm{op}}\); a reversible dynamics does not by itself select an arrow. Sustained generative computation may require an effective arrow (e.g., asymmetric constraints, low-entropy boundary, or asymmetric update rules), but that is an additional premise—distinct from the logical viability of a causal order.

9. **The clock-ambiguity boundary.** A constrained global state plus arbitrary clock choice does not by itself define a presentation; it can underdetermine the effective laws. A fabric must supply either the dependency order or a selection principle (locality/quasi-separability) that distinguishes a physical clock from a re-factorization. This is the most important negative result for E4: not every "relational time" construction is a harmless presentation of one fabric.

10. **Generativity is a property of the fabric, not of a privileged time slice.** If time is a presentation, then "new organization arises" must be defined structurally: e.g., as a property of the partial order of events (existence of substructures, embeddings, persistent patterns, repair/reproduction relations) that is invariant across admissible presentations, or that holds along every admissible linear extension in an appropriate sense. Defining this gauge-invariantly is open (§8). Without it, the program risks quietly reintroducing a preferred time by defining generativity as "complexity increases from slice to slice."

---

## 8. Limits, open questions, and what would change the conclusions

- **Scope of the formalism.** The analysis assumes a classical definite causal order (poset/event structure). It does not cover quantum indefinite causal order (Oreshkov et al. 2012), superpositions of causal structures, or closed timelike curves; these are boundary cases where the very object "causal fabric" is not a poset. Within a classical computational fabric, causal order is natural; in quantum gravity, it may be emergent (as Oreshkov et al. suggest). E4's conclusions are conditional on the classical/definite-order regime.
- **Skeleton vs. full fabric.** The report separates causal skeleton from local event content but does not give a full theory of how local rules are encoded in an order. The counterexamples N4/N5 show that local rules plus schedule can change both skeleton and content; a complete theory must specify how local data are part of the event structure (labels, interfaces, conflicts).
- **Infinite and non-separable fabrics.** Lemma 1 uses Szpilrajn (choice). Real-valued time functions require more (order-embeddability into \(\mathbb R\)); a merely total order may not admit one. The relationship between order dimension, separability, and physical clock rates is not developed.
- **Canonical intrinsic clock.** We have criteria but no canonical construction. Whether a broad class of fabrics admits a canonical intrinsic clock network (or a canonical foliation) without adding a material subsystem is open. The clock-ambiguity result suggests that without extra structure there may be no unique answer; locality/quasi-separability may select one, but that is a hypothesis.
- **Generativity.** The report does not define generativity gauge-invariantly. Candidate definitions: existence of an embedding of one sub-fabric into another along a chain; a structural refinement/repair relation among configurations; monotone growth of some order-invariant complexity along every linear extension. None is established as adequate; this is the main unresolved conceptual gap from E4.
- **Order dimension and computational power.** Whether Dushnik–Miller dimension or the lattice of linear extensions constrains computational universality, causal depth, or the ability to synchronize is not known.
- **Literature/timebox.** The report was written under a 30-minute timebox. Some sources were read directly (`[P]`); others are cited from bibliographic/secondary verification (`[S]`). In particular, Malament's 1977 paper was not directly accessible; its content is cited via Bombelli et al. (1987, p. 521) and the 2012 book's table of contents/search entries. Page–Wootters (1983) was not directly accessed (publisher 401); its mechanism is cited as summarized in Albrecht–Iglesias and standard usage. Kuchař's 1992 review and the full Wolfram 2020 paper were not read; Isham's 1992 review, Brown–Kuchař, and Gorard's abstract were read directly. No novelty is claimed for the elementary order-theoretic lemmas or for the examples; they are standard or constructed here to make the E4 distinctions explicit.

---

## 9. References (exact where checked)

**Primary/read directly (`[P]`):**

- L. Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," *Communications of the ACM* **21**(7):558–565, July 1978. DOI: 10.1145/359545.359563. PDF: https://lamport.org/pubs/time-clocks.pdf (read via https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Time-Clocks-and-the-Ordering-of-Events-in-a-Distributed-System.pdf). Key pages: 558–561. QUOTES: partial order definition p. 559; clock condition and non-converse p. 560; "Only the partial ordering which is uniquely determined by the system of events" p. 561.
- K. M. Chandy and L. Lamport, "Distributed Snapshots: Determining Global States of Distributed Systems," *ACM Transactions on Computer Systems* **3**(1):63–75, Feb. 1985. DOI: 10.1145/214451.214456. PDF: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Determining-Global-States-of-a-Distributed-System.pdf. Key pages: 63–64 (no common clock; global state); 72 (Theorem 1; recorded state \(S^*\) may differ from all \(S_k\)).
- L. Bombelli, J. Lee, D. Meyer, R. D. Sorkin, "Space-Time as a Causal Set," *Physical Review Letters* **59**(5):521–524, 3 Aug. 1987. DOI: 10.1103/PhysRevLett.59.521. PDF: https://mathweb.ucsd.edu/~dmeyer/research/publications/SpacetimeCausalSet/SpacetimeCausalSet.pdf. Key pages: 521 (causal order determines topology, differential structure, conformal metric — citing Malament 1977); 522 (locally finite poset definition; noncircular/no CTCs; volume = number).
- C. Rovelli, "Partial observables," *Physical Review D* **65**, 124013 (2002); arXiv:gr-qc/0110035v3. DOI: 10.1103/PhysRevD.65.124013. Read from https://arxiv.org/pdf/gr-qc/0110035. Key sections: II (partial vs. complete observables), III (GR; independent/dependent distinction lost; complete observables on solution space mod gauge), V (quantum gravity; clock correlations).
- C. J. Isham, "Canonical Quantum Gravity and the Problem of Time," arXiv:gr-qc/9210011 (1992). Read from https://arxiv.org/pdf/gr-qc/9210011. Key sections: §5.1.2 p. 66 (frozen formalism; no external time); §5.1.5 pp. 68–69 (Wheeler–DeWitt); §5.2.1 p. 72 (relativistic particle reparametrization invariance \(\tau\mapsto\tau'(\tau)\), constraint \(H=0\)); §5.4.3 pp. 78–81 (WKB internal time depends on the quantum state).
- J. D. Brown and K. V. Kuchař, "Dust as a Standard of Space and Time in Canonical Quantum Gravity," *Physical Review D* **51**(10):5600–5629 (1995); arXiv:gr-qc/9409001v1. DOI: 10.1103/PhysRevD.51.5600. Read from https://arxiv.org/pdf/gr-qc/9409001. Key sections: §I p. 2 ("no natural candidate for intrinsic time"; "intrinsic clocks are strange contraptions"; reference fluid); §IV.B eqs. 4.6–4.18 (constraint resolution; Abelian algebra; many-fingered time).
- A. Albrecht and A. Iglesias, "The clock ambiguity and the emergence of physical laws," *Physical Review D* **77**, 063506 (2008); arXiv:0708.2743v2. DOI: 10.1103/PhysRevD.77.063506. Read from https://arxiv.org/pdf/0708.2743. Key sections: §II.A pp. 2–3 (tensor split \(S=C\otimes R\); arbitrary clock choice and unitary basis change; same state can be any state evolving under any Hamiltonian); §III.D (quasi-separability/locality).
- O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* **3**, 1092 (2012); arXiv:1105.4464v3. DOI: 10.1038/ncomms2076. Read from https://arxiv.org/pdf/1105.4464. Key pages: 1–2 (causal inequality \(p_{\rm succ}\le 3/4\)); 5 (process matrix example; \(p_{\rm succ}=(2+\sqrt2)/4>3/4\); classical processes causally separable); Appendix A p. 6 (causal structure as partial order: reflexive, transitive, antisymmetric, no causal loops).
- A. Gorard, "Some Relativistic and Gravitational Properties of the Wolfram Model," arXiv:2004.14810 (2021). Read abstract/full PDF via https://arxiv.org/pdf/2004.14810. Abstract: causal invariance = all causal graphs isomorphic irrespective of hypergraph updating order; claimed equivalent to discrete general covariance; updating-order changes = discrete gauge transformations.
- Wolfram Physics Project Bulletin, "Confluence and Causal Invariance," November 2020. URL: https://bulletins.wolframphysics.org/2020/11/confluence-and-causal-invariance/. Read text. Main claim: causal invariance and confluence are not equivalent and neither implies the other; causal invariance concerns isomorphism of causal graphs, confluence concerns common final states.
- A. Mazurkiewicz, *Mazurkiewicz traces* (lecture notes), https://www.mimuw.edu.pl/~ph209519/zajecia/WSPOLBIEGI2018/Mazurkiewicz.pdf. Read text. Definitions: dependence relation reflexive/symmetric, independence complement; trace = equivalence class under smallest congruence containing \(ab\equiv ba\) for independent \(a,b\); equivalence iff related by finite swaps of adjacent independent events. (Primary bibliographic reference below.)
- G. Winskel, *Event structures* (expository notes), https://www.cl.cam.ac.uk/~gw104/cg1.pdf (read summary via search; definitions of event structure \((E,\le,\mathrm{Con})\), configurations down-closed and consistent, concurrency as compatible incomparability). Primary reference below.

**Bibliographic/secondary (`[S]`):**

- D. B. Malament, "The Class of Continuous Timelike Curves Determines the Topology of Spacetime," *Journal of Mathematical Physics* **18**(7):1399–1404 (1977). DOI: 10.1063/1.523436. Statement as reported in Bombelli et al. (1987, p. 521) and bibliographic/search sources: a bijection preserving future-directed continuous timelike curves in both directions is a homeomorphism; for distinguishing spacetimes the causal structure determines the conformal metric. Not directly accessed.
- D. B. Malament, *Topics in the Foundations of General Relativity and Newtonian Gravitation Theory* (University of Chicago Press, 2012). Section 2.2, "Temporal Orientation and 'Causal Connectibility'," p. 128: temporal orientability via a continuous nowhere-zero timelike vector field; choice of one of two global co-orientation classes. Section 3.1 on Gödel spacetime (CTCs). Page content verified via search/table of contents; book PDF at https://sites.socsci.uci.edu/~dmalamen/bio/GR.pdf (only first 100 pp. extracted in this session).
- A. Szpilrajn, "Sur l'extension de l'ordre partiel," *Fundamenta Mathematicae* **16**:386–389 (1930). Every partial order extends to a linear order (verified via search/secondary).
- B. Dushnik and E. W. Miller, "Partially ordered sets," *American Journal of Mathematics* **63**(3):600–610 (1941). DOI: 10.2307/2371374. Order dimension = minimum number of linear extensions whose intersection is the poset (verified via search/secondary).
- A. Mazurkiewicz, "Basic notions of trace theory," in *Linear Time, Branching Time and Partial Order in Logics and Models for Concurrency*, LNCS **354**, Springer, pp. 285–363 (1989). DOI: 10.1007/BFb0013025.
- G. Winskel, "Event Structures," in *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS **255**, Springer, pp. 325–392 (1987).
- D. N. Page and W. K. Wootters, "Evolution without evolution: Dynamics described by stationary observables," *Physical Review D* **27**(12):2885–2892 (1983). DOI: 10.1103/PhysRevD.27.2885. Not directly accessed (publisher 401); mechanism as summarized in Albrecht–Iglesias §II.
- A. Connes and C. Rovelli, "Von Neumann algebra automorphisms and time-thermodynamics relation in generally covariant quantum theories," *Classical and Quantum Gravity* **11**(12):2899–2918 (1994); arXiv:gr-qc/9406019. DOI: 10.1088/0264-9381/11/12/007. Abstract: modular automorphism group / thermal time; for Gibbs state agrees with Hamiltonian flow up to inverse temperature.
- B. S. DeWitt, "Quantum Theory of Gravity. I. The Canonical Theory," *Physical Review* **160**:1113–1148 (1967). DOI: 10.1103/PhysRev.160.1113. "Many-fingered time" canonical framework (verified via search/secondary; also discussed in Brown–Kuchař and Isham).
- C. J. Isham, "Canonical Quantum Gravity and the Problem of Time," in *Integrable Systems, Quantum Groups, and Quantum Field Theories*, eds. L. A. Ibort and M. A. Rodríguez, Kluwer, 1993 (arXiv:gr-qc/9210011) — cited above as read.
- K. V. Kuchař, "Time and interpretations of quantum gravity," in *Proceedings of the 4th Canadian Conference on General Relativity and Relativistic Astrophysics*, World Scientific (1992); reprinted *International Journal of Modern Physics D* **20**:3–86 (2011). DOI: 10.1142/S0218271811019347. Not directly read.
- P. Arrighi and S. Martiel, "Causal graph dynamics," arXiv:1202.1098 (2012); *Information and Computation* (2012). Mentioned as neighboring discrete causal-graph formalism; not used in detail.
- S. Wolfram, "A Class of Models with the Potential to Represent Fundamental Physics," arXiv:2004.08210 (2020); *Complex Systems* **29**(2):107–536 (2020). Not directly read (PDF too large); causal invariance as discussed in Gorard and the bulletin.
