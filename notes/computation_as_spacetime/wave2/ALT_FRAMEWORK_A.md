# Alternative Framework A: Port–Concordance Fabrics

*Wave-2 independent exploration. Only `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` were read before developing this proposal.*

## Orientation record

- **Question addressed.** What structure must an extended fabric have for coherent computation, persistent objects and embedded observers to exist without supplying a global clock, spatial structure or a privileged set of point-events?
- **Alternatives and assumptions.** Here the primitive is composable intervention, not an event and a precedence relation. Parallelism is a tensor operation; agreement between different presentations is a higher cell. The main assumption is that such higher cells can be treated as invertible concordances (with usual coherence). A second alternative is a region-based causal site or ordered locale, where causal precedence on regions is primitive; a third is a constraint sheaf, where local assignments and gluing are primitive.
- **What would count as an advance or a boundary.** An advance would be an intrinsic definition of object identity and observer access that does not mention an event set or a global coordinate, plus a sharp result showing which stable patterns localize into objects. A boundary result would show that stabilization alone does not guarantee an object core, or that an observer cannot recover a phase/hidden distinction from its interface.
- **Avoiding proxies.** The aim is not a count of definitions or theorems. The proposal is useful only if its object, time, space and observer notions are independently meaningful and if its best theorem has a real failure mode. The formalism is not claimed to be a physical theory of spacetime.
- **Unresolved.** Open-ended generativity is only sketched; the relation to local finiteness, dimension, causal cones and relativity is not established here; the weakest coherent version of the stabilization theorem remains to be checked.

## 1. Primitive structure: interfaces, moves, concordances

A **port–concordance fabric** is a symmetric monoidal (2,1)-category \(\mathcal F\), after harmless strictification of the coherence data. The three primitive levels have operational readings:

- A **0-cell** \(A\) is an **interface**: a finite bundle of distinctions that can be exposed at a boundary (for example, questions with allowed answers, or input/output ports). A 0-cell is a local boundary description, not a global instantaneous state of the universe. There is no assumed initial or terminal interface.
- A **1-cell** \(u:A\to B\) is a **move** or **fragment**: an intervention whose only exposed data are its two interfaces. Its interior may contain any finite computation. A 1-cell need not be invertible.
- A **2-cell** \(\alpha:u\Rightarrow v\) is a **concordance** between two moves with the same boundary. It certifies that \(u\) and \(v\) are the same as far as every interface-respecting context is concerned. All 2-cells are invertible: concordance is an equivalence, not a one-way optimization.

The **entire causal fabric** is \(\mathcal F\) itself. Every cell remains present whether or not a chosen computation or observer uses it. There is no global present, no prescribed total order of moves, and no point-set underlying the structure. A cycle of 1-cells is allowed, as is a move whose inverse is another move; neither is identified with doing nothing unless a 2-cell witnesses that identification (or an invertible 1-cell is equipped with explicit inverse 2-cells).

Composition is built in at three levels:

1. **Sequential composition** \(v\circ u:A\to C\) for \(u:A\to B\) and \(v:B\to C\).
2. **Parallel composition** \(u\otimes v\) on a monoidal product of interfaces, with a symmetric braiding \(A\otimes B\to B\otimes A\). \(u\otimes v\) records independent coexistence, not a second global time line.
3. **Coherent gluing** of presentations along common named interfaces, together with vertical and horizontal composition of concordances and the usual interchange isomorphisms. A closed computation is a 1-cell from the monoidal unit \(I\) to \(I\); an open computation has arbitrary boundary ports.

A **presentation** is a finite pasting diagram of generating moves and concordances. Its **meaning** is the resulting 1-cell up to concordance. A **computation** is a 1-cell \(c:A\to B\), or its concordance class when only behavior at the boundary is relevant; a **history** is a particular presented diagram. The distinction is deliberate: the fabric retains a history and its concordances even when an observer can read only the boundary class.

## 2. Time and space from composition rather than coordinates

**Time is local factorization, not a global coordinate.** A **cut** of a computation \(c:A\to B\) is an intermediate interface \(X\) together with a factorization
\[
c\ \cong\ v\circ u,\qquad u:A\to X,\quad v:X\to B.
\]
A fixed presentation orders its factors from input to output, but different presentations related by concordances can move independent factors past one another. The only derived reachability relation is
\[
A\preceq B \quad\Longleftrightarrow\quad \text{there exists a 1-cell }A\to B.
\]
It is reflexive and transitive, but not generally antisymmetric because cycles are permitted; it is a relation on interfaces, not a primitive order on point-events. For a computation \(c\), its **serial extent**
\[
\tau(c)=\min\left\{k:\ c\cong f_k\circ\cdots\circ f_1,\ f_i\not\cong \mathrm{id}\right\}
\]
(\(\infty\) if no finite factorization exists) is a lower bound on the number of serial interventions needed to present it. It is not a clock reading and is not additive over parallel composition. No foliation is selected.

**Space is independence structure, not a supplied metric.** In a presented history \(P=f_n\circ\cdots\circ f_1\), two factors \(f_i,f_j\) are **exchangeable** when there is a concordance from the composite to a presentation with only their relative positions interchanged, with the same external boundary. Define the presentation's **interaction graph** by connecting pairs of factors that are not exchangeable. Its connected components are the history's **spatial regions**; a **parallel family** is a set of pairwise exchangeable factors. The **concurrency width** of a computation is the maximum size of a parallel family over its presentations.

These definitions recover familiar special cases: if there are no nontrivial concordances and no cycles, the interaction graph of a serial history is a chain; if a computation factors as \(u\otimes v\), the factors of \(u\) and \(v\) are exchangeable. No lattice, graph topology, dimension or distance is assumed. Any of these would have to be recovered from additional constraints on the allowed moves and concordances, or introduced explicitly as extra structure.

## 3. Objects and identity as stabilized retracts

An organization is not named by a primitive object symbol. It is a pattern of moves that can be repeated without changing its behavioral role.

A **stabilizer** in an ambient interface \(A\) is a 1-cell \(e:A\to A\) with an exact idempotence equation \(e\circ e=e\) (or, in a weak presentation, a coherent 2-isomorphism \(e\circ e\Rightarrow e\) satisfying the associativity triangle). A **core** for \(e\) is a retract
\[
S \xrightarrow{\ i\ } A \xrightarrow{\ r\ } S,
\qquad r\circ i\cong \mathrm{id}_S,
\qquad i\circ r=e,
\]
where \(S\) is the core interface, \(i\) inserts the organization into \(A\), and \(r\) reads its current role. The ambient interface may be larger than the object; \(r\circ i\cong\mathrm{id}_S\) says that reading after insertion changes nothing observable inside the core.

Two cores \((S,i,r)\) and \((T,j,s)\) in the same ambient interface are **the same object up to concordance** when there is an equivalence \(u:S\to T\) (with inverse up to 2-isomorphism) such that
\[
j\circ u\cong i,\qquad s\cong u\circ r.
\]
This is an equivalence relation after quotienting by concordance. It is structural, not material: it relates whatever realizes the role, and it permits replacement of an interior presentation by a concordant one. A **refinement** is a one-way map that does not admit such an inverse; it supports or embeds an object but does not have the same identity.

An intervention \(h:A\to B\) **carries** a core \((S,i,r)\) to a core \((S',i',r')\) when there is an equivalence \(u:S\to S'\) such that
\[
r'\circ h\circ i\cong u,\qquad h\circ i\cong i'\circ u.
\]
A **repair** is a finite zigzag of carried cores through an interaction context. A **persistent object** is therefore not a substance that survives every change: it is a concordance class of retract presentations, with a specified class of interventions that carry one core to another.

### Theorem 1 (retract normal form for stable organization)

Let \(\mathcal F\) be a symmetric monoidal (2,1)-category. Every strict stabilizer \(e:A\to A\), \(e^2=e\), determines in the idempotent/Karoubi completion \(\operatorname{Kar}(\mathcal F)\) an object \(S\), 1-cells \(i:S\to A\) and \(r:A\to S\), and a 2-isomorphism \(r\circ i\cong\mathrm{id}_S\) with \(i\circ r=e\). Any two such splittings are equivalent by a 1-cell equivalence fixing the induced idempotent. If \(\mathcal F\) is already Cauchy complete for idempotents, \(S\) lies in \(\mathcal F\).

**Proof sketch.** In \(\operatorname{Kar}(\mathcal F)\), objects are pairs \((A,e)\) with \(e^2=e\), and a morphism \((A,e)\to(B,f)\) is a 1-cell \(u:A\to B\) satisfying \(u=f\circ u\circ e\). Take \(S=(A,e)\). The morphism from \(S\) to \(A=(A,\mathrm{id}_A)\) represented by \(e\) gives \(i\), and the morphism from \(A\) to \(S\) represented by \(e\) gives \(r\). In the Karoubi category, \(r\circ i=e\circ e=e=\mathrm{id}_S\), while \(i\circ r=e\). The universal property of the idempotent completion makes the splitting unique up to equivalence: any other split \(S'\) gives mutually inverse Karoubi morphisms between \(S\) and \(S'\), and reflects the same idempotent. The last assertion is the definition of Cauchy completeness.

Thus a stable pattern is not assigned an identity by fiat: its idempotence determines a core, and the core is unique up to structural equivalence. The theorem also locates the price: the core may live only in the completion of the fabric.

### Sustained and generative versions

A core can be **sustained** along an intervention when the intervention carries it to an equivalent core. It is **productive** (a minimal model of open-ended generativity) if it has a return move \(p:S\to S\) and a readout \(d:S\to D\) such that the composites \(d\circ p^n\) are pairwise non-concordant for \(n=0,1,2,\ldots\). This captures accumulation of distinguishable structure while the organizing role remains present, but it is only a provisional definition: it does not yet require construction of additional cores or non-trivial damage/repair cycles.

## 4. Observers inside the same fabric

An **external view** is a symmetric monoidal 2-functor
\[
O:\mathcal F\longrightarrow \mathcal D,
\]
where \(\mathcal D\) is a probe category of records, interventions or ordinary behavior. The view of a computation \(c\) is \(O(c)\). Composition and parallel structure are preserved, while \(O\) may identify internally different moves or collapse a move to a trivial record.

An **embedded observer** is a triple \((\mathcal D,I,O)\) with symmetric monoidal 2-functors \(I:\mathcal D\to\mathcal F\) and \(O:\mathcal F\to\mathcal D\), a 2-natural equivalence
\[
O\circ I\cong \mathrm{Id}_{\mathcal D}.
\]
Here \(\mathcal D\) is the observer's own fabric, \(I\) says which interfaces and moves it can embody, and \(O\) says how it registers arbitrary fabric moves in its own records. Its **accessible interfaces** are the essential image of \(I\); a cell outside that image can exist in \(\mathcal F\) and still be inaccessible to the observer. Its **clock** is a chosen non-identity 1-cell in \(\mathcal D\); different observers may choose incompatible clocks, and neither is a global time.

This gives the required existence/accessibility split. A move can be present in \(\mathcal F\) even if no 1-cell from an observer's interface reaches it; and a present move can be hidden when \(O\) collapses it. The following elementary observation makes the second failure precise.

**Proposition (observational equivalence).** Let \(O:\mathcal F\to\mathcal D\) be a symmetric monoidal 2-functor and let \(c,d:A\to B\).
1. If \(c\cong d\), then \(O(c)\cong O(d)\).
2. If \(O\) is locally full and faithful on hom-2-categories, then \(O(c)\cong O(d)\) implies \(c\cong d\).
3. Consequently, a non-faithful observer can identify cells that are inequivalent in \(\mathcal F\), while a non-full observer can have observed concordances that do not lift to internal ones. Neither situation licenses inferring existence in \(\mathcal F\) from accessibility in \(\mathcal D\).

**Proof sketch.** (1) is functoriality. For (2), local fullness supplies a 2-cell \(\alpha:c\Rightarrow d\) whose image is the observed concordance, and local faithfulness makes it unique; invertibility of 2-cells makes \(c\cong d\). (3) restates the failures of faithfulness and fullness.

## 5. Counterexamples and boundaries

### B1. A stable computation without a core in the fabric

Take a fabric with one interface \(*\) and exactly two endomorphisms \(\{ \mathrm{id},e\}\), with \(e^2=e\), and only identity concordances. The element \(e\) is a strict stabilizer, but it has no retract in \(\mathcal F\): any \(S\) must be \(*\), and any \(i,r:*\to *\) lie in \(\{\mathrm{id},e\}\). If \(r\circ i=\mathrm{id}\), then either both are identities (giving \(i\circ r=\mathrm{id}\ne e\)) or neither works; no choice gives both \(r\circ i=\mathrm{id}\) and \(i\circ r=e\). The core exists only in \(\operatorname{Kar}(\mathcal F)\). Thus Cauchy completion is not a bookkeeping convenience: some stable patterns are genuine global modes but have no localized object with the behavior of \(e\).

### B2. A periodic pattern with no idempotent

Let one interface carry an invertible move \(u:*\to*\) with \(u^p=\mathrm{id}\) for some \(p>2\), and assume \(u^2\ne u\). Repeated cycling is a persistence mechanism, but \(u\) is not a stabilizer, and no non-identity idempotent is available. An endpoint observer whose record category is trivial maps every \(u^n\) to the same record, so it cannot distinguish phase. A clock-like object needs a **cyclic object**, a core with an automorphism and a phase port; idempotent stabilization alone excludes it. This is a boundary of the present definition of object, not a claim that oscillators are not real.

### B3. Derived order need not be antisymmetric

In B2 the derived reachability relation satisfies \(*\preceq *\), but no strict ordering distinguishes the successive phases. Attempting to turn \(\preceq\) into a partial order would collapse or arbitrarily cut the cycle. The example shows why the framework does not need a global event order: cyclic local time is represented directly.

## 6. Comparison with neighboring approaches

### Event-ordered and causal-set constructions

An event set with a precedence order gives an immediate temporal geometry, transitive dependence and easy local-finiteness axioms. The price is primitive event atoms and a global order relation; reversible cycles, multiple inequivalent decompositions, and systemic branching require enrichment (event structures, occurrence nets or labelled transitions). Port–concordance fabrics avoid that primitive vocabulary: temporal accessibility is derived from 1-cells, and concordances retain multiple presentations. The cost is higher coherence data. In the special case of a free acyclic presentation, the 1-cells do recover an ordinary dependency graph, so the gain is in cycles, higher identifications and object/observer structure rather than in every finite example.

### Trace theory, event structures and Petri nets

Trace models capture independence by commuting letters; event structures add conflict and enabling; Petri nets add resource tokens and firing. They are stronger for executable algorithms, deadlock analysis and finite verification. Port–concordance fabrics generalize the commutation certificate to arbitrary dimension-2 relations and derive spatial regions from those certificates. They weaken operational firing semantics, place invariants and token conservation, and deciding coherent pasting diagrams is harder than tracing a fixed alphabet.

### Causal sites, ordered locales and sheaves

Christensen and Crane's causal sites replace an underlying point set by a categorical structure with regions and a causal precedence relation; Heunen and van der Schaaf develop causal coverage in ordered locales, interpreting the sheaf condition as a form of deterministic time evolution. A constraint/sheaf alternative starts with local assignments and asks when they glue, which is well suited to hidden-variable obstructions and contextual constraints. Those approaches are stronger where region containment, coverage, domains of dependence and local-to-global topology matter. Port–concordance fabrics are process-first rather than region- or solution-first: they make intervention composition and concordance primitive, derive reachability and spatial independence from it, and express identity through retracts. They presently have no coverage axiom, no domain of dependence and no topology; adding a coverage structure is a separate construction, not a consequence of the definitions here.

### Categorical process theories and directed algebraic topology

Process theories and string diagrams already use symmetric monoidal categories to compose concurrent processes without a master timeline. Salzger and Selby explicitly extend process theories with a background spacetime and study process implementations and embeddability. Directed algebraic topology models concurrent executions as directed paths modulo directed deformation, and yields sharp path and deadlock invariants. The present proposal is closest to this family: 2-morphisms are concordances and the 1-morphism category is a directed path category in disguise when \(\mathcal F\) is free. The additions here are the treatment of the whole fabric as a 2-categorical structure, object identity as retract equivalence, and observers as retract-like 2-functors. These are recombinations of known categorical tools, not a claim of literature novelty.

### A constraint-sheaf alternative

A constraint sheaf would take local satisfiable assignments on overlapping regions as primitive and define global compatibility by descent. It is superior for static contextuality and for expressing hidden global constraints (the failure of local sections to glue). It is less direct for histories whose value lies in how operations compose, and its identity criterion is a gluing criterion rather than a retract. The two frameworks are complementary: the present one needs a theory of local satisfaction added, while the sheaf one needs a theory of intervention and identity added.

## 7. Assessment and open obligations

**Strengths.** The framework fulfills the formal requirements without a supplied clock, lattice, metric or event set: computation is a 1-cell, time is factorization and reachability, space is exchangeability/independence, objects are stabilized retracts, identity is concordance of cores, and observers are 2-functors with a specified internal embedding. Theorem 1 gives a sharp normal form and exposes exactly where it can fail (non-splitting and cyclic cases).

**Weaknesses.** The apparatus is heavy, and a 2-categorical presentation can hide ordinary causal graphs in free cases. It currently lacks a finiteness or resource calculus, so claims about bounded observers, local memory and realizable duration are not yet meaningful. The definition of productive generativity is provisional. Observers as arbitrary monoidal 2-functors are too permissive unless restricted by finite-resource or finite-state conditions.

**Open work.** (i) Replace strict idempotence by a coherent 2-categorical stabilization theorem and prove the needed coherence. (ii) Define cyclic objects and compare periodic persistence with stationary cores. (iii) Impose local finiteness, bounded port arity and bounded memory, then ask which geometries and causal cones are forced. (iv) Add a coverage/sheaf layer to recover local-to-global obstruction. (v) Give non-trivial models beyond free categories and relate the resulting lack of global factorization to known causal-site and directed-topology invariants. No physical identification of the 2-categorical direction with relativistic time is claimed.

## Neighboring primary sources checked

- J. Daniel Christensen and Louis Crane, “Causal sites as quantum geometry,” *J. Math. Phys.* 46 (2005) 122502, arXiv:gr-qc/0410104, https://arxiv.org/abs/gr-qc/0410104. (Primary PDF read: abstract, introduction, and Definition 2.2 on pp. 1–4; causal sites are sets of regions equipped with containment and a precedence relation.)
- Chris Heunen and Nesta van der Schaaf, “Causal Coverage in Ordered Locales and Spacetimes,” arXiv:2510.17417 (2025), https://arxiv.org/abs/2510.17417. (Primary text read through the introduction and Sections 2–3, pp. 1–10; ordered locales are Definition 2.3; the abstract and introduction describe causal coverages as generalized Grothendieck topologies, the sheaf condition as a type of deterministic time evolution, and domains of dependence.)
- Matthias Salzger and John H. Selby, “A decompositional framework for process theories in spacetime,” arXiv:2411.08266, *Quantum* 10, 1959 (2026), https://arxiv.org/abs/2411.08266. (Primary abstract read: process implementations and embeddability in a background spacetime; zigzag causal structures are reported in the abstract.)
- Lisbeth Fajstrup, Martin Raussen and Iver Ottosen, “Concurrency and Direction,” Aalborg University, https://people.math.aau.dk/~fajstrup/topology.pdf. (Primary expository poster read: executions as directed paths, equivalence by directed deformation, and directed algebraic topology.)
