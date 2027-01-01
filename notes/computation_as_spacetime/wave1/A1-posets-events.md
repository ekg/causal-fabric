# A1 — Causal Spacetime without Coordinates: Partial Orders, Event Structures, and Minimal Computational Causality

*Wave 1 independent report, Program A1. Governing document: `/home/erikg/causal-fabric/DIRECTION.md` (read in full). Primary literature checked with `web_search`/`fetch_content`; citations and exact locations are collected in §7. No other project files were modified; no prior internal wave notes were consulted.*

---

## 0. Orientation record

1. **Conceptual question addressed.** From `DIRECTION.md`: what must a causal fabric possess for coherent, extended, generative computation to exist within it, and conversely what global spacetime structures are compatible with local computational relationships? This report isolates the order/event-structure layer of that question: what minimal structure on events, dependencies, interfaces, and composition makes a causal fabric computationally meaningful rather than an arbitrary combinatorial order?
2. **Alternative explanations and competing formulations.** The main alternatives considered are:
   - an order-only causal fabric: a causally ordered event set, with local finiteness and/or bounded valency added (causal-set kinematics; Bombelli–Lee–Meyer–Sorkin 1987; Surya 2019);
   - a branching possibility fabric: prime or general event structures with causal order, conflict, and enabling (Nielsen–Plotkin–Winskel 1981; Winskel 1987);
   - a history-family fabric: configuration structures, with event structures and occurrence nets as presentations (van Glabbeek–Plotkin 2009);
   - a commutation fabric: trace monoids and finite asynchronous automata with an explicit independence relation (Mazurkiewicz 1987; Zielonka 1987);
   - a local-interface fabric: events with finite input/output interfaces and local rules, composed in parallel or by gluing (the minimal formulation proposed in §3, used here as bookkeeping rather than as a canonical foundation).
   Assumptions made throughout: events are atomic occurrences; causal order is a strict partial order; no global clock, foliation, coordinate, metric, dimension, topology, or spatial lattice is assumed; both finite and infinite fabrics are allowed unless stated; for computational semantics, local interfaces and enabling premises are finite. A distinction is maintained between (i) an **actual history fabric**, a single occurrence structure, and (ii) a **possibility fabric**, the family of alternative histories and their conflict/enabling relations.
3. **What would count as an advance, a boundary result, or a failure.** An advance would be a definition or theorem separating genuinely computational structure from arbitrary ordering, ideally a structural consequence shared by all coherent extended generative fabrics. A boundary result is a sharp counterexample showing that an order-theoretic condition (local finiteness, bounded valency, past-finiteness, branching, etc.) is insufficient or that two structures share an order but differ computationally. Failure would be a report that only lists definitions and finitary examples without clarifying the conceptual divide. The most defensible results here are boundary/negative results: pure causal order is computationally underdetermined; conflict and disjunctive enabling are not order-theoretic; locality conditions are independent; and no independent time follows from order alone.
4. **Avoiding proxy measures.** This report does not treat theorem count, example count, formalization size, or an audit checklist as evidence of progress. The test is whether each result changes what can be said about the central question: whether a fabric can sustain coherent, extended, generative computation, and what global causal structures that requires or permits. Where a candidate definition fails on a simple control (antichain, chain, finite conflicting pair), the failure is recorded rather than hidden.
5. **Unresolved and possible redirection.** The hardest items are left open: a precise non-vacuous definition of generativity; a full embedded-observer notion (accessibility is only crudely captured by causal past here); whether finite-interface local computation can coexist with Lorentz-invariant discrete causal structure given the Bombelli–Henson–Sorkin obstruction; and how interval/compositional structure could yield intrinsic geometry. The findings redirect subsequent work to (a) interface-labelled/configuration event structures and (b) explicit tests separating sequential ticking, trivial parallel noise, branching without interaction, and reconvergent extended computation. No supervisor decision is needed for this report.

---

## 1. Executive summary

- A strict partial order of events is the minimal **causal** object, but it is not by itself a minimal **computational** object. Every finite partial order can be realized as the causal order of a finite deterministic one-shot interface computation (§3.3), a point already visible in Nielsen–Plotkin–Winskel’s identification of “elementary event structures” with partial orders and their realization by causal nets (NPW 1981, pp. 88–89).
- Branching choice and conflict cannot be represented by the downsets of a single global poset. The family of downsets of a poset is closed under union, whereas two mutually exclusive events each occurring in some history violate that closure (§3.4). Disjunctive causation—an event enabled by either of two alternative predecessors—also need not come from any global causal partial order (Winskel 1987, Example 1.2.2 and §1.2.7).
- The relevant semantic object is therefore a **family of configurations** (possible histories), equivalently (up to configuration equivalence) an event structure, a pure configuration structure, or a safe/1-occurrence Petri net under the appropriate correspondence (Winskel 1987, Theorem 1.1.9; van Glabbeek–Plotkin 2009, Theorem 2 and §§4–5).
- “Local” conditions are a hierarchy, not one condition. Local finiteness (finite intervals), past-finiteness (finite causal past of each event; event-structure “finite causes”), and bounded valency are pairwise independent in the relevant directions; each admits small counterexamples (§2.2). Causal-set kinematics alone admits infinite antichains, disconnected chains, and other computationally sterile fabrics.
- Observers can be modeled as chains; an event at the end of a chain accesses only its causal past. Events outside that past—including incomparable and future events—may exist in the actual fabric without being accessible. Order-theoretic twins with the same causal past and future are indistinguishable by order alone, an issue hidden by the future/past-distinguishing hypotheses used in continuum causal-order reconstruction (§4).
- There is no independent time: linear extensions are possible sequential presentations, not intrinsic global time. The causal order is the intersection of all linear extensions, and in the presence of incomparable events the linear extension is non-unique (§2.3). This matches Lamport’s “happened-before” partial order and Rideout–Sorkin’s explicit treatment of sequential-growth labels as fictitious external time/gauge.
- For the converse question: every past-finite computational event poset is automatically a causal set (locally finite), so causal-set kinematics is compatible with all such histories—but very weak. Recovering conformal geometry from continuous causal order requires manifold, dimension, and future/past-distinguishing assumptions (Malament 1977; Surya 2019, Theorem 1); recovering metric volume requires additional order-plus-number/statistical structure. At the discrete statistical level, no finite-valency graph can be associated to Poisson sprinklings of Minkowski in a Lorentz-equivariant measurable way (Bombelli–Henson–Sorkin 2006/2009, Theorem 1 and corollary).
- No claim of novelty is made for the core order/event-structure definitions or for the correspondence theorems; those are prior art. The synthesis, finite-interface formulation, counterexample catalogue, and the boundary statements about computation versus arbitrary order are the intended contribution of this note.

---

## 2. Causal order as minimal structure

### 2.1 Definitions

**Definition 2.1 (causal order).** A causal order is a pair \(P=(E,\prec)\) where \(E\) is a set of events and \(\prec\) is a strict partial order on \(E\): irreflexive and transitive. Write \(x\preceq y\) for \(x=y\) or \(x\prec y\). For \(x\in E\):

\[
P^-(x)=\{z:z\prec x\},\qquad P^+(x)=\{z:x\prec z\},
\]
\[
J^-(x)=P^-(x)\cup\{x\},\qquad J^+(x)=P^+(x)\cup\{x\}.
\]

The order interval between comparable \(x\preceq y\) is

\[
[x,y]=\{z:x\preceq z\preceq y\}.
\]

Events \(x\ne y\) are **incomparable**, written \(x\parallel y\), if neither \(x\preceq y\) nor \(y\preceq x\). A **link** (cover relation) is a pair \(x\prec y\) with no \(z\) such that \(x\prec z\prec y\). The **valency** of \(e\) is the cardinality of its set of links incident with \(e\); we write \(L(e)=\{z:z\text{ is a link-upper or link-lower neighbour of }e\}\). A **chain** is a totally ordered subset; an **antichain** is a subset of pairwise incomparable events. A **downset** (order ideal, causal past-closed set) is \(H\subseteq E\) such that \(x\in H\) and \(z\prec x\) imply \(z\in H\). A **linear extension** is a total order \(\prec_L\) on \(E\) extending \(\prec\).

**Definition 2.2 (causal set and locality variants).** In the causal-set literature a **causal set** is a locally finite partial order: for all \(x\preceq y\), the interval \([x,y]\) is finite (equivalently \(|I[x,y]|<\infty\) for the exclusive interval \(I[x,y]=P^+(x)\cap P^-(y)\); the inclusion of endpoints is immaterial for finiteness). The standard axioms are acyclicity, transitivity, and local finiteness (Surya 2019, pp. 11–12; Bombelli–Lee–Meyer–Sorkin 1987). We distinguish:

- **locally finite**: every interval \([x,y]\) is finite;
- **past-finite** (resp. **future-finite**): \(P^-(x)\) (resp. \(P^+(x)\)) is finite for every \(x\);
- **finitely branching**: every event has finitely many immediate predecessors and finitely many immediate successors;
- **bounded valency**: \(\sup_{e\in E}|L(e)|<\infty\).

Finite causal past of every event is the concrete meaning of the event-structure “principle of finite causes” (Winskel’s prime event structures; van Glabbeek–Plotkin 2009, §4.5–4.6). It is strictly stronger than local finiteness.

### 2.2 Independence of the locality conditions

**Proposition 2.1 (separations).**
1. Past-finiteness implies local finiteness. The converse fails.
2. Local finiteness does not imply bounded valency, and bounded valency does not imply local finiteness.
3. Past-finiteness does not imply bounded valency.
4. Local finiteness together with bounded valency does not imply past-finiteness or future-finiteness.
5. Local finiteness is satisfied vacuously by infinite antichains; none of these conditions by itself implies causal connectedness, nontrivial dependence, branching, or generativity.

*Proof and witnesses.*

1. If \(x\preceq y\), then \([x,y]\subseteq J^-(y)\). If \(P^-(y)\) is finite, so is \([x,y]\). For the converse, take \(E=\mathbb Z\) with the usual order: every interval between integers is finite, but \(P^-(0)=\{\ldots,-2,-1\}\) is infinite. Thus local finiteness does not imply past-finiteness.
2. Let \(E=\{r\}\cup\{a_n:n\in\mathbb N\}\), with \(r\prec a_n\) and no other comparisons. Then \([r,a_n]=\{r,a_n\}\) is finite, so \(P\) is locally finite, but every \(a_n\) is linked to \(r\), so \(|L(r)|=\aleph_0\): unbounded valency. Conversely, let \(E=\mathbb N\cup\{\infty\}\) with \(n\prec m\) iff \(n<m\) in \(\mathbb N\), and \(n\prec\infty\) for all \(n\). Every integer \(n\) has at most the two link neighbours \(n-1,n+1\), while \(\infty\) has no lower link (every \(n<\infty\) has \(n+1\) strictly between it and \(\infty\)); hence valency is bounded by 2. But \([0,\infty]=\mathbb N\cup\{\infty\}\) is infinite, so the order is not locally finite. This is the **limit-event** counterexample.
3. The star of item 2 is past-finite: \(P^-(a_n)=\{r\}\) and \(P^-(r)=\varnothing\); yet \(r\) has infinitely many links.
4. \(\mathbb Z\) is locally finite and bounded valency 2, but neither past-finite nor future-finite.
5. The infinite antichain has no comparable pairs, so every interval is finite; it is past- and future-finite, valency 0, and has no causal influence at all.

∎

The following table collects the examples and their properties. “Finite height” means a finite bound on chain lengths.

| example | locally finite | past-finite | bounded valency | finite height | intended reading |
|---|---:|---:|---:|---:|---|
| finite diamond | yes | yes | yes | yes | finite fork–join history |
| \(\mathbb N\) chain | yes | yes | yes (\(\le 2\)) | no | sequential ticking |
| \(\mathbb Z\) chain | yes | no | yes (\(\le 2\)) | no | no initial event |
| infinite antichain | yes | yes | yes (0) | yes | no causal propagation |
| star \(r\prec a_n\) | yes | yes | no | yes | infinite fanout interface |
| \(\mathbb N\cup\{\infty\}\) (\(n\prec\infty\)) | no | no at \(\infty\) | yes (\(\le 2\) links) | no | limit event, no immediate predecessor |
| full binary tree (ancestry order) | yes | yes | yes (\(\le 3\)) | no | branching without merging |
| \(\mathbb N^2\) product order | yes | yes | yes (\(\le 4\)) | no | branching and merging |

All rows except the last two are immediate from the arguments above; the binary tree has finite pasts and finite intervals, a root with two children and each non-root at most one parent plus two children, and the product order has past \([0,i]\times[0,j]\) finite and gives a finite fork–join pattern with two incomparable immediate predecessors of \((i,j)\). Both have unbounded chain length. The formal definitions of the causal-set conditions are in Surya (2019, §3, pp. 11–12); the example distinction between local finiteness and finite cardinality is also discussed there (p. 25), where sample spaces of past-finite posets are used for growth dynamics.

**Interpretation.** Local finiteness says only that a bounded causal diamond contains finitely many events; it does not say that an event has only finitely many causes in its entire past, nor that it has a finite interface, nor that the fabric is connected or generative. Past-finiteness is the natural discrete analogue of “an event has a finite causal past/explanation”; bounded valency is the natural order-level shadow of a finite interface degree. None is forced by the bare notion of partial order.

### 2.3 No independent time: linear extensions

**Proposition 2.2 (causal order is the invariant; total time is not).** Let \(P=(E,\prec)\) be a finite poset. For distinct \(x,y\in E\):
1. \(x\prec y\) iff every linear extension \(\prec_L\) of \(P\) has \(x\prec_L y\).
2. If \(x\parallel y\), there exist linear extensions \(\prec_{L_1}\) with \(x\prec_{L_1} y\) and \(\prec_{L_2}\) with \(y\prec_{L_2} x\).

Hence \(\prec\) is exactly the intersection of all linear extensions of \(P\). In particular, if \(P\) has any incomparable pair, no linear extension is canonical.

*Proof sketch.* The forward direction of (1) is immediate. For (2), add the relation \(x<y\) and take the transitive closure. There is no cycle: a cycle would give a path from \(y\) to \(x\) in \(P\), contradicting \(x\parallel y\). The resulting strict partial order can be extended to a linear order by repeatedly choosing a minimal element (finite case); doing the same with \(y<x\) gives the opposite extension. For (1) in the reverse direction, apply (2) when \(x\not\prec y\). The infinite case is Szpilrajn’s extension theorem (Szpilrajn 1930, pp. 386–389). ∎

**Consequences.**
- A linear extension is a **sequential presentation** of the same causal order, not an additional physical time. Lamport (1978, pp. 559–561) defines “happened before” as the smallest relation containing process order, message send-to-receive, and transitivity; it is an irreflexive partial order, concurrent events are incomparable, and any total ordering extending it is obtained by a choice of logical clocks that is “somewhat arbitrary”; only the partial order is uniquely determined by the event structure.
- Rideout–Sorkin (2000, §I.A, p. 024002-2) make the same point in causal-set dynamics: the sequential growth order is a “fictitious external time” introduced to define the dynamics; different natural labellings (their footnote 2 identifies natural labellings with linear extensions) leading to the same causal set are pure gauge, and “we do not think of the process as happening ‘in time,’ but rather as ‘constituting time.’”
- Surya (2019, p. 11) likewise notes that in causal-set theory the order relation replaces coordinate time and evolution has meaning only in this intrinsic sense.

Chain length is an order-intrinsic combinatorial quantity, but a chain observer’s count of ticks is local to that chain; assigning a duration or global rate requires extra structure (a measure, clock law, or the statistical order-plus-number correspondence of causal sets). Thus the order gives precedence and causal ancestry, not an independent global time coordinate.

---

## 3. Computational causality beyond order

### 3.1 A minimal local-interface formulation

The following is a deliberately minimal port-and-rule presentation. It is used to make precise the sense in which events, interfaces, dependencies, and composition can be present in a fabric. It is not claimed to be canonical; event structures, occurrence nets, and trace automata are prior, better-developed presentations of related ideas (§3.5–§3.6).

**Definition 3.1 (interface-labelled causal system).** Let each port \(p\) have a value domain \(V_p\). A **local event** is a tuple
\[
e=(I_e,O_e,\rho_e),
\]
where \(I_e\) and \(O_e\) are finite, disjoint sets of ports and
\[
\rho_e\subseteq \Big(\prod_{p\in I_e}V_p\Big)\times \Big(\prod_{q\in O_e}V_q\Big)
\]
is a local constraint. An event with \(I_e=\varnothing\) is a source event; one with \(O_e=\varnothing\) is a sink/observation event.

A **causal interface system** is a structure
\[
\mathcal N=(E,\{\rho_e\}_{e\in E},D)
\]
where \(D\) is a set of channels, each channel being a directed link from an output port of one event to an input port of another, such that:
1. every input port has at most one incoming channel, and every output port has at most one outgoing channel (point-to-point; copying, if needed, must be internal to a local rule);
2. the directed event graph underlying \(D\) is acyclic.

The **causal order** \(\prec_{\mathcal N}\) on \(E\) is the transitive closure of the event edges of \(D\). Thus, in this minimal model, causal order is not stipulated separately: it is induced by channels. Local constraints can be arbitrary relations, including nondeterministic ones. A **valuation** for a downset \(H\subseteq E\) assigns a value to every port occurrence of every event in \(H\) such that every local constraint holds and every channel in \(H\) carries equal values at its endpoints. An **admissible history** is a pair \((H,v)\) with \(H\) a downset and \(v\) a valuation. A finite history \((H,v)\) is **enabled to add** \(e\notin H\) with output values \(w\) if all causal predecessors of \(e\) lie in \(H\), the input values supplied by channels into \(e\) and \(w\) satisfy \(\rho_e\), and \(H\cup\{e\}\) is an admissible history. A **complete history** is a maximal admissible history. A local system is **deterministic** if each \(\rho_e\) is the graph of a single-valued function from input values to output values.

**Lemma 3.2 (deterministic finite evaluation and gluing).** Suppose \(\mathcal N\) is finite, acyclic, and all local constraints are functional; fix values for all input ports that have no incoming channel. Then:
1. there is exactly one valuation \(v\) of all ports satisfying every local constraint and channel equality;
2. \(E\) itself is the unique maximal admissible history; every event is enabled in every topological order;
3. if \((H_1,v_1)\) and \((H_2,v_2)\) are admissible histories with the same external input values, they agree on the intersection and their union is again admissible.

*Proof sketch.* Induct in a topological order of the acyclic event graph. For the first event, all its inputs are external or come from earlier events; functionality gives a unique output tuple. Inductively the next event has uniquely determined inputs, and so on. Uniqueness of the valuation follows by the same induction. For (3), the agreement on common events follows from uniqueness on their causal pasts, and every local constraint on \(H_1\cup H_2\) is already satisfied in one of the histories; channel equalities hold by the shared valuation on the intersection. ∎

**Interpretation.** In a finite deterministic point-to-point acyclic interface system, local determinism plus acyclicity already yields unique global evaluation and coherence; there is no room for conflict or branching. Nondeterminism, conflict, missing inputs, shared resources, or non-injective local rules are needed for alternative histories. This is a small theorem about the minimal model, not about all concurrent systems (shared memory, broadcast, and non-pure Petri nets behave differently).

**Composition operations.**
- **Parallel composition** \(\mathcal N_0\parallel\mathcal N_1\): disjoint union of events and channels, no cross-channel. The causal order is the disjoint union of the two orders. Admissible histories are pairs of component histories; for deterministic systems the unique global valuation is the product of component valuations.
- **Gluing / serial composition** \(\mathcal N_0\to\mathcal N_1\): identify or connect finitely many output ports of \(\mathcal N_0\) with input ports of \(\mathcal N_1\) of matching type, adding directed channels. The resulting event graph must remain acyclic; the new causal order is the transitive closure. A **synchronization** is a local event with input ports served by several components (a join); it is not a global clock.
- **Hiding/internalization**: declare some interface ports internal. If sources are not externally supplied, source events may generate values nondeterministically; no single global initial state is required.
- **Feedback**: a literal directed cycle is excluded because it would destroy the strict partial order. Iterative feedback must be represented by an infinite or finite unfolding in which each occurrence depends on earlier occurrences; causal loops are not allowed unless an additional non-acyclic foundation is adopted.

**Proposition 3.3 (preservation under composition).** Parallel composition preserves acyclicity, local finiteness, and bounded valency when the components have them. A finite one-way gluing from \(\mathcal N_0\) to \(\mathcal N_1\) preserves local finiteness and bounded valency when both components have them and the gluing is acyclic. A finite gluing from past-finite components preserves past-finiteness.

*Proof sketch.* Parallel intervals lie in one component. For a gluing with finitely many channels from sources \(a_1,\ldots,a_k\in \mathcal N_0\) to targets \(b_1,\ldots,b_k\in\mathcal N_1\), any new interval between \(x\) and \(y\) can cross the gluing only through one of the finitely many channels, so it is a finite union of intervals of the form \([x,a_i]\) in \(\mathcal N_0\) and \([b_j,y]\) in \(\mathcal N_1\); these are finite and there are finitely many. Bounded valency changes only at the finitely many attachment ports. Past-finiteness is preserved because a causal predecessor of an event in the glued system lies either in the finite past of a target or in the finite past of one of the finitely many source events. ∎

This minimal model makes precise what a finite interface and finite causal premises mean; it does not yet define branching semantics or generativity. Event structures supply the standard branching semantics.

### 3.2 Event structures and configuration structures

**Definition 3.4 (general event structure; Winskel 1987).** A (general) event structure is a triple \(\mathcal E=(E,\mathrm{Con},\vdash)\) where:
- \(E\) is a set of events;
- \(\mathrm{Con}\subseteq \mathcal P_{\mathrm{fin}}(E)\) is a nonempty consistency predicate, downward closed: \(X\in\mathrm{Con}\) and \(Y\subseteq X\) imply \(Y\in\mathrm{Con}\);
- \(\vdash\subseteq \mathrm{Con}\times E\) is an enabling relation satisfying monotonicity: \(X\vdash e\) and \(X\subseteq Y\in\mathrm{Con}\) imply \(Y\vdash e\).

A subset \(x\subseteq E\) is a **configuration** if (i) every finite subset of \(x\) is in \(\mathrm{Con}\) (consistency) and (ii) every \(e\in x\) is **secured**: there are finitely many \(e_0,\ldots,e_n=e\) in \(x\) with \(\varnothing\vdash e_0\) and \(\{e_0,\ldots,e_{i-1}\}\vdash e_i\) for \(1\le i\le n\). This is Winskel’s Definitions 1.1.1–1.1.2 and Proposition 1.1.3 (Winskel 1987, pp. 326–327). Securing is the event-level expression of finite local justification: an event cannot require an infinite set of premises in order to occur.

Winskel proved that families of configurations satisfy finite-completeness, finiteness, and coincidence-freeness, and conversely that every such family determines an event structure with the same configurations (Winskel 1987, Theorem 1.1.9, pp. 328–329, and Theorem 1.1.13, p. 329). A **stable** event structure adds the axiom
\[
X\vdash e,\;Y\vdash e,\;X\cup Y\cup\{e\}\in\mathrm{Con}\;\Longrightarrow\; X\cap Y\vdash e,
\]
which guarantees that in each configuration every event has a unique minimal enabling set; this yields a local partial order of causal dependence inside each configuration (Winskel 1987, Definition 1.2.1, p. 331; Theorem 1.2.3; Proposition 1.2.6, pp. 332–333). Stability is needed because general event structures can express disjunctive enabling and resolvable conflict; see §3.4.

**Definition 3.5 (prime event structure).** A prime event structure (in the form used by Winskel and analyzed in van Glabbeek–Plotkin 2009, §4.5–4.6) is a triple \(\mathcal E=(E,\le,\#)\) where \(\le\) is a partial order, each principal ideal \(\{d:d\le e\}\) is finite (**finite causes**), and \(\#\) is an irreflexive, symmetric conflict relation that is hereditary along \(\le\):
\[
d\le e\ \text{and}\ d\#f\ \Longrightarrow\ e\#f.
\]
Its configurations are the conflict-free left-closed subsets \(X\subseteq E\): no \(e,e'\in X\) with \(e\#e'\), and \(d\le e\in X\Rightarrow d\in X\). (The original Nielsen–Plotkin–Winskel 1981 event structures on pp. 99–101 use the same \((E,\le,\#)\) format without requiring finite causes; the finite-causes principle is added in the later prime-event-structure formulation—see van Glabbeek–Plotkin 2009, §4.6.)

**Definition 3.6 (configuration structure and coherence).** A **configuration structure** is a pair \((E,\mathcal C)\) with \(\mathcal C\subseteq\mathcal P(E)\). It is:
- **rooted** if \(\varnothing\in\mathcal C\);
- **downward closed** if \(X\in\mathcal C\) and \(Y\subseteq X\) imply \(Y\in\mathcal C\);
- **finitary** if all configurations are finite;
- **closed under compatible/directed unions** if unions of families that are pairwise compatible (every finite subfamily has an upper bound in \(\mathcal C\)), or of directed subfamilies, are again in \(\mathcal C\).

Winskel’s characterization theorem identifies the families arising from event structures as those satisfying finite-completeness, finiteness, and coincidence-freeness; stable event structures correspond to adding closure under bounded nonempty intersections; prime event structures correspond to additional irredundancy and closure properties (Winskel 1987, Theorem 1.1.9; van Glabbeek–Plotkin 2009, Corollaries 14–17 and 21). van Glabbeek–Plotkin (2009) further show:
- every pure configuration structure is represented by a pure event structure with the same left-closed configurations (Theorem 2, p. 4);
- safe Petri nets, occurrence nets, event structures, configuration structures, and propositional theories are behaviorally related by translations preserving (various fractions of) configurations (§1, §4–§5).

This gives a precise operational meaning to **coherence** at the history level: a family of possible histories is coherent when it is rooted, downward closed, locally finitary in the sense that events are secured by finite configurations, and closed under gluing of compatible subhistories; the exact closure package selects the event-structure class. We use this established framework rather than inventing a new coherence axiom system.

### 3.3 Actual fabrics versus possibility fabrics

The program brief insists that the primary object is the entire causal fabric, that nothing is destroyed, and that an observer may lose access without events disappearing. To keep this separate from branching alternatives, the following two-level usage is adopted in this report:

- A **possibility fabric** is an event structure or configuration structure \((E,\mathcal C)\), with events, enabling, and possibly conflict. Conflict and alternatives live here; the elements of \(\mathcal C\) are the possible histories (configurations) and a maximal configuration is a possible complete history. An event may exist as a possible event without occurring in a given history.
- An **actual history fabric** is one chosen maximal configuration \(H\), together with admissible interface values; its occurrence ordering is the restriction of the causal order. In this actual fabric an event is not deleted when later events fail to depend on it: \(H\) is a downset, so all predecessors remain. Events not in \(H\) are not “destroyed”; they were alternative events in the possibility fabric, not part of this actual history.

This is a modeling choice, not a metaphysical claim. It lets us say precisely what “event existence” and “observer accessibility” mean: existence in the possibility fabric is membership in \(E\); actuality is membership in the chosen \(H\); accessibility to an embedded observer is relative to \(H\) and its causal past (§4). Different choices of \(H\) correspond to different actual histories and generally different observers.

### 3.4 What arbitrary order cannot encode

**Proposition 3.7 (every finite poset has a finite deterministic interface realization).** Let \(P=(E,\prec)\) be a finite strict partial order. There exists a finite acyclic causal interface system \(\mathcal N(P)\), with one local event for each element of \(E\), whose causal order is exactly \(\prec\).

*Proof sketch.* For each \(e\in E\), give a local event with one input port for every lower cover \(x\lessdot e\) and one output port for every upper cover \(e\lessdot y\). Its rule is: when a fixed token is present on every input port, emit a fixed token on every output port (source events have no inputs and emit on all outputs; sinks have no outputs). Connect each output port of \(x\) associated with the cover \(x\lessdot e\) to the corresponding input port of \(e\). The event graph is acyclic because every channel follows a cover relation in \(P\). The transitive closure of the cover graph of a finite poset is the poset itself: every \(x\prec y\) is joined by a saturated finite chain of covers. Hence \(\prec_{\mathcal N(P)}=\prec\). All interfaces are finite because \(P\) is finite. ∎

**Corollary 3.8 (order alone is computationally underdetermined).** No property of the poset \((E,\prec)\) alone—finite/infinite, locally finite, past-finite, bounded valency, connected or not—can distinguish a “computational” fabric from an arbitrary causal order, if arbitrary one-off local rules are allowed. Additional structure (local rule uniformity/finite description, interface sharing, compositionality, coherence semantics, or generativity conditions) is doing the work.

This is not a new observation at the level of bare causal realizability: Nielsen–Plotkin–Winskel identify an **elementary event structure** with a partial order \(S=(E,\le)\) and prove that causal nets and elementary event structures correspond up to a canonical construction (NPW 1981, pp. 88–89, Theorems 1–2). Their own diagnosis is that causal nets/elementary event structures lack the “important notion of conflict, branching or non-determinism” and therefore add a conflict relation (pp. 96–101). Our port construction merely adds finite input/output interfaces and functional local rules; it shows that even with finite interfaces and deterministic rules, every finite poset is a one-off acyclic computation. The non-trivial question is therefore not “which posets are computations?” but “which fabrics support coherent, extended, generative computation under finite local description and interface composition?”

**Proposition 3.9 (conflict is not the downset family of a global poset).** Let \(\mathcal E\) be a prime event structure with two minimal events \(a,b\) such that \(a\#b\) and no other events. Its configurations are \(\varnothing,\{a\},\{b\}\); \(\{a,b\}\) is not a configuration. There is no partial order \(P\) on \(\{a,b\}\) whose family of downsets is exactly these configurations. Indeed, the family of downsets of any poset is closed under arbitrary union and intersection. The downset family of the antichain on \(\{a,b\}\) is \(\{\varnothing,\{a\},\{b\},\{a,b\}\}\), which includes the spurious history \(\{a,b\}\).

More generally, if a family of histories is to be exactly the family of all downsets of one global causal poset, it must be a complete distributive sublattice of \(\mathcal P(E)\) closed under union and intersection; branching conflict families fail this. A global event poset may contain both conflicting events as incomparable elements, but then it loses the information that they cannot co-occur; the admitted family \(\mathcal C\) must be specified separately.

**Proposition 3.10 (disjunctive causation need not have a global causal partial order).** Consider the stable event structure with events \(\{0,1,2\}\), consistency predicate generated by the pairs \(\{0,1\},\{0,2\},\{1,2\}\) (so the triple \(\{0,1,2\}\) is inconsistent), and enablings
\[
\varnothing\vdash 0,\quad \varnothing\vdash 1,\quad \{0\}\vdash 2,\quad \{1\}\vdash 2.
\]
Its configurations include \(\{0,2\}\) and \(\{1,2\}\), and all subsets of these. In configuration \(\{0,2\}\), the local causal order has \(0<2\); in \(\{1,2\}\), it has \(1<2\). As Winskel observes (Example 1.2.2, p. 331; Example 1.2.7, p. 333), these local orders cannot be restrictions of one global partial order on \(\{0,1,2\}\). Indeed, if a global poset had \(0<2\), then \(\{1,2\}\) would not be left-closed; if it had \(1<2\), then \(\{0,2\}\) would not be left-closed; if it had neither, then \(\{2\}\) would be a downset, hence a configuration, contrary to construction. ∎

This is a genuine limit of prime event structures too: prime event structures give each event a unique fixed causal past (conjunctive causation) and cannot express “2 is enabled by 0 or by 1” without a general/stable event structure or a configuration family. It shows that choosing a poset of events as primitive already excludes computationally natural disjunctive dependencies.

**Proposition 3.11 (order twins and the non-identifiability of events).** Call \(x\ne y\) **causal twins** if \(x\parallel y\) and for every \(z\notin\{x,y\}\),
\[
z\prec x\iff z\prec y,\qquad x\prec z\iff y\prec z.
\]
Then the transposition \((x\,y)\) is an automorphism of the poset; no order-theoretic statement distinguishes \(x\) from \(y\), and the induced order on \(E/\sim\) identifies them. For example, in the three-element poset \(x\prec z\), \(y\prec z\) with \(x\parallel y\), the events \(x,y\) are twins. An observer at either event has the same causal past (possibly empty); the difference is supplied by labels, interfaces, or an external identity, not by causal order.

This also shows a subtlety in representing fanout: from a poset one cannot tell whether two incomparable successors are duplicate copies of one signal, two independent events, or two events sharing a resource, since those distinctions involve interfaces/values or conflict relations not present in \(\prec\). If the fabric is to have intrinsic event identity, either twins must be excluded by an extra principle (past/future distinguishability, §4) or identity must be taken as supplied by the event structure’s labels/interfaces.

**Trace and asynchronous-automaton control.** Trace theory makes a related point from the opposite direction: a concurrent run is represented by a trace, an equivalence class of sequential words under swapping adjacent actions from an explicit symmetric irreflexive independence relation \(I\) (Mazurkiewicz 1987; Zielonka 1987, §2, pp. 100–103). A trace determines a canonical labelled partial order of occurrences, and a word represents the trace exactly when its total order extends that partial order (Zielonka 1987, Proposition 2.3 and Corollary 2.4, p. 102). The independence relation is part of the model; it is not read off from a single raw sequential order. Finite asynchronous automata consist of finitely many processes with finite local states; an action \(a\) has a domain \(\mathrm{Dom}(a)\) of processes that execute it synchronously, and actions with disjoint domains are independent (Zielonka 1987, §4, pp. 107–109). Zielonka’s Theorems 4.4–4.5 (p. 111) show that a trace language is recognizable by a finite asynchronous automaton iff it is recognizable by a finite automaton (i.e. regular). Thus the concurrency/local-process structure is realizable by finite local state, but only relative to an explicit independence relation and a process decomposition. Again, a bare partial order of one execution is not enough to determine the computational distinction between commuting independence and merely accidental incomparability.

### 3.5 Candidate criteria separating meaningful from arbitrary fabrics

No single order-theoretic predicate is sufficient (Corollary 3.8). The following is a layered list of conditions that are natural necessary candidates for a computationally meaningful causal fabric. They are stated as filters, not as a completed characterization.

**Order-level filters (necessary if events are to be locally finite occurrences):**
- (O1) strict partial order / acyclicity;
- (O2) interval finiteness (or at least finite causes/past-finiteness for the coding of finite local resources; see §2.2 for why these differ);
- (O3) finite link degree (bounded valency) only if event interfaces are finite and no broadcast primitive is allowed.

**Semantic filters (not order-theoretic):**
- (S1) **event realization**: every event belongs to some admissible/secure configuration; otherwise the “fabric” contains dead symbols;
- (S2) **coherence**: rooted, downward-closed history family; compatible finite subhistories have a common extension; directed unions of compatible histories are histories (securing/coherence conditions from event-structure theory; Winskel 1987, Theorems 1.1.9/1.1.13; van Glabbeek–Plotkin 2009, Cor. 14–17);
- (S3) **finite local justification**: every event is secured by finitely many enabling events; no event requires the whole of an infinite past as a premise (this excludes the limit-event \(\omega+1\) pattern as a single event and matches Winskel’s securing condition; it is stronger than local finiteness);
- (S4) **interface semantics**: causal edges should be realized by finite interfaces/channels and local rules; the rule types should be given by a finite description or finite family, independent of an externally supplied global index;
- (S5) **compositionality**: the fabric should be generated from local systems by parallel composition, gluing/synchronization, hiding, and unfolding; arbitrary global dependency edges that cannot be factored through local interfaces are not computational in this sense.

**Generation/generativity filters (tentative; see §3.6):**
- (G1) unbounded causal extension/depth (no finite upper bound on chain lengths in configurations);
- (G2) genuine branching/choice (some configuration has incompatible one-event extensions) and/or concurrency;
- (G3) interaction/reconvergence (incomparable events with common past/future; a diamond or stronger motif), so that branches can meet and compose rather than only split;
- (G4) unbounded generation of new causal structure, not merely repetition of a fixed clock or unlimited addition of isolated events.

These filters capture real requirements, but the conjunction is not claimed sufficient: a disjoint union of a chain, a conflicting pair, and a finite diamond can satisfy a naive reading of many of them while lacking any coherent extended organization. This is precisely why generativity needs its own analysis.

### 3.6 Generativity: tentative definitions and why they are not enough

A purely order-theoretic definition of generativity is not obtained in this note; the following candidate notions and their failures are recorded so later work can sharpen them.

**Definition 3.12 (candidate progressiveness notions).** Let \(\mathcal C\) be a rooted, downward-closed family of finite configurations of an event structure.
- **Weakly progressive**: every finite \(C\in\mathcal C\) is properly contained in some \(C'\in\mathcal C\); equivalently no finite configuration is maximal.
- **Unbounded causal depth**: for every \(n\in\mathbb N\), some \(C\in\mathcal C\) contains a chain of \(n\) events.
- **Branching**: there are \(C\in\mathcal C\) and distinct events \(e,f\notin C\) such that \(C\cup\{e\}\in\mathcal C\) and \(C\cup\{f\}\in\mathcal C\). It is a **conflicting choice** if no configuration contains both; it is **concurrent** if some configuration contains both.
- **Reconvergent**: there are incomparable events \(e,f\) with a common lower bound and a common upper bound in some configuration (a diamond-like pattern).

**Control counterexamples.**
1. **Infinite antichain** (event structure with all \(\varnothing\vdash e\), empty conflict): every finite set is a configuration, so weakly progressive and unbounded in cardinality, but has no causal depth \(>1\), no interaction, and every event has the same empty causal past. Endless addition of isolated events is not generativity in the intended sense.
2. **\(\mathbb N\) chain** (events \(0<1<2<\cdots\), secured by \(\varnothing\vdash0\) and \(\{n\}\vdash n+1\)): weakly progressive and unbounded causal depth, with a unique minimal causal past type at each depth; it is a ticking clock, not branching or reconvergent organization.
3. **Finite conflicting pair** (\(a\#b\), both minimal): branching (two incompatible one-event extensions) but finite and not extended.
4. **Full binary tree** (ancestry order): unbounded causal depth and branching (each node has two incomparable descendants; if the two children are treated as concurrently existing events, both occur; if modeled as alternatives, conflict is added in an event structure), but no reconvergence: sibling branches have no common upper bound. It is an abstract branching tree, not an interacting fabric.
5. **\(\mathbb N^2\) product order**: unbounded depth, branching, and reconvergence; finite pasts, finite intervals, bounded valency. It supports multiple interacting chains, but it is still uniform and clock-like rather than structurally generative in a strong sense.
6. **Disjoint union** of an \(\mathbb N\) chain, a conflicting pair, and a finite diamond: can satisfy weak progressiveness, branching, and reconvergence separately while having no global coherence or interaction between components. Connectedness/reconvergence must be required jointly.

**Conclusion of this subsection.** A non-vacuous definition of generativity must exclude both “endless isolated events” and “repetitive ticking” while admitting genuine unbounded construction of new causal structure. The candidate filters above are useful tests, not a final definition. A promising future route is to require unboundedly many non-isomorphic causal-neighborhood patterns (or event types) generated from finite local rules, together with coherence and causal connectedness; this is left as an open problem (§9). This is consistent with the direction document’s warning against single scalars that reward static or endlessly noisy behavior.

---

## 4. Event existence, observer accessibility, and no independent time

### 4.1 Actual events, possible events, and observer views

Let \(H\) be an actual history (a maximal configuration of a possibility fabric) and let \((E,\mathcal C)\) be the ambient fabric. For an observer chain \(O\subseteq H\) (a nonempty chain; a maximal chain is a worldline-like sequential observer), define its accessible past and future by
\[
A^-(O)=\bigcup_{o\in O}J^-(o),\qquad A^+(O)=\bigcup_{o\in O}J^+(o).
\]
Events in \(A^-(O)\) can in principle influence some event of \(O\); events in \(A^+(O)\) can in principle be influenced by some event of \(O\). Events in \(H\setminus(A^-(O)\cup A^+(O))\) are causally unrelated to \(O\): they exist in the actual fabric but are neither causes nor effects of the observer’s chain. Events in \(E\setminus H\) are possible but not actual in this history.

This gives a precise three-way distinction:
\[
\text{possible event in }E
\;\supseteq\;
\text{actual event in }H
\;\supseteq\;
\text{event accessible to }O\text{ via causal past}.
\]
Even an actual event in \(H\) need not be accessible to a given observer. Nothing in the definition deletes an inaccessible event from \(H\); the downset structure of \(H\) guarantees that all predecessors of actual events remain recorded.

**Definition 4.1 (observer view and order twins).** The **unlabelled past view** of an event \(x\) is the isomorphism class of the induced poset on \(P^-(x)\) (or \(J^-(x)\)). If interface/rule labels are present, the view includes them. Two events \(x,y\) are **past twins** if \(P^-(x)=P^-(y)\) (exclusive pasts), and **future twins** if \(P^+(x)=P^+(y)\); they are causal twins if both hold and \(x\parallel y\).

**Proposition 4.2 (indistinguishability of twins).**
1. Past twins have identical unlabelled past views.
2. If \(x,y\) are causal twins, transposition \((x\,y)\) is an automorphism of the whole causal order; no order-invariant property distinguishes them.
3. An observer at an event with a given past view cannot distinguish, by causal order alone, an actual event from another event with the same view; distinguishing them requires labels/interfaces or an extra identity assumption.

*Proof.* Immediate from the definitions; for (2), the comparabilities of \(x\) and \(y\) to every other event are identical, and they are incomparable to each other, so transposition preserves \(\prec\) and its converse. ∎

**Past/future distinguishability as an extra axiom.** In continuum causal-order reconstruction, future distinguishability is \(I^+(p)=I^+(q)\Rightarrow p=q\) and past distinguishability is \(I^-(p)=I^-(q)\Rightarrow p=q\) (Surya 2019, p. 9; Malament 2006, p. 44). The poset analogues are exactly the absence of future/past twins. They are not consequences of the causal-set axioms: a nonempty antichain fails both, and the twin example above fails past distinctness. Even adding past/future distinguishability would still not rule out all non-manifold-like posets; it merely makes the event-to-past map injective.

### 4.2 Historical preservation is not reversibility

The downset convention records all predecessors of events in \(H\), so causal history is monotone in the sense that no past event is deleted when later events are added. This is **history retention**, not reversibility or conservation of information. Local rules can be many-to-one: for example, a deterministic event with inputs \(x,y\) and one Boolean output \(x\land y\) preserves the events \(x,y\) in the past but the output alone does not determine them. Recoverability of inputs, injectivity, reversibility, and conservation each require additional properties of the local relations or of the global dynamics (e.g. injective output maps, sufficient output ports, or reversible/permutative gates). An observer may lose access to information because events are outside \(A^-(O)\) or because a local rule erases it; neither phenomenon removes events from \(H\). This distinction is required by the program charter and is not built into the order alone.

### 4.3 No independent time, again

For observers, a chain \(O\) gives a local sequence of events; its combinatorial length is an intrinsic feature of that chain. It does not give a global clock, a simultaneity relation between different chains, or a rate of time. Proposition 2.2 shows that a global total order extending \(\prec\) is a choice among linear extensions; Lamport (1978, pp. 559–561) makes the same point operationally: the happened-before relation is invariant, while total logical clock orderings are arbitrary extensions; “there is no way to decide” which space-time diagram is better without introducing physical time. Rideout–Sorkin (2000, p. 024002-2) treat growth labels as fictitious external time/gauge, and Surya (2019, p. 11) records that causal order replaces coordinate time. In a causal-set approximation, order-plus-number adds a statistical volume element and invites a proper-time interpretation (Surya 2019, pp. 11–12, 31–33), but that is additional structure/correspondence, not a consequence of the partial order alone. There is therefore no independent global present in the minimal framework; worlds are partial orders with families of embedded observer chains, not configurations evolving along a supplied timeline.

---

## 5. Global spacetime compatibility: what the order level says and does not say

The central question has a converse part: given local computational relationships, what global spacetime structures are compatible with them? At the order level, the answer has three tiers.

### 5.1 Order-level compatibility is broad and weak

**Proposition 5.1 (past-finite computations are causal sets).** Let \(P=(E,\prec)\) be a past-finite strict partial order (equivalently, an event structure's causal order with finite causes). Then \(P\) is locally finite and hence satisfies the causal-set axioms (acyclicity, transitivity, local finiteness).

*Proof.* For \(x\preceq y\), \([x,y]\subseteq J^-(y)\), which is finite by past-finiteness. The other axioms are the partial-order axioms. ∎

Thus every past-finite historical record of an interface computation is a finite or infinite causal set in the kinematic sense. Conversely, the causal-set axioms do not force past-finiteness: \(\mathbb Z\) is a causal set but not past-finite, and \(\mathbb N\cup\{\infty\}\) fails local finiteness; the infinite antichain is a causal set with no causal propagation at all. A causal set therefore need not be what §3 would call computationally meaningful, and a computationally meaningful past-finite history is automatically a causal set. Compatibility at the order level is consequently very permissive.

**Embedding formulation.** If a global causal order \(G=(M,\prec_G)\) is to host a local history \(P=(E,\prec)\), a minimal requirement is an order-preserving injection \(\varphi:E\to M\): \(x\prec y\Rightarrow\varphi(x)\prec_G\varphi(y)\) (or an order-embedding if causal order must also reflect incomparability). For continuous spacetimes, one would require \(\varphi\) to be causal/chronological and channels to be realized by causal curves, but that already imports manifold and metric assumptions. At the pure poset level, one can always add causally isolated events, linear extensions, or extra predecessors/followers to embed a finite local history; there is no uniqueness of the global completion. The inverse problem “which global fabrics realize this local computational pattern?” therefore has many answers; no canonical spacetime is selected by local order data alone.

### 5.2 Continuum causal order: Malament/HKMM and its hypotheses

A key external result about the richness of causal order in continuum spacetimes must be stated with its hypotheses, not imported as a general theorem about posets.

**External Theorem 5.2 (Hawking–King–McCarthy–Malament, HKMM).** If a chronological bijection exists between two \(d\)-dimensional spacetimes which are both future and past distinguishing, then the spacetimes are conformally isometric when \(d>2\). (Malament 1977; summarized in Surya 2019, Theorem 1, p. 9. The four-dimensional causal-isomorphism version is Proposition 15 in Malament’s survey, 2006, p. 45, with proof cited to Malament 1977.) It was shown by Levichev (1987) that a causal bijection implies a chronological bijection, so “causal” can replace “chronological” (Surya 2019, p. 9).

What this does and does not say:
- Under strong regularity assumptions (manifold, dimension \(>2\), future and past distinguishability), the causal partial order determines the conformal geometry—not the full metric. A positive conformal factor (the local volume element) is not determined by the order; causal-set theory supplements the order with cardinality/statistical correspondence to volume (Surya 2019, pp. 11–12).
- Without the regularity assumptions the causal order can be nearly uninformative. Malament’s survey notes that for causally degenerate spacetimes (e.g. Gödel spacetime) any bijection is a causal isomorphism and underlying topologies can differ; positivity requires future/past distinguishing (Malament 2006, pp. 44–45).
- The theorem is about continuous spacetimes, not discrete causal sets. A locally finite poset may be an antichain or have twins; it is not a manifold causal order. No analogous reconstruction theorem is proved here for our discrete fabrics; interval counts and chain lengths are statistical order invariants that may approximate continuum quantities only under additional embedding/correspondence assumptions (Surya 2019, §4).

Thus local computational relationships at the poset level do not determine dimension, topology, metric, or conformal structure. Even in the continuum, the order alone yields conformal structure only under strong distinguishing/regularity hypotheses; in the discrete setting, that question remains the separate geometric-reconstruction program.

### 5.3 Discrete Lorentz invariance and the finite-valency obstruction

The Bombelli–Henson–Sorkin theorem is a precise boundary result for any attempt to import a finite-interface graph directly into a Lorentz-invariant discrete spacetime.

**External Theorem 5.3 (Bombelli–Henson–Sorkin).** Let \(\Omega\) be the space of locally finite point subsets (“sprinklings”) of \(n\)-dimensional Minkowski space under a Poisson process, and let \(H\) be the hyperboloid of unit future-timelike vectors at a fixed origin. For \(n>1\), there exists no measurable equivariant map \(D:\Omega\to H\) satisfying \(D\circ\Lambda=\Lambda\circ D\) for every Lorentz transformation \(\Lambda\) in the connected Lorentz group. Consequently, there is no way to associate a finite-valency graph to a sprinkling of Minkowski space consistently with Lorentz invariance. (Bombelli–Henson–Sorkin 2006, Theorem 1, pp. 4–5; journal version 2009; the finite-valency corollary is stated on pp. 3 and 5.)

The proof is a measure-theoretic non-compactness argument: an equivariant measurable direction map would push the Lorentz-invariant Poisson measure to a Lorentz-invariant probability measure on the non-compact hyperboloid, which is impossible (pp. 4–5). The result is about measurable equivariant constructions from Poisson sprinklings, not about every conceivable discrete fabric; but it rules out the most direct way of putting a bounded-degree local computational interface graph on a Lorentz-invariant sprinkling. Surya’s review emphasizes the resulting “characteristic non-locality” of causal-set discreteness (Surya 2019, abstract and §3.2, pp. 21–23): discrete Lorentz-invariant order structure cannot simultaneously be a finite-valency nearest-neighbour graph in a preferred frame. A finite-interface computational model of the kind in §3 therefore faces a real open tension if it is to be a local structure intrinsic to a Lorentz-invariant causal set; this is not resolved here.

### 5.4 Most causal sets are not manifold-like

Surya (2019, p. 3) notes that not all causal sets have a continuum approximation—indeed most do not. The Kleitman–Rothschild posets dominate finite posets asymptotically and are highly non-manifold-like with only a few “moments of time”; causal-set dynamics is partly designed to suppress them (Surya 2019, p. 4 and §6). Therefore the causal-set axioms plus local finiteness are far from sufficient to select a Lorentzian geometry. Our order-level compatibility statement (Proposition 5.1) is therefore a permissive kinematic statement, not a derivation of physical spacetime from computation. Any stronger claim—e.g. that sustained generative computation forces a particular dimension, locality structure, or conformal geometry—would require additional axioms and a separate inverse-geometry analysis.

---

## 6. Counterexample catalogue: what each example refutes

The examples used above are collected here for independent review. Each is finite or a simple infinite order; all are exact.

1. **Infinite antichain.** Locally finite, past- and future-finite, valency 0, causal-set valid; refutes “causal-set axioms imply computational content,” “local finiteness implies causal propagation,” and “weak progressiveness implies organization.” It is weakly progressive in the sense of Definition 3.12 if all finite subsets are configurations, yet has no causal influence and all pasts are empty.
2. **\(\mathbb N\) chain.** Locally finite, past-finite, bounded valency 2, unbounded depth; refutes “computation requires branching or spatial extension” (a sequential history can be a computation) and warns that unbounded causal depth alone does not separate a ticking clock from generative organization.
3. **\(\mathbb Z\) chain.** Locally finite, bounded valency 2, neither past- nor future-finite; refutes “local finiteness implies finite causes”; it also shows that a bi-infinite linear history is not past-finite and therefore not secured by finite causes in the event-structure sense.
4. **\(\mathbb N\cup\{\infty\}\) with \(n\prec\infty\).** Bounded valency (at most two links), not locally finite, not past-finite at \(\infty\); refutes “bounded valency implies local finiteness” and exhibits a limit event that requires an infinite causal past while having no immediate predecessor. This is excluded by finite causes/securing but not by causal-set local finiteness alone.
5. **Star \(r\prec a_n\) for all \(n\).** Locally finite and past-finite, unbounded valency at \(r\); refutes “local finiteness/past-finiteness implies finite interface or bounded fanout.” It models an event with infinitely many simultaneous outputs if taken literally; under finite-interface discipline it must be replaced by a broadcast primitive or hidden relay events.
6. **Full binary tree (ancestry order).** Locally finite, past-finite, bounded valency, unbounded depth, branching but no merging; refutes “branching plus unbounded depth gives interacting organization.” Sibling branches never reconverge, so there is no common future in which their results are composed.
7. **\(\mathbb N^2\) product order.** Locally finite, past-finite, bounded valency 4, unbounded depth, branching and reconvergence; shows that finite local interval structure can support a grid of concurrent interacting histories. It is still a uniform lattice-like fabric, so local finiteness plus concurrency does not by itself imply non-trivial generativity or a unique geometry.
8. **Conflicting pair \(a\#b\).** Its history family is not the downset family of any global poset (Proposition 3.9); refutes “a global causal poset with all downsets as histories captures choice/conflict.”
9. **Disjunctive “parallel switch” event structure.** Configurations \(\{0,2\}\) and \(\{1,2\}\) have incompatible local causal orders \(0<2\) and \(1<2\); refutes “branching/disjunctive causation is always represented by one global partial order” (Winskel 1987, Examples 1.2.2 and 1.2.7).
10. **Order twins \(x\prec z\), \(y\prec z\), \(x\parallel y\).** Transposition \(x\leftrightarrow y\) is an automorphism; refutes “causal order alone identifies events or their interfaces” (Proposition 3.11).
11. **Same finite poset, different local rules.** Every finite poset has a deterministic finite-interface realization with bespoke rules (Proposition 3.7); also two different interface rules can have the same poset and different output valuations. Refutes “the order alone determines the computation,” and motivates finite rule descriptions/uniformity and interface semantics.
12. **Finite conflicting pair vs infinite chain vs disjoint union.** These show why no single order-theoretic scalar can serve as a generativity measure: each captures one aspect while failing others (§3.6), and disjoint unions combine aspects without coherence.
13. **Bombelli–Henson–Sorkin obstruction.** Any attempt to associate a finite-valency graph to a Poisson sprinkling of Minkowski space in a Lorentz-equivariant measurable way fails (Theorem 5.3). Refutes “bounded local interface degree is automatically compatible with Lorentz-invariant discrete spacetime”; it is a statistical-symmetry boundary, not a statement that every bounded-valency abstract computation is physically impossible.

---

## 7. Literature and prior-art check

The following sources were read in full or in the relevant primary passages; theorem/page references are given from the extracted text. Search results used only as leads were followed to primary PDFs where possible.

### 7.1 Causal sets and continuum causal order

- **Bombelli, L., Lee, J.-H., Meyer, D., and Sorkin, R. D. (1987).** “Space-time as a causal set.” *Physical Review Letters* **59**, 521–524. DOI: 10.1103/PhysRevLett.59.521. Origin of the causal-set proposal; causal set as locally finite poset. (Discussed and cited in Surya 2019, pp. 2, 11–13.)
- **Surya, S. (2019).** “The causal set approach to quantum gravity.” *Living Reviews in Relativity* **22**, 1. DOI: 10.1007/s41114-019-0023-1; arXiv:1903.11544v2, https://arxiv.org/abs/1903.11544. Read PDF §2–§4. Exact support: HKMM theorem statement (Theorem 1, p. 9); causal set definition—acyclic, transitive, locally finite—and order interval (pp. 11–12); causal order replaces coordinate time (p. 11); “most” causal sets not manifold-like (p. 3); sample space of past-finite causal sets for sequential growth (p. 52); valency/order-invariant definitions (Appendix A, pp. 71–72); discreteness without Lorentz breaking and BHS theorem summary (§3.2, pp. 21–23).
- **Malament, D. B. (1977).** “The class of continuous timelike curves determines the topology of spacetime.” *Journal of Mathematical Physics* **18**(7), 1399–1404. DOI: 10.1063/1.523436. The article itself was not available in machine-readable full text in this session; its theorem is cited here from Malament’s own later survey and Surya’s review (below). No claim is made beyond those restatements.
- **Malament, D. B. (2006).** “Classical Relativity Theory.” In *Handbook of the Philosophy of Science, Volume 2: Philosophy of Physics* (Elsevier), pp. 1–47. Author PDF: https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf. Read full. Proposition 15, p. 45 states the causal-isomorphism version of HKMM with past/future distinguishing hypotheses and proof citation to Malament 1977; pp. 44–45 discuss causal degeneracy and distinguishability; p. 45 notes a counterexample in Malament 1977 shows failure if only one distinguishing condition is kept.
- **Bombelli, L., Henson, J., and Sorkin, R. D. (2006/2009).** “Discreteness without symmetry breaking: a theorem.” arXiv:gr-qc/0605006v1 (1 May 2006), https://arxiv.org/abs/gr-qc/0605006; published *Modern Physics Letters A* **24**, 2579–2587 (2009). Read full PDF. Theorem 1 and proof pp. 4–5; finite-valency graph corollary stated pp. 3 and 5; scope is Poisson sprinklings of Minkowski \(M^n\), \(n>1\), and measurable Lorentz-equivariant maps.
- **Rideout, D. P. and Sorkin, R. D. (2000).** “Classical sequential growth dynamics for causal sets.” *Physical Review D* **61**, 024002 (published 13 December 1999). DOI: 10.1103/PhysRevD.61.024002; arXiv:gr-qc/9904062. Read PDF §I–II. Support for fictitious external growth time/gauge and natural labelling = linear extension (§I.A, p. 024002-2 and footnote 2); state model/Ising-spins discussion on pp. 024002-1–2 is not used here.

### 7.2 Event structures, concurrency, and configuration structures

- **Nielsen, M., Plotkin, G., and Winskel, G. (1981).** “Petri nets, event structures and domains, Part I.” *Theoretical Computer Science* **13**(1), 85–108. DOI: 10.1016/0304-3975(81)90112-2. PDF: https://www.cl.cam.ac.uk/~gw104/PetriNetsPart1.pdf. Read full. Elementary event structure = partial order (p. 88); causal nets and elementary event structures correspond (pp. 88–89, Theorems 1–2); event structures as triples \((E,\le,\#)\) with conflict relation (pp. 99–101); conflict-free left-closed configurations and the deficiency of no-conflict structures for branching/nondeterminism (pp. 96–101).
- **Winskel, G. (1987).** “Event structures.” In *Petri Nets: Applications and Relationships to Other Models of Concurrency*, W. Brauer, W. Reisig, G. Rozenberg (eds.), LNCS 255, Springer, pp. 325–392. DOI: 10.1007/3-540-17906-2_31. PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf. Read relevant sections. General event structure \((E,\mathrm{Con},\vdash)\): Definition 1.1.1 and configuration Definition 1.1.2, pp. 326–327; extension proposition 1.1.3, p. 327; configuration family characterization Theorems 1.1.9 and 1.1.13, pp. 328–329; stable event structures Definition 1.2.1, p. 331, parallel-switch example 1.2.2 and local causal orders 1.2.5–1.2.7, pp. 331–333; occurrence nets Definition 3.3.1, pp. 368–369, unfolding Theorem 3.3.9, p. 371; prime event structures of [25] §3.4, pp. 377–380, coreflection Theorem 3.4.11; stable function space §4 (not used here).
- **van Glabbeek, R. J. and Plotkin, G. D. (2009).** “Configuration structures, event structures and Petri nets.” *Theoretical Computer Science* **410**(41), 4111–4159. DOI: 10.1016/j.tcs.2009.06.014; arXiv:0912.4023v1, https://arxiv.org/abs/0912.4023. Read PDF relevant sections. Configuration structure Definition 1.1, p. 2; event structure Definition 1.3, left-closed configurations Definition 1.4, pure event structures Definition 1.5, Theorem 2 on representation, pp. 3–4; examples of ternary conflict, resolvable conflict, asymmetric conflict (Examples 1–3, pp. 3–4); stable event structures §4.4; prime event structures of [34] and [25] §4.5–4.6; characterizations in Corollaries 14–17 (pp. 35–36), Corollary 19 and Corollary 21 (p. 40); finite causes and securing discussions in §5.3–§5.4. Note: the paper’s “prime event structures of [35]” add finite causes; [25] does not (as stated in §4.6).
- **Lamport, L. (1978).** “Time, clocks, and the ordering of events in a distributed system.” *Communications of the ACM* **21**(7), 558–565. DOI: 10.1145/359545.359563. PDF: https://lamport.org/pubs/time-clocks.pdf. Read full. Definition of happened-before as smallest relation closed under process order, message send→receive, and transitivity (p. 559); irreflexive partial order; concurrent events incomparable; logical clocks and arbitrary total extension (pp. 560–561); statement that only the partial ordering is uniquely determined (p. 561).
- **Mazurkiewicz, A. (1987).** “Trace theory.” In *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, pp. 279–324. DOI: 10.1007/3-540-17906-2_30. Bibliographic reference used for the trace-theory tradition; the trace definitions used here are taken from Zielonka (1987), §2, which attributes the origin of traces as a concurrency tool to Mazurkiewicz 1977.
- **Zielonka, W. (1987).** “Notes on finite asynchronous automata.” *RAIRO Informatique Théorique et Applications* **21**(2), 99–135. PDF: https://www.numdam.org/item/ITA_1987__21_2_99_0.pdf. Read full. Concurrent alphabet and independence relation, traces, canonical partial order, and extension characterization: §2, pp. 100–103 (Propositions 2.1–2.3, Corollary 2.4); finite asynchronous automaton definition (finite processes, finite local states, domains of actions, independence iff disjoint process domains): §4, pp. 107–109; Theorem 4.4 and Theorem 4.5 (recognizable trace languages = regular trace languages): p. 111.
- **Szpilrajn, E. (1930).** “Sur l’extension de l’ordre partiel.” *Fundamenta Mathematicae* **16**, 386–389. DOI: 10.4064/fm-16-1-386-389. Standard order-extension theorem; the finite case used in Proposition 2.2 is proved directly in the text. The scanned PDF was not text-extractable in this session; only the standard statement is invoked.

### 7.3 Prior-art assessment and scope of any novelty

- The identification of an order-only fabric with an **elementary event structure**, and the realization of elementary event structures by causal nets, is in Nielsen–Plotkin–Winskel (1981, pp. 88–89). Our port construction in Proposition 3.7 is a straightforward finite-interface/deterministic variant; it is not claimed as a new theorem about poset representability.
- The representation and equivalence of event structures, configuration structures, and (safe/pure) Petri nets is the subject of Winskel (1987) and van Glabbeek–Plotkin (2009). We use their characterization rather than inventing one.
- The failure of a single global partial order to represent conflict and disjunctive causation is already illustrated by Winskel (1987, Example 1.2.2 and §1.2.7) and by the general/prime event-structure distinction.
- The causal-set definitions, HKMM theorem, BHS theorem, Lamport partial order, Zielonka automata, and Rideout–Sorkin gauge discussion are all prior art.
- In the sources surveyed, causal-set theory and concurrency/event-structure theory use partial orders for different purposes; we found no standard theorem identifying a causal set with an event structure or configuration structure. We therefore present the comparison as conceptual/structural, not as a claim of an existing equivalence.
- The only potentially novel elements of this note are: the explicit synthesis of the order-locality hierarchy for the computational-fabric question; the finite-interface presentation in §3.1 and lemma 3.2; the counterexample-catalogue organization; the two-level actual/possibility interpretation of the program’s “event remains in the fabric”; and the boundary conclusions in §5. These are modest organizational/definitional contributions and should be checked against specialized literature in process algebra/categorical concurrency before any novelty claim is made.

---

## 8. Assumptions, limitations, and what this report does not show

1. **Events are atomic occurrences.** No assumption is made that events have spatial extension, duration, or a point location; no manifold, metric, topology, dimension, lattice, or global clock is assumed. The report is order-theoretic and occasionally interface-theoretic.
2. **No physical time.** Linear extensions, order-preserving maps to a chain, and observer tick counts are presentations or local measures, not an independent time coordinate. The report makes no claim about relativistic proper time except to note where additional structure is required.
3. **Infinite fabrics are real.** The examples include infinite posets; none of the negative results depends on assuming a finite universe. Locally finite and past-finite are distinguished precisely because they come apart for infinite fabrics.
4. **Finite causes is a modeling assumption.** The event-structure framework uses securing by finite enabling sets; this excludes \(\omega+1\)-style limit events. If infinite-premise events are permitted, additional limit rules would be needed; the report does not rule them out universally, only notes that finite local resources naturally exclude them.
5. **The port model is minimal, not general.** Point-to-point channels, one event per occurrence, and acyclicity exclude broadcast, shared memory, higher-order/hyperedge interfaces, dynamic creation of events, and cyclic dependencies. The report flags these omissions; Petri nets/Petri-net unfoldings and event structures are more expressive. Gluing is proved only in a finite deterministic one-way case; general infinite/nondeterministic gluing and sheaf-style coherence are left open.
6. **Coherence is borrowed, not redefined.** The configuration-family conditions come from event-structure/configuration-structure theory; the report does not prove a new general gluing theorem for interface valuations. It uses the prior results as the best available formalization of “coherent histories.”
7. **Generativity is unresolved.** Section 3.6 deliberately shows that weak progressiveness, unbounded depth, branching, and reconvergence each admit degenerate controls; no final definition is claimed. The report does not show that any particular condition is necessary or sufficient for sustained generative computation.
8. **Observers are modeled only as chains and causal-past accessibility.** Internal memory, intervention, reference frames, operational clocks, and observer-dependent equivalence are not developed. The observer discussion is a boundary clarification, not a full account.
9. **Geometry is not derived.** HKMM requires continuous manifold, dimension, and distinguishing hypotheses; BHS concerns Poisson sprinklings; causal-set geometric reconstruction is statistical and open. No conclusion about emergent Lorentzian geometry, curvature, quantum gravity, or physical dimension is drawn from computational constraints. No analogy is presented as physical curvature or quantum structure.
10. **Literature check limitations.** The Malament (1977) article itself was not available in full text; its statement was verified in Malament’s own later survey and Surya’s review. Szpilrajn’s scanned paper was not text-extractable; only the standard theorem statement is used, with the finite case proved here. Some background works (BLMS 1987, Mazurkiewicz 1987) were relied on through primary review/primary citation rather than full-text reading. No claim of exhaustive literature coverage is made.
11. **No formalization/Lean and no experiments.** This wave is a conceptual/definitional report. No Lean files, numerical certificates, or computational experiments were produced; no theorem-count or certificate metric is offered as evidence.

---

## 9. Open directions

1. **Formal port event structures.** Combine the finite-interface systems of §3.1 with the event-structure/configuration-structure framework: define port event structures with labelled interfaces and local constraints; prove an equivalence with a natural class of labelled occurrence nets/safe Petri nets; characterize when the family of finite admissible histories satisfies Winskel/van Glabbeek–Plotkin closure axioms.
2. **Infinite and nondeterministic gluing.** Prove a general gluing/compactness theorem for compatible local histories (a sheaf or inverse-limit statement) under finite interface and finite-cause assumptions; determine whether coherence of a global valuation follows from local coherence in the presence of infinite components.
3. **Sharper locality hierarchy.** Determine which causal-set/event-structure conditions correspond under unfolding and aggregation (e.g. finite causes vs local finiteness vs finite valency vs finite conflict); classify finite-interface fabrics with finite description. Investigate whether a finite rule set plus bounded interfaces imposes nontrivial constraints on asymptotic causal geometry.
4. **A non-vacuous definition of generativity.** Find a structural invariant or theorem separating (i) antichains/isolated noise, (ii) ticking chains, (iii) branching trees without interaction, and (iv) genuinely generative unbounded fabrics. Candidate ingredients: unboundedly many non-isomorphic causal-neighborhood/interface types, reconvergence, coherence across alternatives, finite-rule construction of new structure. Test against the examples in §6 and against open-ended universal computation.
5. **Necessity of branching/merging or other motifs for sustained organization.** Prove or refute: every coherent extended generative fabric must contain unboundedly many diamonds/reconvergences, or branching, or no finite-height; or construct a counterexample (e.g. a sequential universal machine realized on a single chain) showing that “computational universality” does not force spatial branching. Distinguish “universal computation along one causal chain” from “extended interactive computation.”
6. **Observer theory.** Develop embedded observers (chains plus local memory and intervention), observational equivalence, and the exact role of past/future distinguishability and twins; connect to the program’s observer lane. Determine whether finite local records can reconstruct enough of the causal past to maintain a persistent identity without global coordinates.
7. **Inverse global completion problem.** Given a local computational event structure, characterize all causal orders/event structures that contain it or approximate it; determine whether any global constraints (dimension, connectivity, conformal structure) are forced, and construct multiple non-isomorphic completions to test non-identifiability.
8. **Lorentzian compatibility.** Study whether finite-interface computation can be formulated intrinsically in a Lorentz-invariant causal set given the BHS finite-valency obstruction and causal-set non-locality. Does a local event structure require selecting a finite causal neighborhood that breaks Lorentz symmetry, or can it be formulated via interval/causal-diamond invariants without a preferred frame? This is a key bridge to the geometry program.
9. **Limit events and ongoing computation.** Represent infinite ongoing computation without terminal limit events; characterize cofinal histories, compactness of configuration families, and the difference between “arbitrary finite extension” and “an actual infinite history” in event structures with finite causes.
10. **Trace/automaton comparison.** Relate interface-labelled event structures to trace monoids/asynchronous automata with explicit independence relations; identify which computational invariants survive event subdivision, aggregation, retiming, and local recoding (links to the representation-independence lane).
11. **Intrinsic geometry from order/interval structure.** Not attempted here; future work should ask which causal-set order invariants (interval cardinality, chain-length distributions, link structure) could support intrinsic notions of neighborhood, distance, dimension, or volume, and under what additional assumptions—if any—they become well-defined. Keep this separate from physical curvature claims.

---

## References

- Bombelli, L., Henson, J., and Sorkin, R. D. (2006). *Discreteness without symmetry breaking: a theorem.* arXiv:gr-qc/0605006v1, https://arxiv.org/abs/gr-qc/0605006. Journal version: *Modern Physics Letters A* **24** (2009), 2579–2587.
- Bombelli, L., Lee, J.-H., Meyer, D., and Sorkin, R. D. (1987). *Space-time as a causal set.* *Physical Review Letters* **59**, 521–524. DOI: 10.1103/PhysRevLett.59.521.
- Lamport, L. (1978). *Time, clocks, and the ordering of events in a distributed system.* *Communications of the ACM* **21**(7), 558–565. DOI: 10.1145/359545.359563. PDF: https://lamport.org/pubs/time-clocks.pdf.
- Malament, D. B. (1977). *The class of continuous timelike curves determines the topology of spacetime.* *Journal of Mathematical Physics* **18**(7), 1399–1404. DOI: 10.1063/1.523436.
- Malament, D. B. (2006). *Classical Relativity Theory.* In *Handbook of the Philosophy of Science, Volume 2: Philosophy of Physics*, Elsevier, pp. 1–47. PDF: https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf.
- Mazurkiewicz, A. (1987). *Trace theory.* In W. Brauer, W. Reisig, G. Rozenberg (eds.), *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, pp. 279–324. DOI: 10.1007/3-540-17906-2_30.
- Nielsen, M., Plotkin, G., and Winskel, G. (1981). *Petri nets, event structures and domains, Part I.* *Theoretical Computer Science* **13**(1), 85–108. DOI: 10.1016/0304-3975(81)90112-2. PDF: https://www.cl.cam.ac.uk/~gw104/PetriNetsPart1.pdf.
- Rideout, D. P., and Sorkin, R. D. (2000). *Classical sequential growth dynamics for causal sets.* *Physical Review D* **61**, 024002. DOI: 10.1103/PhysRevD.61.024002. PDF copy: https://jamesowenweatherall.com/SCPPRG/RideoutSorkin1999PhysRevD_ClassSeqDynCausets.pdf.
- Surya, S. (2019). *The causal set approach to quantum gravity.* *Living Reviews in Relativity* **22**, 1. DOI: 10.1007/s41114-019-0023-1; arXiv:1903.11544v2, https://arxiv.org/abs/1903.11544.
- Szpilrajn, E. (1930). *Sur l’extension de l’ordre partiel.* *Fundamenta Mathematicae* **16**, 386–389. DOI: 10.4064/fm-16-1-386-389.
- van Glabbeek, R. J., and Plotkin, G. D. (2009). *Configuration structures, event structures and Petri nets.* *Theoretical Computer Science* **410**(41), 4111–4159. DOI: 10.1016/j.tcs.2009.06.014; arXiv:0912.4023v1, https://arxiv.org/abs/0912.4023.
- Winskel, G. (1987). *Event structures.* In W. Brauer, W. Reisig, G. Rozenberg (eds.), *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, pp. 325–392. DOI: 10.1007/3-540-17906-2_31. PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf.
- Zielonka, W. (1987). *Notes on finite asynchronous automata.* *RAIRO Informatique Théorique et Applications* **21**(2), 99–135. PDF: https://www.numdam.org/item/ITA_1987__21_2_99_0.pdf.
