# E2 — Event subdivision, aggregation, retiming, local recoding, and coarse-graining of causal fabrics

*Wave 1, Program E2. Scope: transformations of relational/poset/event structures, their invariants, equivalence criteria, and counterexamples. This report reads `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`; it does not use prior internal dialectic or round notes.*

## 0. Orientation

- **Question from `DIRECTION.md`.** What must a causal fabric have for coherent, extended, generative computation to exist? This note asks the representation-level part: which changes of atomicity, schedule, naming, and scale preserve computational spacetime, and which destroy causally or informationally relevant structure.
- **Assumptions and alternatives.** We take a causal fabric to be a labelled event structure with causality and conflict (prime event structure; a conflict-free fabric is a labelled poset/pomset). This is a declared specialization of Winskel's general event structures. Competing readings of "coarse-graining": (i) *quotient/aggregation* (merging events, as in concurrency theory), (ii) *thinning* (deleting events and inducing the order, as in causal-set theory), and (iii) *action refinement/subdivision* (replacing an event by a computation). We keep these distinct.
- **What counts as progress.** A conceptual advance here is a sharp classification of transformations by preserved invariants and by the observational semantics under which they are equivalences, plus counterexamples showing that "coarse-graining" is not semantically innocent. Theorem counts or single scalar summaries (event number, ordering fraction, homotopy type alone) are not progress indicators.
- **Unresolved.** We do not give a canonical notion of "same computational spacetime" independent of an observational interface; instead we show that the answer is a bundle of invariants indexed by the chosen semantics (isomorphism, modal theory, history-preserving behaviour, homotopy, timing/resources). This is a finding, not a defect to hide.

## 1. Causal fabrics and behavioural equivalences

### 1.1 Prime causal fabrics

Following van Glabbeek–Goltz (1989, p. 238) and Baldan–Raffaetà (2019, Def. 2.4), a **prime causal fabric** over an alphabet \(\Lambda\) is
\[
F=(E,\le,\#,\lambda),
\]
where \(E\) is a set of event occurrences, \(\le\) a partial order (causality) with finite causes \(\downarrow e=\{e':e'\le e\}\), \(\#\) an irreflexive symmetric conflict relation hereditary under causality (\(e\#e'\) and \(e'\le e''\Rightarrow e\#e''\)), and \(\lambda:E\to\Lambda\). Write \(e<e'\) for \(e\le e'\wedge e\ne e'\); write \(e\mathrel{\mathrm{co}}e'\) when neither is causally before the other and they are not in conflict. A **configuration** is a finite conflict-free left-closed subset \(C\subseteq E\). A **conflict-free fabric** is a labelled poset (a pomset when isomorphism classes are taken).

More generally Winskel (1987, Def. 1.1.1) takes \((E,\mathrm{Con},\vdash)\) with a consistency predicate and enabling relation; stable event structures add the stability axiom (Def. 1.2.1), and prime event structures (Def. 1.3.4) are the special case where consistency is induced by conflict and causality is a global partial order. We work below with prime fabrics; flow/asymmetric/bundle variants are outside the scope of the stated results.

### 1.2 Levels of equivalence

The literature supplies several inequivalent notions:

1. **Event isomorphism:** a label-preserving bijection preserving \(\le\) and \(\#\) (van Glabbeek–Goltz 1989, p. 239).
2. **Pomset-trace equivalence:** equality of sets of partial-order executions (pomsets) of configurations (ibid., §4).
3. **Interleaving trace/bisimulation:** equality of sequential traces or ordinary LTS bisimulation (ibid., §1). These ignore causality and conflict.
4. **Theoretical history-preserving bisimulation (hp/weak hp):** bisimulation retaining isomorphism of configurations; **hereditary history-preserving (hhp-)bisimulation:** additionally downward closure (ibid., Def. on p. 245; Baldan–Raffaetà 2019, Def. 2.9).
5. **Causal-modal equivalence:** equality of basic modal formulas with future/past modalities (and labels) at events; preserved by bounded morphisms (Goranko–Otto, Def. 15 / Cor. 16).

These levels matter because transformations can be equivalences at one level and not another.

## 2. Definitions of the transformations

### 2.1 Retiming

A **strict timing** (clock assignment) on \(F\) is \(\tau:E\to\mathbb{R}\) with \(e<e'\Rightarrow \tau(e)<\tau(e')\). Its **slices** are \(S_t=\tau^{-1}(t)\), each an antichain. A **linearization** is a total order \(L\) on \(E\) extending \(<\); a retiming may also mean replacing \(L\) by another linear extension (changing a global sequentialization).

- Retiming does not change \(E,\le,\#,\lambda\); equivalently it changes only the time coordinate, not the causal fabric.
- \(\tau,\tau'\) induce the same foliation (same partition into slices) iff \(\tau'=g\circ\tau\) for a strictly increasing bijection \(g\) on the used time values.
- Lamport (1978, pp. 559–561) proves the operational counterpart: the "happened-before" relation \(\to\) is a partial order; a clock system satisfies the Clock Condition \(a\to b\Rightarrow C(a)<C(b)\) iff it gives an order-respecting assignment; **any total order extending \(\to\)** is realizable by such clocks, and "only the partial ordering ... is uniquely determined by the system of events." Thus linearization choice is representation, not causal fact.

### 2.2 Local recoding

A **label recoding** is a map \(\rho:\Lambda\to\Lambda'\), giving \(\lambda'=\rho\circ\lambda\) while leaving \((E,\le,\#)\) unchanged. If \(\rho\) is bijective, this is a pure renaming (gauge) of local event types. If \(\rho\) is non-injective, it merges observable event types (lossy label coarse-graining). More generally, local state recoding replaces each component's state alphabet by another via a conjugacy; injective on reachable states with commuting transitions is a representation equivalence, while non-injective recoding is lumping and is behaviour-preserving only when the recoded distinctions are bisimulation-invisible.

### 2.3 Event subdivision / refinement

Let \(r\) assign to each label \(a\in\Lambda\) a finite non-empty conflict-free event structure \(r(a)=(E_a,\le_a,\lambda_a)\) (van Glabbeek–Goltz 1989, §2, p. 241). Define \(r(F)\) by
\[
E_{r(F)}=\{(e,s):e\in E,\ s\in E_{\lambda(e)}\},
\]
with
\[
(d,s)\le_{r(F)}(e,t)\iff d<e\ \text{ or }\ (d=e\wedge s\le_{E_{\lambda(e)}}t),
\]
\[
(d,s)\#_{r(F)}(e,t)\iff d\# e,
\qquad
\lambda_{r(F)}(e,s)=\lambda_{\lambda(e)}(s).
\]
This is again a prime event structure (finite causes are preserved by finiteness of each \(r(a)\); conflict heredity follows from heredity in \(F\)). The **macro projection** \(\pi_r:r(F)\to F\), \(\pi_r(e,s)=e\), collapses each copy to its macro-event.

Special cases:
- **Chain subdivision:** \(r(a)\) is a finite chain of length \(n_a\); this is the standard refinement of an atomic event into a sequential computation.
- **Bounded subdivision:** each \(r(a)\) has a greatest element (or dually a least element). This is the natural "event with a completion point" condition.
- **Unbounded subdivision:** \(r(a)\) is any finite conflict-free poset; admissible under the definition above but not homotopy-preserving in general.

Two facts from van Glabbeek–Goltz (Lemma, p. 241): (i) configurations of \(r(F)\) are exactly tuples consisting of a macro-configuration \(C\) of \(F\) and a configuration \(C_e\) of \(r(\lambda(e))\) for each \(e\in C\), with \(C_e\) complete when \(e\) is not maximal in \(C\); (ii) transitions in \(r(F)\) project to transitions in \(F\). Thus refinement preserves the **macro configuration skeleton**, while expanding internal histories.

### 2.4 Aggregation, quotients, and foldings

An **aggregation** is an equivalence relation \(\theta\) on \(E\), with classes thought of as macro-events. The **existential quotient preorder** is
\[
[x]\preceq_\theta [y]\iff \exists x'\theta x,\ y'\theta y:\ x'\le y'.
\]
It need not be antisymmetric or transitive as a relation on classes; taking transitive closure gives a preorder whose collapse is a poset (Williams 2024, Prop. 2.1). A poset quotient whose elements are the classes themselves requires extra conditions. Williams (2024, §2.1.1, §3) distinguishes several congruence notions; a central issue is exactly whether transitive closure is needed and what order structure is preserved. We use four maps of increasing behavioural strength:

1. **Order-preserving surjection** \(q:(E,\le)\to(M,\le_M)\): \(x\le y\Rightarrow q(x)\le_M q(y)\). It may collapse comparable or concurrent events and may add order between macro-events.
2. **Strong map** (Williams 2024, §2.1.1): order-preserving, and whenever \(q(x)\le_M q(y)\) there exist \(x'\in q^{-1}(q(x))\), \(y'\in q^{-1}(q(y))\) with \(x'\le y'\). This guarantees the quotient is surjective on relations (no target relation without a witness pair), but not that every member of a fiber participates in that relation.
3. **Bounded morphism (p-morphism)** for reflexive posets/frames: order-preserving and with **forth/back** lifting: if \(q(x)\le_M m\) then there is \(y\ge x\) with \(q(y)=m\) (and dually for predecessors). The standard modal fact is that bounded morphisms preserve truth of modal formulas at corresponding points (Goranko–Otto, Def. 15 / Cor. 16; proof by induction on formulas). Note that with reflexive \(\le\), a p-morphism can collapse a chain to a point; with strict \(<\) it cannot, because strict order would force a loop.
4. **Event-structure morphism and folding** (Baldan–Raffaetà 2019, Defs. 3.1, 3.3): a morphism \(f:E\to E'\) is label-preserving, maps every configuration \(C\) to a configuration \(f(C)\), and is injective on each \(C\). A **folding** is a morphism such that
\[
R_f=\{(C,f|_C,f(C)):C\in\mathrm{Conf}(E)\}
\]
is a hhp-bisimulation. Thus a folding is a behaviour-preserving quotient: it may merge events only if they never co-occur in a configuration. For prime event structures, Baldan–Raffaetà prove a characterisation (Theorem 4.2) and the equivalent conditions on a folding equivalence (Corollary 4.3): distinct merged events must have the same label, their causal pasts must have the same equivalence classes, they must be in conflict (\(x\#y\)), conflict must be uniform across fibers, and a consistency witness must exist for compatible sets. Every pes admits a uniquely determined minimal quotient (Theorem 4.4).

### 2.5 Causal-set thinning / coarse-graining by deletion

In causal-set theory, "coarse-graining" usually means **thinning**, not quotienting: choose \(S\subseteq E\) and give \(S\) the induced order \(x\prec_S y\iff x\prec_E y\) (Rideout–Sorkin 2001, §4; Surya 2019, §3.3). The standard probabilistic version keeps each element independently with probability \(q\); for a Poisson sprinkling into a spacetime \((M,g)\) this yields another Poisson sprinkling of density \(q\rho\) (Surya 2019, §3.3), and Rideout–Sorkin (§4) argue random selection is required by Lorentz invariance because no background lattice selects a canonical subset. This operation is not a quotient and not invertible; it preserves the inherited order among survivors but deletes causal intermediates and can change cardinality, height, dimension estimates, and homotopy.

## 3. Invariants and equivalence criteria

### 3.1 Subdivision

**Proposition 1 (elementary; finite fabrics).**
1. \(\pi_r\) is label- and conflict-respecting at the macro level: if \(d<e\) then every \((d,s)\) precedes every \((e,t)\); if \(d\#e\) then every copy of \(d\) conflicts with every copy of \(e\); if \(d\mathrel{\mathrm{co}}e\) then every copy of \(d\) is concurrent with every copy of \(e\).
2. **Chain subdivision preserves width.** Any antichain in \(r(F)\) contains at most one event from each chain fiber and projects to an antichain of \(F\); conversely an antichain of \(F\) lifts by choosing one element per occurring fiber. It changes event count and, in general, height, interval cardinalities, and the number of linear extensions. Example: the 2-element antichain \(\{e,x\}\) has 2 linear extensions; subdividing \(e\) into a 2-chain yields 3 linear extensions (\(e_1e_2x,e_1xe_2,xe_1e_2\)).
3. **Bounded subdivision preserves order-complex homotopy type.** For finite posets with reflexive order, let \(q:r(F)\to F\) be the macro projection and suppose each fiber \(R_a\) has a greatest element \(1_a\). For every \(p\in F\), \(q^{-1}(U_p)=\{x\in r(F):q(x)\le p\}\) has maximum \((p,1_p)\): every element over \(e<p\) lies below every element over \(p\), and \(1_p\) is above all of \(R_p\). Hence its order complex is contractible. Barmak (2010, Theorem 1.1; McCord–Quillen fiber lemma) then implies \(K(q):K(r(F))\to K(F)\) is a homotopy equivalence (indeed a simple homotopy equivalence, Theorem 1.2). The dual argument applies if each fiber has a least element. The condition is sharp: replacing a point by a 2-antichain changes \(K\) from one vertex to two vertices, so homotopy is not preserved by arbitrary finite conflict-free refinement.
4. **Refinement respects partial-order equivalences, not interleaving ones.** van Glabbeek–Goltz (Theorem, p. 246) show that hhp/history-preserving bisimulation is preserved by refinement, and pomset-trace equivalence is preserved (p. 243), whereas interleaving trace, interleaving bisimulation, step trace, step bisimulation, pomset bisimulation, and weak history-preserving equivalence are not (Examples 2.1, 3.1, 4.1, 4.2). Therefore subdivision is an equivalence only relative to a causality-sensitive semantics.

### 3.2 Retiming

**Proposition 2.**
1. Retiming preserves exactly the order-theoretic invariants of \(F\): the causal partial order, the concurrency/conflict relation (unchanged), the configuration lattice of downsets, all poset-isomorphism invariants (height/depth, width, interval cardinalities, ordering fraction, number of linear extensions), and all pomset/hhp behaviour.
2. It does **not** preserve simultaneity slices, event count per slice, elapsed durations, or any total order chosen among concurrent events. Two timings give the same slices iff they differ by a strictly increasing reparameterization of clock values.
3. By Lamport's result, every linear extension is realizable by logical clocks; changing linear extension is pure retiming. In trace theory, the finite conflict-free labelled posets satisfying "dependent labels are comparable" are in bijection with Mazurkiewicz traces, and their linear extensions are precisely the words representing the trace (Mazurkiewicz 1977; Diekert–Rozenberg 1995). Retiming is therefore the equivalence generated by swapping adjacent independent events — the trace identity, not a change of causal fabric.
4. If durations/resources are part of the computational model, retiming is an equivalence only at a declared tolerance: a \(\delta\)-retiming may require \(|\tau'(e)/\tau(e)-1|\le\delta\) or bounded distortion of interval durations. Without such a tolerance, any two order-preserving clock assignments are equivalent as causal spacetimes and inequivalent as timed spacetimes.

### 3.3 Aggregation and recoding

**Proposition 3 (criteria by semantics).**
1. **Strong quotient:** guarantees the target order is witnessed by some source pair, but a macro-event may inherit a causal relation from one member of its fiber while another member was concurrent with the target. Thus strong quotients can create aggregate causal dependence (counterexample C3).
2. **p-morphism/img modal:** preserves truth of future/past modal formulas at corresponding events (Goranko–Otto, Cor. 16). It may still merge concurrent events and erase multiplicity (antichain of 2 to one point), and with reflexive order can collapse causal depth (chain to point). So causal-modal equivalence is strictly weaker than event/hhp equivalence.
3. **Folding:** guarantees hhp-bisimilarity, hence preserves branching-time causal behaviour and conflict structure. It cannot merge causally ordered events (configuration injectivity) or co-occurring concurrent events; by Corollary 4.3(3) distinct merged events must be in conflict. Thus a folding reduces only duplicate conflicting alternatives. Conversely, any behaviour-preserving quotient is subsumed by a coarser folding (Baldan–Raffaetà, Prop. 3.13), and a unique minimal quotient exists (Theorem 4.4).
4. **Conflict data are essential.** Whether two incomparable events may be aggregated without altering behaviour depends on whether they are conflicting (mutually exclusive) or concurrent (co-occurring). Without \(\#\), the same poset shape cannot distinguish these cases; van Glabbeek–Goltz (Conclusion, p. 246) identify conflict structure as crucial for refinement-robust semantics.
5. **Non-injective local recoding** preserves \((E,\le,\#)\) but weakens the label vocabulary. It is an equivalence only relative to an observer whose tests cannot distinguish the merged labels; otherwise it destroys information without changing causal order (C6).

### 3.4 Thinning

**Proposition 4.**
1. For \(S\subseteq E\), \(x\prec_S y\iff x\prec_E y\) for \(x,y\in S\). No new causal relation is created; all changes are deletions of events and therefore of intervals, paths, maximal/minimal elements, and potential interventions.
2. For a finite fabric \(F\) with \(N\) elements and ordering fraction \(r(F)=R/\binom N2\) (\(R\) the number of related unordered pairs), a uniformly random \(m\)-subset \(S\) satisfies \(\mathbb{E}[r(S)]=r(F)\) for \(m\ge2\), because each pair is equally likely to be selected (Rideout–Sorkin 2001, §§5–6). However individual \(r(S)\) fluctuate; a specific thinning can change \(r\) arbitrarily (C5).
3. If \(F\) is a Poisson sprinkling of a manifold, independent thinning is distributionally another sprinkling of the same manifold at lower density (Surya 2019, §3.3), so statistical manifold-likeness can survive uniform thinning. This is a distributional statement, not an equivalence of individual fabrics; and deterministic or non-uniform thinning can turn a manifold-like sample into a chain or antichain.
4. Myrheim–Meyer dimension estimates invert the ordering fraction relation \(r=r(d)\) (Surya 2019, §4.1, eq. (14); Myrheim 1978; Meyer 1988). Since a single thinning can change \(r\), it can change the estimated dimension even when its expectation is preserved; conversely chain \(3\to\) chain \(2\) leaves \(r=1\) unchanged while changing height and interval cardinality, so \(r\) alone is not a sufficient invariant.

### 3.5 When do transformations yield equivalent computational spacetimes?

There is no single answer; the invariant bundle is indexed by the observational semantics:

| Transformation | Event/poset iso | Causal-modal theory | hhp behaviour | Order-complex homotopy | Cardinal/interval/depth data |
|---|---|---|---|---|---|
| Retiming | preserved | preserved | preserved | preserved | unchanged |
| Bijective local recoding | preserved up to alphabet renaming | preserved (with recoded labels) | preserved | preserved | unchanged |
| Chain subdivision | not preserved | generally not preserved (macros only) | not preserved; refinement respects \(\approx_h\) between refined systems | preserved | changed |
| Bounded subdivision | not preserved | generally not preserved | not preserved | **preserved** | changed |
| hhp folding | not preserved | preserved | **preserved** | may change | changed (conflict duplicates only) |
| Strong/p-morphism quotient | not preserved | p-morphism: preserved | not preserved | may change | changed; p-morphism may erase multiplicity |
| Thinning (induced subposet) | not preserved | generally not preserved | not preserved | may change | changed; relation restricted, intervals shrink |

A working definition: two fabrics are **refinement-equivalent at scale** if they admit a common bounded subdivision (finite, with top or bottom in each refined event) up to label-preserving isomorphism; this preserves macro order, conflict/concurrency across macro-events, and order-complex homotopy type, but not causal depth or event counts. They are **behaviour-equivalent for history-preserving observers** if connected by foldings and/or labelled isomorphisms (and, for refinement-robust comparison, their common refinements are hhp-bisimilar). They are **timing-equivalent** only relative to a tolerance on durations/resources. Retiming contributes no identification beyond the underlying causal fabric.

## 4. Counterexamples where coarse-graining alters causal or informational structure

**C1. Subdivision is not invariant under interleaving equivalence** (van Glabbeek–Goltz 1989, Example 2.1, pp. 241–242). Let \(P=ab+ba\) (two sequential branches in conflict) and \(Q=a\parallel b\). They are interleaving trace and interleaving bisimulation equivalent. Refining \(a\) to \(a_1\to a_2\): in \(P'\) every branch executes \(a_1a_2b\) or \(ba_1a_2\), so \(a_1ba_2\) is impossible; in \(Q'=(a_1\to a_2)\parallel b\), \(a_1ba_2\) is possible. Hence \(P',Q'\) are not even interleaving trace equivalent. The distinction was invisible in interleaving semantics and becomes visible only after changing atomicity; conversely, a coarse-graining that uses interleaving equivalence is not sound for refinement. Partial-order/hhp semantics avoids this failure.

**C2. Conflict vs. concurrency under merging** (Baldan–Raffaetà 2019, Fig. 2 and Cor. 4.3). Merging two conflicting events that have the same causal past and identical futures is a folding and preserves hhp behaviour: a choice between two indistinguishable alternatives is replaced by one event. Merging two concurrent identical events is not a folding (no morphism is injective on the configuration containing both), and is not hhp-equivalent: \(a\parallel a\) has a two-event configuration and a two-step execution, while one \(a\) does not. Without conflict data, both cases look like "two incomparable same-labelled events"; conflict marks the difference between redundancy and lost parallelism.

**C3. Strong quotient invents aggregate causality.** Take events \(a,b,c,d\) with relations
\[
a<b,\quad a<c,\quad c<d,
\]
and no other comparabilities (\(b\parallel c\), \(b\parallel d\)). Aggregate \(b,c\) into a single macro-event \(M\), leaving \(a,d\). The quotient has \(a<M\) (witnessed by \(a<b\) or \(a<c\)) and \(M<d\) (witnessed by \(c<d\)), hence \(a<d\). The map is order-preserving and strong: every quotient relation has a representative pair. But in the original, \(b\) is maximal and concurrent with \(d\); in the quotient \(M\) precedes \(d\). The map is not a p-morphism: at \(b\), \(q(b)=M\le d=q(d)\), yet no \(y\ge b\) has \(q(y)=d\). Thus a well-defined strong quotient can make a macro-event appear causally responsible for a future that only one of its components could reach; this is a loss of causal discrimination, not merely of extraneous detail.

**C4. Chain and antichain collapse.**
- *Chain collapse:* map a 2-chain \(a<b\) to one macro-event \(m\) (via partition \(\{a,b\}\), or preorder collapse). Configurations go from \(\{\varnothing,\{a\},\{a,b\}\}\) to \(\{\varnothing,\{m\}\}\); causal depth drops from 2 to 1. Order-complex homotopy remains contractible, and both fabrics have one linear extension; these invariants cannot detect the lost temporal extension. A strict order-preserving map to a strict poset cannot make this identification; it requires preorder contraction (a self-related macro-event) or an explicitly lossy coarse-graining. In computational terms, two sequentially dependent steps become one indivisible step, hiding intermediate state, latency, and any intervention on the first step.
- *Antichain collapse:* map a 2-antichain \(a\parallel b\) to one event \(m\). Configurations go from the Boolean lattice on two elements (4 configurations) to the 2-element chain; the order complex changes from \(S^0\) (two points) to a point; ordering fraction remains 0 while \(N\) halves; the quotient is isomorphic to the fabric of a single event. Thus the number of concurrent independent events is not recoverable. A p-morphism exists (the modal theory cannot count concurrent bisimilar events), showing that causal-modal equivalence is too weak to preserve concurrent multiplicity.

**C5. Thinning a V-poset changes ordering fraction and dimension estimate.** Let \(F=\{a,b,c\}\) with \(a<b\), \(a<c\), \(b\parallel c\). It has 2 related pairs out of 3, so \(r(F)=2/3\). Thinning to \(S=\{b,c\}\) gives an antichain with \(r=0\) and order complex \(S^0\) (original order complex is a path, contractible); thinning to \(\{a,b\}\) or \(\{a,c\}\) gives a chain with \(r=1\). The uniform 2-subset average is \(\frac13\cdot0+\frac23\cdot1=2/3=\mathbb E[r(S)]\), confirming unbiasedness in expectation, yet individual coarse-grainings change the ordering fraction and hence the Myrheim–Meyer dimension estimate (for \(d=2\), \(r=1/2\); \(r=1\) is the 1-dimensional/chains limit). Separately, thinning a 3-chain \(a<b<c\) to a 2-chain removes the only intermediate event: \(r=1\) is unchanged, but height, interval cardinality, and causal path length drop. Thus no single statistic (dimension estimator, ordering fraction, homotopy) captures what thinning destroys.

**C6. Lossy local recoding destroys distinguishability without changing causality.** Two one-event fabrics with labels \(a\) and \(b\) are distinguishable by label-sensitive tests/interventions. Under \(\rho(a)=\rho(b)=x\), both become the same one-\(x\)-event fabric. Causality and conflict are untouched, but the observable distinction between the two worlds has vanished. In a richer fabric, recoding two labels whose events enable different futures can make two behaviorally distinct states appear identical to an observer restricted to the recoded label vocabulary; whether this is acceptable depends on the declared observational interface, not on the causal order alone.

**C7. Unbounded refinement changes homotopy.** Refining one event to a 2-antichain is an admissible finite conflict-free refinement under van Glabbeek–Goltz's definition, but changes the order complex from one vertex to two points. Hence the boundedness/top condition in Proposition 1(3) is necessary, not cosmetic. It also shows that replacing an atomic event by a concurrent pair is structurally different from merely splitting it into sequential subevents: boundedness controls whether the macro-event has a unique completion.

## 5. Consequences for coherent, extended, generative computation

1. **Invariant profiles, not scalars.** A causal fabric's computational content is not captured by event count, ordering fraction, causal depth, homotopy type, or modal theory alone. Each transformation preserves a different subset of the profile (causal order, conflict/concurrency, interval structure, hhp behaviour, order-complex type, timing/resource costs). Claims that a coarse-graining "preserves computation" must specify which profile is relevant to the interventions and persistence conditions at issue.
2. **Subdivision is a change of atomicity, not a harmless relabeling.** It preserves macro causal order and, under boundedness, order-complex homotopy, but it changes depth, interval cardinalities, configuration structure, and resource costs. It is sound only within a causality-sensitive semantics; interleaving equivalence is not stable under it (C1).
3. **Behaviour-preserving aggregation is narrower than quotienting.** Under hhp-bisimulation, folding may only remove duplicate conflicting alternatives; it cannot hide causal depth or concurrent multiplicity (C2). Strong poset quotients and p-morphisms can hide both, and strong quotients can invent aggregate causal dependence (C3). Therefore "coarse-graining to macro-events" is not automatically a valid abstraction for generative organization: if a macro-event's members have different futures, the macro-fabric asserts causal links that no local component possessed.
4. **Retiming is harmless only when simultaneity and duration are not functional.** Lamport's theorem and trace theory show that linear extensions and clock rates are presentation choices; causal order, conflict, and history-preserving behaviour survive. If sustained organization depends on precise timing, synchronization, or bounded latency, retiming must be restricted to a declared tolerance; otherwise causal equivalences overstate what computational worlds can preserve.
5. **Causal-set thinning is a statistical approximation, not a behaviour-preserving reduction.** Uniform random thinning preserves the sprinkling distribution and the expected ordering fraction, but individual thinnings alter interval structure, homotopy, and dimension estimates; deterministic thinning can produce arbitrarily misleading effective geometries (C5). For generative organization, deleting events can delete repair pathways, signals, and memory-bearing intermediate steps even when the inherited relation on survivors stays exact.
6. **What this says about necessary fabric properties.** If coherent extended computation requires persistent distinctions, causal memory, and the ability to intervene on intermediate stages, then admissible coarse-grainings of its fabric must at minimum preserve (i) conflict/concurrency where alternatives are physically incompatible, (ii) causal depth or interval structure where duration/intermediate intervention matters, and (iii) label distinctions where future behaviour differs. A fabric that cannot maintain these under the transformations used to view it is not automatically a counterexample to the program; rather, the equivalence class chosen for "same computation" must be strong enough to retain them. Conversely, foldings of duplicate conflicts show that some apparent multiplicity is genuinely redundant; the interesting boundary is exactly which distinctions are observable.

## 6. Limits and open issues

- Results are stated for **prime event structures** with conflict-free refinements. Conflict-bearing refinements and disjunctive causality require more general flow/asymmetric event structures (van Glabbeek–Goltz 1989, §2; Baldan–Raffaetà 2019 discuss flow structures).
- The order-complex homotopy result is for finite posets (or finite local data); infinite-fabric versions require care with order-complex topology and local finiteness. Homotopy is preserved only for bounded refinements, not for general quotients or thinning.
- Modal equivalence is not complete for hhp behaviour; hhp-bisimilarity is undecidable in general (Jurdziński–Nielsen–Srba 2003, cited by Baldan–Raffaetà, p. 30:13), and the folding conditions of Theorem 4.2 are global, not local.
- The causal-set statements about thinning are distributional/asymptotic (Poisson sprinklings, ordering-fraction expectation); they do not establish that an arbitrary fabric remains manifold-like under thinning.
- The synthesis into a multi-level invariant profile for "computational spacetime" is this report's framing, combining results from concurrency theory, trace theory, causal-set theory, and poset topology; the individual theorems are from the cited sources. No novelty is claimed for the component results. A Lean formalization of Definitions 1–6 and Propositions 1–4 (especially folding conditions and bounded-subdivision homotopy) is a natural next step.

## References and primary-source evidence

1. G. Winskel, **Event Structures**, in *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, 1987, pp. 325–392. Definitions 1.1.1 (general event structure, p. 326), 1.2.1 (stable, p. 331), 1.3.4 (prime event structure). PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf
2. R. van Glabbeek and U. Goltz, **Equivalence Notions for Concurrent Systems and Refinement of Actions**, MFCS 1989, LNCS 379, pp. 237–248. Labelled prime event structures (p. 238), refinement definition and configuration lemma (p. 241), Example 2.1 (pp. 241–242), step counterexample (p. 243), pomset/wh/hhp definitions and examples (pp. 244–246), refinement-preservation theorem (p. 246), conclusion on conflict (p. 246). PDF: https://cgi.cse.unsw.edu.au/~rvg/pub/refinement89.pdf. Journal version: R. van Glabbeek and U. Goltz, *Refinement of actions and equivalence notions for concurrent systems*, Acta Informatica 37(4/5):229–327, 2001. Earlier chapter: *Refinement of actions in causality based models*, LNCS 430, pp. 267–300, 1990, DOI 10.1007/3-540-52559-9_68.
3. L. Lamport, **Time, Clocks, and the Ordering of Events in a Distributed System**, Communications of the ACM 21(7):558–565, July 1978, DOI 10.1145/359545.359563. Happens-before partial order (pp. 559–560), Clock Condition and total-order extension (pp. 560–561). PDF: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Time-Clocks-and-the-Ordering-of-Events-in-a-Distributed-System.pdf
4. A. Mazurkiewicz, **Concurrent Program Schemes and their Interpretations**, DAIMI Report PB-78, Aarhus University, 1977. Report page: https://tidsskrift.dk/daimipb/article/view/7691. Standard trace/dependence-poset correspondence also in V. Diekert and G. Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995, and V. Diekert and Y. Métivier, *Combinatorics on Traces* (LNCS 454), 1990.
5. N. J. Williams, **A survey of congruences and quotients of partially ordered sets**, EMS Surveys in Mathematical Sciences 11(1):153–203, 2024, arXiv:2303.03765v4. Strong maps (§2.1.1), quotient preorder and collapse (Prop. 2.1, §2.3), pluralist congruence notions (§§3–4). https://arxiv.org/abs/2303.03765
6. P. Baldan and A. Raffaetà, **Minimisation of Event Structures**, FSTTCS 2019, LIPIcs 150, 30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30 (extended version arXiv:1907.07042). Poset event structures (Defs. 2.1–2.2), prime event structures (Def. 2.4), hhp-bisimulation (Def. 2.9), morphism (Def. 3.1), folding (Def. 3.3), quotient from morphism (Def. 3.5), folding equivalences and joins (Def. 3.7, Prop. 3.8, Thm. 3.10), foldings subsume behavioural quotients (Prop. 3.13), pes folding characterisation (Thm. 4.2), folding equivalences (Cor. 4.3), minimal quotient (Thm. 4.4). PDF: https://drops.dagstuhl.de/storage/00lipics/lipics-vol150-fsttcs2019/LIPIcs.FSTTCS.2019.30/LIPIcs.FSTTCS.2019.30.pdf
7. J. A. Barmak, **On Quillen's Theorem A for posets**, arXiv:1005.0538v1, 2010. Theorem 1.1 (McCord–Quillen fiber lemma, pp. 1–2), Theorem 1.2 (simple homotopy, p. 2), Theorem 4.2 (p. 5). Original: D. Quillen, *Homotopy properties of the poset of nontrivial p-subgroups of a group*, Adv. Math. 28:101–128, 1978, Prop. 1.6; D. Quillen, *Higher algebraic K-theory I*, LNM 341, 1972. PDF: https://math.uchicago.edu/~may/FINITE/ArgentinianPapers/BarmakQuillenA.pdf
8. D. P. Rideout and R. D. Sorkin, **Evidence for a continuum limit in causal set dynamics**, Physical Review D 63, 104011 (2001), arXiv:gr-qc/0003117. Coarse graining by random sub-causet and semigroup property (§4, pp. 5–6); ordering fraction and coarse-graining to two elements (§§5–6, pp. 6–8). PDF consulted: https://perimeterinstitute.ca/personal/rsorkin/some.papers/100.contin.lim.pdf
9. S. Surya, **The causal set approach to quantum gravity**, Living Reviews in Relativity 22:5 (2019), DOI 10.1007/s41114-019-0023-1, arXiv:1903.11544v2. Coarse-graining to a subcausal set (§3.3); ordering fraction eq. (14) and Myrheim–Meyer dimension estimators (§4.1), including the formula \(r(d)=\Gamma(d+1)\Gamma(d/2)/(2\Gamma(3d/2))\) and \(r(2)=1/2\). https://arxiv.org/abs/1903.11544
10. V. Goranko and M. Otto, **Model Theory of Modal Logic**, in *Handbook of Modal Logic* (Elsevier, 2007), ch. 5. Bounded morphisms (Def. 15) and preservation of modal truth (Cor. 16), §2.2. PDF: https://www2.mathematik.tu-darmstadt.de/~otto/papers/Chapter5_21_04_06.pdf
11. M. Hennessy and R. Milner, **Algebraic Laws for Nondeterminism and Concurrency**, Journal of the ACM 32(1):137–161, 1985, for the modal/bisimulation correspondence used in the background; cited in van Glabbeek–Goltz (1989) as [HM].
12. V. R. Pratt, **Modelling Concurrency with Partial Orders**, International Journal of Parallel Programming 15(1):33–71, 1986; pomsets, as used by van Glabbeek–Goltz (1989). J. Grabowski, **On Partial Languages**, Fundamenta Informaticae IV.2:427–498, 1981.
13. M. Nielsen, G. Plotkin and G. Winskel, **Petri Nets, Event Structures and Domains, Part I**, Theoretical Computer Science 13(1):85–108, 1981; source for prime event structures with binary conflict cited by van Glabbeek–Goltz and Winskel.
14. R. J. van Glabbeek and G. D. Plotkin, **Configuration structures, event structures and Petri nets**, Theoretical Computer Science 410(41):4111–4159, 2009; configuration-structure background cited by Baldan–Raffaetà.
15. J. Jurdziński, M. Nielsen and J. Srba, **Undecidability of domino games and hhp-bisimilarity**, Information and Computation 184(2):343–368, 2003; cited by Baldan–Raffaetà (2019, p. 30:13) for undecidability of hhp-bisimilarity.

*Evidence qualification.* All theorem/definition numbers and quotations above were read in the fetched primary PDFs/HTML listed. The modal-logic Def. 15/Cor. 16 numbering is from the Goranko–Otto chapter's indexed passage (search-indexed page 11) rather than a full read of those pages; it is a standard result and is also re-provable by induction from the stated forth/back clauses. The trace/dependence-poset correspondence is stated from the standard trace-theory literature and the Mazurkiewicz report; the report's full text was not read in this timebox. No experimental/numerical claims are made; C5's expectation calculation is elementary and exact.
