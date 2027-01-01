# T1 — A Non-Scalar Constructional Predicate for Generativity

*Wave 2, Theory T1. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, and `WAVE2_BRIEF.md` in full; consulted Wave-1 I1–I4, H2, and the two Wave-1 syntheses. This note is a classical-definite specialization: histories are configurations of a stable labelled event structure. Quantum/contextual/indefinite-order extensions are left open and flagged in §7.*

## 0. Orientation record

1. **Question from `DIRECTION.md`.** What must a causal fabric possess for *generative* computation—computation that constructs further computational organization—rather than for one-shot computation, persistence, copying, or noise?
2. **Alternatives tested.** Generativity as (a) unbounded duration/event count, (b) unbounded branching/population, (c) unbounded entropy or Kolmogorov complexity, (d) universal behavioral capacity, (e) self-reproduction, (f) strict constructional extension of operational types, (g) observer-relative novelty plus learnability. The working hypothesis is that (a)–(e) fail as criteria, (f) is the minimal intrinsic structural core, and (g) is the correct observer-relative strengthening—while (f) and (g) come apart on preprogrammed towers.
3. **Progress / boundary / failure.** Progress: a typed construction relation with explicit separations of six phenomena, plus a bounded-interface impossibility theorem and matching boundary constructions. Boundary: exact resource dimensions (interface arity, local alphabet, causal horizon, conserved tokens) under which unbounded generativity is impossible or possible. Failure: a predicate that counts every unbounded fabric as generative, or that installs a global clock, metric, lattice, or scalar proxy.
4. **Avoiding proxy progress.** No theorem count, certificate count, or audit checklist is treated as progress. The load-bearing evidence is the separation table in §3, the counterexample suite, and Theorems 1–3 with their assumptions displayed.
5. **Unresolved.** Operational equivalence is semantic; no decidable finite certificate is claimed. Geometric consequences of generativity are not established here; H2/H3 show they require an explicit cost model. The quantum/contextual boundary is not treated.

---

## 1. Formal setting

**[DEF-1 Fabric.]** A *causal fabric* is a stable labelled event structure
\[
\mathcal F=(E,\mathrm{Con},\vdash,\lambda),
\]
where \(E\) is a set of event occurrences, \(\mathrm{Con}\subseteq\mathrm{Fin}(E)\) is a consistency predicate, \(\vdash\subseteq \mathrm{Con}\times E\) is an enabling relation, and \(\lambda\) labels events from a local vocabulary. A *configuration* \(x\subseteq E\) is a consistent, secured set of events (Winskel 1987, Def. 1.1.2): one possible history, not a state at a supplied time. All events, including conflicting alternatives, remain in the complete fabric. Causal dependence within \(x\) is induced by enabling; write \(e<_{x}f\). No global clock, foliation, coordinate, metric, graph topology, or dimension is assumed.

*Scope qualification.* Event structures are a declared presentation of the classical-definite regime. A single causal poset is the conflict-free special case. This restriction is explicit (see §7); no claim is made for presheaf/process ontologies with possibly empty global section.

**[DEF-2 Module and operational type.]** A *module* is \(M=(R,\partial R,\mathrm{In},\mathrm{Out})\) with \(R\subseteq E\), finite boundary/interface \(\partial R\subseteq R\), and finite port sets \(\mathrm{In},\mathrm{Out}\subseteq\partial R\). Its *behavior in context* \(x\) is the relation
\[
\mathrm{Beh}_x(M)\subseteq \Lambda^{\mathrm{In}}\times \Lambda^{\mathrm{Out}}
\]
obtained by quantifying over admissible interventions (consistent bindings, ablations, perturbations) on the input ports and observing the output labels, across all ambient configurations and contexts compatible with \(M\)'s constraints. Two modules are *operationally equivalent*, \(M\equiv N\), if they agree under all admissible interventions and common contexts. The *operational type* is \(\tau(M)=[M]_{\equiv}\). This is observer- and intervention-relative but involves no global state or time.

**[DEF-3 Essential construction.]** For modules \(A,B\), write \(A\Rightarrow_x B\) ("\(A\) essentially constructs \(B\) in \(x\)") if there are embeddings of \(A,B\) in one configuration \(x\) such that:

1. **Causal production.** Every constitutive event of \(B\) is causally downstream in \(x\) of events of \(A\) (or of \(A\)'s output boundary), and the organization of \(B\) is not present strictly upstream of \(A\)'s locus.
2. **Intervention sensitivity.** An admissible intervention on \(A\) (altering or ablating its internal constraints/outputs while holding the rest of the context fixed) changes or eliminates \(\tau(B)\); interventions outside \(A\)'s causal influence and \(B\)'s causal past leave \(\tau(B)\) invariant.
3. **Reproducibility.** The same construction relation is realized in every admissible completion supplying the same enabling events.

This is an interventionist, causal-order notion. It does not assert injectivity, reversibility, or recoverability of \(A\)'s history.

**[DEF-4 Strict constructional extension.]** Say \(A\sqsubset B\) if:

1. **Incorporation.** A module operationally equivalent to \(A\) is a sub-organization of \(B\) (up to intervention-preserving embedding), and the remaining events of \(B\) are causally downstream of \(A\)'s locus.
2. **Operational extension.** \(B\) realizes an interface behavior (or constructs a module) not realizable by \(A\) in that context: \(\tau(B)\neq\tau(A)\) at the common interface, or \(B\) contains a module whose operational type is not realized in \(A\).
3. **Constructive dependence.** The added organization of \(B\setminus A\) is essentially constructed using \(A\)'s operation or products in the sense of Def-3.

We use the transitive closure of this generating relation and require constructional chains to be *progressive*: all operational types along the chain are pairwise distinct (or capability sets strictly increase). Without this progressive clause, an oscillation \(A\sqsubset B\sqsubset A\) could inflate chain length; the clause is part of the definition, not a theorem.

---

## 2. Six predicates and one observer-relative strengthening

All predicates are properties of the complete fabric unless superscripted by an observer.

1. **Periodic persistence \(P\)** (bounded-type persistence). There exists a coherent infinite causal lineage \(S_0,S_1,\dots\) of supports, each \(S_{i+1}\) in the causal future of \(S_i\), such that the set of operational types \(\{\tau(S_i)\}\) is finite. No new type need be produced. A 2-cycle is the minimal instance.
2. **Duplication \(D\)** (pure proliferation). There exist infinitely many pairwise disjoint supports \(Y_0,Y_1,\dots\) all of a single operational type \(\tau\), causally produced without construction of any new operational type. This includes token-splitting trees; it does not require a self-contained constructor/description.
3. **Noise \(N\)** (not a positive predicate; a counterexample class). An unbounded fabric whose events carry unbounded independent/incompressible labels and which contains no nontrivial modules or construction relations. It is included to test whether entropy/complexity scalars are being mistaken for generativity.
4. **Isolated universal computation \(U\).** The fabric contains a module \(U_0\) whose behavior is Turing-universal (or intrinsically universal for a specified class), but every module essentially constructed by \(U_0\) or its descendants is terminal: it is not incorporated into any further constructor, and the strict constructional height is \(0\) (or bounded by a constant).
5. **Self-reproduction \(SR\).** There is a self-contained module \(X\) of type \(\tau\) with supports \(A,D\subset X\), a type-selective decoding map \(d_A\) fixed across realizations, and a pairwise-disjoint passage \((A,D,Y)\) with \(Y\equiv X\), \(Y\cap X=\emptyset\), every non-primitive constitutive event of \(Y\) produced through \(X\)'s action, and no external constructor outside \(X\cup\downarrow X\). If \(Y\) also contains a description of itself, call it complete self-reference (I1 Def-5).
6. **Constructional generativity \(CG\).** For every \(n\in\mathbb N\) there is a configuration \(x_n\) containing a progressive strict constructional chain
\[
A_0\sqsubset A_1\sqsubset\cdots\sqsubset A_n
\]
with \(A_i\Rightarrow_{x_n}A_{i+1}\) and pairwise distinct operational types. This is an existential-across-configurations capacity.
7. **Unbounded accumulation \(UA\).** There is a *single* configuration \(x\) containing an infinite progressive chain \(A_0\sqsubset A_1\sqsubset\cdots\) with each \(A_{i+1}\) incorporating \(A_i\) and pairwise distinct types. (Adding designated faithful internal models of prior stages yields *reflective accumulation* \(RA\), treated in I3; not needed for the separations below.)
8. **Observer-relative open-ended development \(OED^{O}\).** \(CG\) holds and there is an embedded observer \(O\) with access only to its causal past, a model class, and a loss, such that along a cofinal constructional chain the observer's record sequence is both *novel* and *learnable* in the sense of Hughes et al. (2024, §2.1, pp. 2–3): with loss \(\ell_O(t,T)\) for predicting a later record \(T\) from history through \(t\),
\[
\forall t\,\forall T>t\,\exists T'>T:\ \mathbb E[\ell_O(t,T')]>\mathbb E[\ell_O(t,T)]
\]
and
\[
\forall T\,\forall t<T\,\forall t'>t:\ \mathbb E[\ell_O(t',T)]<\mathbb E[\ell_O(t,T)].
\]
Here the index is not a supplied global time but the observer's causal-past stage along the chain. The definition of \(OED^O\) is observer-relative by construction; \(CG\) is its fabric-level structural prerequisite.

**Remark on "non-scalar."** Definitions 6–7 are not thresholds on any additive statistic: they are indexed families of finite strict-construction witnesses plus a cofinal-history condition, relative to an operational equivalence relation. One can of course define the supremum of strict chain heights as a scalar invariant (\(0,1,\dots,\infty\)); the claim is not that no scalar function of the fabric can encode the predicate, but that no monotone/additive measurement of outputs, size, entropy, or copy number certifies it (Theorem 3) and that the predicate is a structural relation, not a quantity to maximize.

---

## 3. Sharp separations and explicit counterexamples

The following hand-checked witnesses separate the predicates. Truth values indicate whether the predicate is satisfied; “–” means deliberately false.

| Fabric | P | D | U | SR | CG | UA | Why it separates |
|---|---|---|---|---|---|---|---|
| **W0. 2-cycle / alternating chain** \(c_0<c_1<\cdots\), labels alternating \(A,B\), modules adjacent pairs | ✓ | – | – | – | – | – | Unbounded causal extent and duration, finite type set, no construction of a new type. Kills duration/event-count/activity predicates. |
| **W1. Pure antichain** infinite pairwise incomparable events with random labels | – | – | – | – | – | – | No causal chain at all; unbounded width and expected Kolmogorov complexity; no modules. Kills width/parallelism and entropy/K-complexity predicates. |
| **W2. Binary branching / pure proliferation** \(E=\Sigma^{*}\), \(u<v\) iff \(u\) is a proper prefix of \(v\); each node splits into two identical children | ✓ | ✓ | – | – | – | – | Unbounded event count, depth, width, and binary branching; every module has the same type; no operational extension. Kills branching, growth, and copy-number predicates. Without a description-selective decoder it is not \(SR\). |
| **W3. Isolated universal enumerator** one universal module emits every finite string/building in length-lex order, none incorporated | – | – | ✓ | – | – | – | Unbounded output diversity and complexity, behavioral universality; constructional height \(0\). Kills “universal ⇒ generative” and output-diversity proxies. |
| **W4. Von Neumann self-reproducer** constructor–copier–controller fixed point (I1 §2 event poset \(N\)) | ✓ | ✓ | – | ✓ | – | – | Type-preserving disjoint offspring with description and decoder; all generations \(\equiv\); strict height \(0\). Shows \(SR\nRightarrow CG,UA\). |
| **W5. Ramified extension tower** chain \(e_0<e_1<\cdots\); \(A_n\) implements parity on \(n\) ports and \(e_{n+1}\) adds a new port computed from \(A_n\)'s outputs | – | – | – | – | ✓ | ✓ | Single configuration infinite progressive chain with distinct operational types; no self-copy. Shows \(CG\Rightarrow UA\) here and both are non-vacuous. Interfaces/arities grow, escaping Theorem 1. |
| **W6. Conflict-branch antichain** root \(r\) plus for each \(n\) a branch \(a_{n,1}<\cdots<a_{n,n}\), branches mutually conflicting | – | – | – | – | ✓ | – | Every configuration is finite with chain length \(\le n\); arbitrary finite heights exist across configurations, no infinite coherent history. Shows \(CG\nRightarrow UA\) without a cofinal-history clause. |
| **W7. Preprogrammed tower** finite universal-constructor seed builds \(B_0\sqsubset B_1\sqsubset\cdots\), each stage adding one trivial interface capability | – | – | possibly | – | ✓ | ✓ | Satisfies \(CG\)/\(UA\), but an observer who knows the seed has zero prediction loss (novelty fails). Shows \(CG/UA\nRightarrow OED^{O}\). |

**Further separations.** (a) \(U\nRightarrow SR\): a universal machine need not contain a copier or self-description; von Neumann explicitly adds copier \(B\) and controller \(C\) (I2 §3, citing von Neumann 1966, pp. 121–122). (b) \(SR\nRightarrow U\): a non-universal quine fixed point suffices for reproduction. (c) \(CG\nRightarrow U\): the parity tower W5 has unbounded strict extension but is not universal. (d) \(CG\nRightarrow SR\): W5 constructs new types without reproducing any module exactly. (e) \(P\) is neither necessary nor sufficient for any of \(U,SR,CG,UA\): W0 has \(P\) only, and a one-shot construction can be generative without periodic recurrence.

**Gadget inflation (formal no-scalar lemma).** Let \(\mathcal F\sqcup\mathcal G\) be disjoint union of fabrics with no construction edge crossing components. Configurations of the union are unions of component configurations, so
\[
CG(\mathcal F\sqcup\mathcal G)\iff CG(\mathcal F)\ \lor\ CG(\mathcal G),
\]
and similarly for \(UA\) (an infinite chain must lie in one component). Let \(S\) be any statistic non-decreasing under disjoint union and unbounded on sterile fabrics (fabrics with no \(CG\)). For every \(c\) choose a sterile \(G_c\) with \(S(G_c)\ge c\); then \(CG(G_c)\) is false while \(S(G_c)\ge c\). Hence no threshold \(S\ge c\), and no claim "\(S\) unbounded," is a one-sided certificate of \(CG\). Explicit sterile gadgets realizing unbounded \(S\): \(n\) disjoint 2-cycles (duration/event count), \(n\) binary splitters (depth/branching/copy number), \(n\) random-label antichains (entropy/expected \(K\)), or \(n\) isolated universal enumerators (output diversity/complexity). This is the precise sense in which generativity is non-scalar. The same argument applies to any \(UA\) predicate that is not sensitive to a disjoint sterile component.

**Proof status of the table.** W0, W1, W4, W6 are direct event structures; W2 is the infinite binary tree with constant local rule. W3, W5, W7 are coarse-grained hand-checked schemas, not homogeneous local CA realizations; this is a limitation, not a hidden assumption.

---

## 4. Bounded-resource necessity/impossibility theorems

### Theorem 1 (Bounded-interface impossibility)

**Hypotheses.** Fix a finite observation alphabet \(\Sigma\) with \(q=|\Sigma|<\infty\) and an interface bound \(m<\infty\). Suppose:

- (H1) every designated module has at most \(m\) input ports and \(m\) output ports, each carrying a label in \(\Sigma\);
- (H2) the operational type \(\tau(M)\) is determined by its behavior relation on those ports under the declared intervention semantics, so \(\tau(M)\) is a subset of \(\Sigma^{\le m}\times\Sigma^{\le m}\);
- (H3) every step of a progressive constructional chain strictly changes operational type (Def-4), and all types along the chain are pairwise distinct.

Then the set of possible operational types has cardinality at most
\[
|\mathcal T|\le 2^{\,N_m^2},\qquad N_m:=1+q+\cdots+q^m,
\]
where \(N_m\) is the number of words of length \(\le m\) over \(\Sigma\). Consequently no progressive constructional chain has length greater than \(2^{N_m^2}\). In particular, no fabric satisfying H1–H3 has \(CG\) or \(UA\).

**Proof.** By H1–H2, every operational type is a subset of a fixed finite set of size \(N_m^2\), so there are at most \(2^{N_m^2}\) types. By H3, the map \(A_i\mapsto\tau(A_i)\) is injective on any progressive chain. Pigeonhole yields the bound. \(CG\) requires arbitrary finite lengths and \(UA\) an infinite chain, so both are impossible. \(\square\)

**Sharpness: the theorem fails if any hypothesis is dropped.**

1. **Drop bounded interface \(m\) (keep \(q<\infty\)).** W5 is an explicit infinite progressive chain in one configuration: \(A_n\) has \(n\) ports and realizes \(n\)-bit parity; \(A_{n+1}\) incorporates \(A_n\) and adds a new port whose value is computed from \(A_n\)'s outputs. Intervention on \(A_n\) changes \(e_{n+1}\)'s output, so \(A_n\Rightarrow A_{n+1}\); types are distinct because arity differs. Thus \(UA\) holds with fixed alphabet and unbounded interface arity.
2. **Drop finite observation alphabet \(q\) (keep \(m=1\)).** Let one port carry an alphabet of size \(2^n\) at stage \(n\). A chain of events each emitting an \(n\)-bit witness (or a single event whose local state encodes the first \(n\) bits) gives pairwise distinct operational types and progressive construction with a single port. Thus \(UA\) holds with unbounded local alphabet.
3. **Drop the operational-extension clause (H3), keeping \(m,q\) finite.** Let \(A_n\) be a chain of \(n\) nested delay/identity events with one input and one output port, all computing the identity. Each \(A_{n+1}\) incorporates \(A_n\) and adds an internal event constructed from it, but all \(\tau(A_n)\) are equal. This has unbounded *structural* construction height with finite operational type. Whether this should count as generativity is a modeling decision; Theorem 1 shows that an operational predicate deliberately excludes it.

**Consequence.** Unbounded behavioral generativity in the strict sense requires at least one unbounded resource or observation dimension: interface/port arity, local alphabet/rule description, or a structural notion of type that pays in internal non-isomorphic organization. Bounded-interface, bounded-alphabet systems cannot accumulate unbounded operational novelty—regardless of how much total event count or causal depth they have. This is a necessary condition, not a sufficiency claim: unbounded interface does not by itself imply generativity (an antichain of independent unbounded-alphabet events fails \(CG\)).

### Theorem 2 (Finite causal-horizon bound)

**Hypotheses.** Suppose \(\mathcal F\) is locally finite with every event having at most \(k<\infty\) immediate predecessors, and let \(O\) be an embedded observer whose accessible causal past \(D_O\) has causal height at most \(h\) (longest chain in \(D_O\) has at most \(h\) events). Then
\[
|D_O|\le 1+k+\cdots+k^h=\frac{k^{h+1}-1}{k-1}\quad(k\ge 2).
\]
Consequently the number of support subsets and hence the number of modules supported in \(D_O\) is finite, and every strict constructional chain wholly supported in \(D_O\) is finite. No embedded observer with bounded causal depth can contain a witness to \(UA\), and no finite-depth causal diamond can be accumulation-complete.

**Proof.** Each event at depth \(j\le h\) has at most \(k\) predecessors at depth \(j-1\); induction gives the cardinality bound. A support is a subset of \(D_O\), so there are finitely many supports and finitely many module types realized by them. A progressive constructional chain requires strictly increasing/incomparable distinct types, hence is finite. \(\square\)

**Reading.** Unbounded accumulation is necessarily *asymptotic*: it escapes every bounded causal diamond. This does not forbid an infinite fabric from containing an infinite chain; it forbids locating that chain in a finite-depth region or certifying it from the records of a bounded observer. It is the time-free analogue of the finite-state obstruction and coordinates with I2's causal-volume bound and H2's finite-resource collapse. If local in-degree is unbounded, the cardinality bound is false even at depth 1 (infinitely many parents), so local finiteness is an explicit hypothesis.

### Proposition 3 (Conserved-token / affine resource boundary)

Add a constitutive resource count \(c(S)\) and the discipline that each token/event may feed at most one successor-use in a construction step, with no new tokens entering the considered region (I1 Prop-2). Then along any essential construction chain \(A_0\sqsubset A_1\sqsubset\cdots\) that requires adding constitutive events, \(c(A_{i+1})\le c(A_i)\); hence a strict extension with \(c(A_{i+1})>c(A_i)\) is impossible, and two disjoint copies of a positive-resource type cannot both be produced from one copy without an external source or non-affine fan-out. Unbounded accumulation therefore requires resource openness or a duplication/generation channel.

*Qualification.* This is not a theorem about bare partial orders: a poset permits arbitrary fan-out at no cost. It is a boundary result under an explicitly added conservative cost model, included so that "resource necessity" claims name their cost model rather than sliding between models.

---

## 5. What the predicate says—and does not say—about the central question

Read together, the definitions and theorems yield a compact answer to the T1 angle:

1. **Generativity is a constructional-type phenomenon, not a magnitude.** A fabric has the intrinsic capacity for generative development iff it realizes arbitrarily long progressive chains of essential construction in which each stage incorporates its predecessors and realizes a new operational type (`CG`), and a single coherent history can realize an infinite such chain (`UA`). Periodic persistence, pure duplication, noise, isolated universality, and fixed-point self-reproduction all fail this criterion for different, explicitly witnessed reasons.
2. **Self-reproduction is not generativity.** \(SR\) is a type-preserving fixed point; its offspring are operationally equivalent to the parent, so its strict chain height is zero. It can coexist with generativity (a reproducing system whose offspring includes a constructor of new types) but neither implies nor is implied by \(CG\).
3. **Unbounded accumulation needs a coherent infinite history, not merely unbounded finite heights.** W6 shows that existential-across-configurations \(CG\) does not imply \(UA\) when branching/conflict prevents an infinite configuration. Any claim of "unbounded development" must specify whether it is an existential capacity over alternative histories or realized along one cofinal history.
4. **The capacity is resource-conditional and observer-bounded.** Theorems 1–3 locate the exact escape routes: unbounded interface/arity, unbounded local alphabet/description, or unbounded causal horizon (and, under conservative accounting, resource openness). No finite observed region or bounded-interface system can contain it.
5. **Intrinsic capacity is not open-endedness for an observer.** \(CG/UA\) are satisfied by preprogrammed towers (W7). Open-ended development in the sense of Hughes et al. and Banzhaf et al. is observer-/model-relative: novelty excludes periodic/duplicated/prelearned towers, and learnability excludes pure noise. This predicate is consequently reported as \(OED^{O}\), not as a fabric-intrinsic scalar.
6. **No geometry is forced here.** The theorem set is about causal organization and operational types. It does not derive dimension, metric, topology, or Lorentzian structure; the Wave-1 H1–H4 results show such derivations require additional cost-model and continuum assumptions. This is a deliberate boundary, not a claim of physical curvature or emergent spacetime.

---

## 6. Relation to prior literature (primary-source checks and provenance)

*All external claims below were checked in this session against the primary source where indicated. I did not find an established formal predicate in the literature identical to Defs. 3–7; the closest formal anchors are the observer-relative open-endedness definition, the model-relative novelty hierarchy, and the constructional/von Neumann tradition. No novelty claim is made for the ingredients; the intended contributions are the explicit separation table, the bounded-interface theorem, and the counterexample suite.*

**[LIT-1, primary fetched] E. Hughes, M. Dennis, J. Parker-Holder, et al. (2024), "Position: Open-Endedness is Essential for Artificial Superhuman Intelligence," ICML/PMLR 235.** URL `https://raw.githubusercontent.com/mlresearch/v235/main/assets/hughes24a/hughes24a.pdf`; §2.1 "Formal Definition," pp. 2–3. Direct quote: "From the perspective of an observer, a system is open-ended if and only if the sequence of artifacts it produces is both novel and learnable." The definition uses an observer model \(\hat X_t\), loss \(\ell(t,T)\), and the novelty/learnability inequalities reproduced in Def. 8 above. Their Fig. 1 and §2.3 make observer dependence explicit (different observers, including an omniscient one, classify the same sequence differently). Relevance: \(OED^O\) is a causal-past-indexed adaptation of this definition; learnability rules out noise, novelty rules out periodic/duplicated/prelearned towers.

**[LIT-2, primary fetched] W. Banzhaf, B. Baumgaertner, G. Beslon, et al. (2016), "Defining and simulating open-ended novelty: requirements, guidelines, and challenges," *Theory in Biosciences* 135:131–161, DOI 10.1007/s12064-016-0229-7.** URL `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf`. PDF p. 11: "Type-0 variation: novelty within the model"; p. 11: "Type-1 innovation: novelty that changes the model"; p. 12: "Type-2 emergence: novelty that changes the meta-model"; p. 13: "Two of these types, innovation and emergence, we define as open-ended events"; p. 13: "Open-ended system: a system with the ability to continually produce open-ended events"; p. 14: "one can conjecture that a finite discrete system cannot be theoretically open-ended." Relevance: the type-1/type-2 distinction matches operational extension under model change; the definition is explicitly model-relative, supporting the observer-/model-relative treatment rather than an intrinsic scalar. The finite-discrete conjecture is consistent with Theorem 1's bounded-interface specialization but is weaker: a finite interface does not settle unbounded internal structural organization.

**[LIT-3, primary fetched] A. M. Adams, H. Zenil, P. C. W. Davies, and S. I. Walker (2017), "Formal Definitions of Unbounded Evolution and Innovation Reveal Universal Mechanisms for Open-Ended Evolution in Dynamical Systems," *Scientific Reports* 7:3978.** URL `https://www.nature.com/articles/s41598-017-00810-8`. Section *Theory → Formalizing Open-Ended Evolution as Unbounded Evolution and Innovation*: Definition 1 (unbounded evolution) uses state/rule trajectories non-repeating beyond the isolated-system Poincaré recurrence time \(t_P\); Definition 2 (innovation) states the trajectory is not contained in the set of all possible trajectories of an equivalent isolated system. The paper explicitly decomposes a system into interacting subsystems \(o\) and \(e\), states "For finite systems ... the concept of 'unbounded' is not well-defined," and says "OEE can therefore only be a property of a subsystem." Relevance: their definition is finite-system and environment-relative; it does not separate constructional incorporation from output production, and its criterion is external to a complete fabric's causal order. It supports our caution against an unqualified unboundedness scalar.

**[LIT-4, primary fetched] C. H. Bennett (1988), "Logical Depth and Physical Complexity," in *The Universal Turing Machine—A Half-Century Survey*, ed. R. Herken, Oxford University Press, pp. 227–257.** URL `https://www.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf`. Definition 1 (Depth of Finite Strings), p. 16; Theorem 1 (Slow Growth Law), pp. 17–18; §5 "Depth and Complexity in Physics" / self-organization, pp. 25–29, including the question whether physically reasonable models can increase depth without bound and the observation that noise drives significant depth near zero (p. 27). Relevance: logical depth is an object-level, history-and-significance-relative measure; a terminal deep output does not imply constructional generativity (W3), and the slow-growth law is a resource constraint on generating depth from shallow inputs. It is not used as a definition of generativity.

**[LIT-5, secondary via Wave-1 primary reports] J. von Neumann (1966), *Theory of Self-Reproducing Automata*, ed. A. W. Burks, University of Illinois Press.** I did not independently re-fetch the scan in this session; I rely on Wave-1 I1/I2, which consulted the Internet Archive scan and record §1.6 (pp. 118–123, esp. §1.6.2.3 p. 121), §1.7.4.2 p. 130, §1.8 p. 131, and Ch. 5 §5.2 p. 271. Relevance: the constructor \(A\) + copier \(B\) + controller \(C\) + description \(D\) architecture; self-reproduction is not constructional novelty, and copying/reading requires a quasi-quiescent description distinct from active machinery. No exact page quotation from von Neumann is load-bearing in this note beyond the schematic, which is also reconstructed in I1 §2.

**[LIT-6, secondary via Wave-1 I4] G. Winskel (1987), "Event Structures," in *Petri Nets: Central Models and Their Properties*, LNCS 255, Springer, pp. 325–392.** I did not independently re-fetch the chapter in this session. Wave-1 I4 consulted the primary PDF (`https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf`) and records Definitions 1.1.1–1.1.2 (event structure, configuration), Example 1.1.4 (ticking clock), and §1.2 (causal dependency). Def-1 here is this standard configuration-structure presentation; no theorem specific to Winskel is claimed beyond the definitional framework.

**Provenance caution.** The search for a pre-existing "generativity predicate" for causal fabrics returned no peer-reviewed canonical definition; queries for "generative capacity"/"generativity" formal causal structure produced only general/philosophical leads and unrelated formal-language uses. Accordingly, the constructional predicate and its bounded-interface theorem are offered as this lane's contribution, with no external novelty claim beyond the checked prior art.

---

## 7. Exact assumptions and open problems

### Assumptions used

- **A1 (Classical definite histories).** The fabric is a stable labelled event structure with a hereditary consistency predicate and configurations; quantum/contextual models with no global Boolean valuation and indefinite causal order are outside scope. This follows Wave-2's instruction to make the classical restriction explicit or generalize; T1 takes the explicit-restriction branch.
- **A2 (Intervention semantics and operational equivalence).** Def-3 requires a declared class of admissible interventions/contexts and a notion of operational equivalence. The predicates are semantic; no decidability or finite test is asserted. Different intervention algebras can change \(\tau\) and hence the extension relation; results are relative to the declared semantics.
- **A3 (No supplied clock/metric/lattice).** No such structure enters Defs. 1–8. Theorems 1–2 use only a finite observation alphabet/port bound and local finiteness/bounded causal height, stated explicitly.
- **A4 (Cost models named).** Theorem 1 is an interface/observation bound; Theorem 2 is a local-finitude plus finite-height bound; Proposition 3 requires the conserved-token discipline. These are distinct models; no lower bound transfers silently between them.
- **A5 (Finiteness).** W5/W7 are infinite fabric schemas; finite prefixes can witness only finite chain lengths. No finite simulation certifies \(CG\) or \(UA\).
- **A6 (No physical lift assumed).** Nothing here implies spacetime geometry, dimension, quantum structure, or physical self-organization.

### Open problems

1. **Canonical operational equivalence.** Find a representation-invariant, ideally decidable-approximable notion of operational type for infinite modules that preserves Def-4 and is insensitive to encoding artifacts. Without this, \(CG\) and \(UA\) are semantic predicates with no algorithmic certificate (only finite refutations relative to an interface).
2. **Structural generativity under bounded interfaces.** Theorem 1's case 3 shows that unbounded structural nesting can occur with constant operational type. Is there a non-scalar, representation-invariant structural predicate that counts such nesting without rewarding gadget inflation, 2-cycles, or arbitrary noise? This is the main open conceptual question left by the interface bound.
3. **Sharp characterization of \(UA\).** Under finite branching, König's lemma yields an infinite chain from arbitrarily long chains in one configuration; characterize exact conditions (conflict, local finiteness, compactness of configuration space) under which \(CG\leftrightarrow UA\). W6 is the boundary without a single infinite configuration.
4. **Observer-relative generativity.** Fix a formal class of bounded embedded observers (access map, memory, model class, loss) and compare \(OED^{O}\) with Banzhaf type-1/2 novelty and Hughes et al.'s original time-indexed definition. Determine whether there is an observer-invariant hierarchy (for all observers) or only observer-indexed predicates; Proposition 5/W7 shows invariance fails in general.
5. **Resource-bounded geometry.** Does unbounded \(CG/UA\) force any geometric invariant when interface arity and alphabet are allowed to grow? The H2/H3 results suggest no without additional cost bounds; a sharp theorem or counterexample on low-diameter expanders vs trees/grids remains open.
6. **Quantum/contextual extension.** Generalize Defs. 3–7 to presheaf/process structures with possibly empty global sections. Does "essential construction" remain well-defined when no single global actual history exists, and what replaces the configuration quantifier in \(CG\)/\(UA\)? This is left to the quantum/indefinite-order lane.
7. **Reflective accumulation and self-models.** Integrate W5 with I3's finite-stage reflective construction and Gödel/Tarski limits; determine which unbounded-accumulation predicate (operational vs reflective) is most relevant to the central question.
8. **Repair, damage, error correction.** The current predicate does not require repair or robustness. Whether sustained generativity in noisy environments needs an additional error-correction/closure condition (I1 §4) is open; do not fold it into the definition by default.

---

## 8. Residual risks and summary

- **Main result.** In a classical-definite causal fabric, the intrinsic structural core of generativity is a typed construction relation: arbitrarily long progressive chains of essential construction that incorporate predecessors and produce distinct operational types (\(CG\)), with a cofinal single-history version (\(UA\)). Periodic persistence, duplication, noise, isolated universality, and self-reproduction are separated by explicit witnesses, and gadget inflation defeats any monotone scalar certificate. Observer-relative open-ended development adds novelty and learnability relative to an embedded observer and is not fabric-intrinsic.
- **Sharp boundary.** Theorem 1 proves that bounded interface arity and finite observation alphabet bound strict constructional height by \(2^{N_m^2}\), so unbounded accumulation is impossible in that regime; W5 shows the bound is sharp when interface arity grows, and Theorem 2 shows no bounded causal horizon can witness it. These are conditional results under named resources, not unconditional claims about all fabrics.
- **Risks.** (i) Defs. 3–7 are semantic and not machine-checked; the intervention dependence clause needs a concrete intervention algebra before application to simulations. (ii) W3/W5/W7 are coarse-grained event schemas, not homogeneous local CA constructions; their status as exact non-vacuity witnesses is strain-free, but embedding them in a fixed local rule is open. (iii) No geometry or physical claim is made. (iv) Literature novelty is not claimed; checked anchors are Hughes et al. (2024), Banzhaf et al. (2016), Adams et al. (2017), Bennett (1988), with von Neumann (1966) and Winskel (1987) relied on through Wave-1 primary checks. (v) The "non-scalar" requirement is met in the sense of Theorem 3 (no additive/monotone one-sided certificate), not in the impossible sense that no scalar function can encode the predicate.
