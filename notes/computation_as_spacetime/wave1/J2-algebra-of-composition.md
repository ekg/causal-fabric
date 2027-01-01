# J2 — Can Space, Time, and Information Emerge from an Algebra of Composition?

*Wave 1 independent angle (Program J, item J2). Research note, 2027. No internal dialectic or round notes were read; all claims below are checked against primary sources listed in §6.*

## 0. Orientation record

**Conceptual question (from `DIRECTION.md`).** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? This note asks a sharper sub-question: can the distinctions *time*, *space*, and *information* be recovered from an algebra whose primitive operation is composition, and what obstructs such a recovery?

**Alternatives and assumptions tested.**
1. **Composition-first reconstruction:** an algebra of sequential and parallel composition (trace monoid, event structure, operad, symmetric monoidal category, bigraph) is primary; temporal order, spatial separation, and informational distinguishability are derived.
2. **Geometry-first decoration:** causal order or a geometric index is an independent input, and an algebra of processes only decorates it (quantum causal histories, causal DAGs, `nCob`).
3. **Pluralism/underdetermination:** composition determines only a kinematic skeleton; several inequivalent “spacetimes” (total orders, partial orders, 4D string-diagram isotopy, nesting forests) realize the same algebra, so talk of emergence must specify which structure is supplied, recoverable, intrinsic, or representation-invariant.

**What would count as an advance, a boundary result, or a failure.** An advance is a theorem deriving a temporal order, spatial factorization, or operational information notion from explicitly stated algebraic axioms, with a non-vacuous model. A boundary result is an obstruction theorem showing that some target notion (dimension, metric, definite global order, quantum-like information, generativity) cannot follow from the axioms and requires identifiable extra structure. A failure is claiming emergence from generic composition without stating the additional axioms, or mistaking a diagrammatic presentation for intrinsic geometry.

**How this avoids mistaking theorem counts for progress.** The note asks only what is *invariant across realizations*: which structures can be recovered from composition alone, which are artifacts of a chosen presentation (e.g. drawing string diagrams in a plane), and which are supplied by a model. Each positive claim is paired with its hypotheses and a counterexample or obstruction.

**What remains unresolved.** No algebra reviewed here derives Lorentzian geometry, dimension, or a metric from pure composition; the strongest positive results yield (i) a causal *partial order* or directed precedence graph and (ii) a parallel tensor/factorization, not a geometrical space. Whether a nondegenerate, generative dynamics can be formulated inside a causal category remains open. These findings should redirect the lane toward explicit axioms for acyclicity, partiality of tensor, and geometric data rather than toward more diagrammatic restatements.

---

## 1. The candidate algebras and what each makes primitive

| Algebra | Primitive composition | Candidate “time” | Candidate “space” | Candidate “information” |
|---|---|---|---|---|
| Trace monoid / process algebra (Mazurkiewicz, Milner, Hoare) | concatenation modulo commuting independent actions; parallel `|` with synchronization | labelled dependence poset; linear extensions are non-canonical schedules | commutation classes / concurrency | action labels and observations; interleaving semantics loses causality |
| Event structures / Petri nets (Nielsen–Plotkin–Winskel) | causal dependency, conflict, concurrency | causal partial order on event occurrences | concurrent/conflict-free sets; prime algebraic domain of configurations | configurations as partial information states |
| Operads (May; Loday–Vallette; Moerdijk–Weiss) | substitution / grafting of operations into rooted trees | ancestor order of a tree (only in the free/tree model) | branching of inputs; symmetric-group action (permutation, not distance) | operations as abstract transformations; no quantitative information |
| Symmetric monoidal categories / string diagrams (Joyal–Street; Selinger) | sequential `∘` and parallel `⊗` with symmetry | vertical direction in a diagram; **no intrinsic order of objects** | horizontal juxtaposition; tensor factorization | states/effects and operational equivalence; type of information set by extra axioms |
| Bigraphs (Milner) | composition of place graphs + link graphs; tensor; reaction rules | rewriting/reaction history | nesting forest (“place”) + hypergraph connectivity (“link”) | ports, names, links; no metric |
| Causal categories (Coecke–Lal) | SMC with terminal unit, partial `⊗`, connectedness of hom-sets | connected hom-set `A→B` and not `B→A` | existence of partial tensor `A⊗B` = space-like separation | terminal unit forces unique effect = no-signaling; local states on spatial slices |
| Compact/dagger categories (Abramsky–Coecke; Abramsky) | `∘`, `⊗`, compact duals, dagger | time-symmetric (teleportation reverses apparent order) | cups/caps; no causal direction | quantum-like distinguishability; compact + uniform cloning collapses (Thm 11) |
| CDU/stochastic categories (Jacobs–Kissinger–Zanasi) | SMC with copy, discard, uniform state | causal DAG is supplied as syntax; intervention = diagram surgery | causal factorization / tensor | classical probabilistic information; Bayesian networks |
| Cobordism categories (Kock; Lurie; Baez–Dolan) | disjoint union + gluing of bordisms | bordism direction, supplied by manifold dimension `n` | `(n−1)`-manifolds, supplied | TQFT values; 2D case ↔ commutative Frobenius algebras |

The table already suggests the central boundary: each row recovers some notions only after supplying the very structure that one might have hoped to derive.

---

## 2. Positive derivations (with exact hypotheses)

### 2.1 Time as a causal partial order from partially commuting composition

**Setting (trace monoid).** Fix an alphabet `A` and a reflexive symmetric *dependence* relation `D ⊆ A×A`; its complement is *independence* `I`. Define `uabv ~ ubav` whenever `(a,b) ∈ I`; traces are equivalence classes of words (Mazurkiewicz, *Trace Theory*, LNCS 255 (1987), pp. 278–324). A word `w = a_1…a_n` determines a labelled poset on its occurrences: `i < j` if `i < j` in the word and `(a_i,a_j) ∈ D`, then take transitive closure.

**Theorem (trace–poset correspondence).** Two words are trace-equivalent iff their labelled dependence posets are isomorphic; the words of a trace are exactly the linear extensions of that poset. Equivalently, traces, labelled dependence posets, and Viennot’s “heaps of pieces” (Viennot, LNM 1234 (1986), pp. 321–350; Krattenthaler, *The theory of heaps and the Cartier–Foata monoid*, §§2–3, pp. 2–5) are three presentations of the same object.

**What this derives.** Temporal order is not a primitive line: it is the transitive closure of *non-commuting* sequential composition. Incomparable events are concurrent/spacelike. Any total word representative is a linear extension (a schedule), not a canonical global time.

**Hypothesis that does the work.** `D` (or equivalently `I`) is an *input*. If `I = ∅`, all actions are ordered and concurrency vanishes; if `D = ∅`, all actions commute and the poset collapses to an antichain. Thus composition alone does not decide between time-like and space-like separation: the same free monoid carries both readings depending on the supplied dependence relation.

**Event-structure counterpart.** Nielsen, Plotkin and Winskel (*Petri nets, event structures and domains, Part I*, Theoret. Comput. Sci. 13 (1981), 85–108) make this precise in the true-concurrency setting. A causal net `(B,E,F)` induces an elementary event structure `(E, ≤)` (their pp. 88–89), and elementary event structures are in bijection with prime algebraic complete lattices of left-closed configurations (Theorem 4, pp. 91–92). Adding forward conflict gives event structures `(E, ≤, #)` (pp. 97–99); event occurrences, causal dependence, concurrency, and conflict are then mutually exclusive alternatives. Again, causality is *encoded in the event structure*, while Petri-net unfoldings provide one realization.

### 2.2 Space as parallel factorization and as bigraphical locality

**Symmetric monoidal structure.** In a symmetric monoidal category (SMC), `∘` models sequential dependence and `⊗` models parallel composition. The graphical calculus of Joyal and Street (*The Geometry of Tensor Calculus, I*, Adv. Math. 88 (1991), 55–112, Thm. 2.3; summarized in Selinger, *A Survey of Graphical Languages for Monoidal Categories*, arXiv:0908.3347, Theorem 3.12, p. 17) is sound and complete: an equation between morphism expressions follows from the SMC axioms iff the corresponding diagrams are isomorphic. So a two-dimensional diagrammatic syntax is genuinely intrinsic to the algebra.

**But the geometry of the plane is not.** Selinger notes after Theorem 3.12 that isomorphism of symmetric-monoidal diagrams is ambient isotopy in **4 dimensions**, not 2-dimensional plane geometry. The planar drawing is a presentation. The axioms contain no metric, distance, dimension, volume, or local neighbourhood relation. `Set ×`, `Vect ⊗`, `Rel ×` and `Stoch` are all SMCs with different algebraic/informational properties, but the SMC axioms alone select none of them.

**Bigraphs: an explicit algebraic derivation of discrete locality.** Milner (*Bigraphs and Their Algebra*, Electron. Notes Theor. Comput. Sci. 209 (2008), 5–19, pp. 7–14; see also *Pure Bigraphs: Structure and Dynamics*, Math. Struct. in Comput. Sci. 16 (2006), 61–122, and *The Space and Motion of Communicating Agents*, CUP 2009) decomposes a bigraph into two independent structures on the same node set:
- a **place graph**, a forest describing nesting/containment, with roots (regions) and sites (holes);
- a **link graph**, a hypergraph describing connectivity via ports and names, allowed to cross place boundaries.

Composition glues roots to sites and identifies outer/inner names (p. 10); abstract bigraphs form a strict symmetric monoidal category (pp. 12–13), built from elementary placings, linkings and ions using `∘` and `⊗` (p. 14). Dynamics is supplied separately by reaction rules (a redex/reactum rewriting; pp. 14–15).

**What this derives.** A genuine discrete *space* — containment and connectivity — from algebra: locality is not a lattice or metric but a forest; connectivity is a separate hypergraph. Motion/reconfiguration is rewriting. This is the cleanest example in which an algebra of composition has a built-in spatial dimension.

**Limits.** The place/link structures are supplied in the signature/interfaces, not derived from a generic monoidal law; there is no metric or dimension, only forest depth and graph incidence. Bigraph dynamics is an extra rule set, not a consequence of composition. So spatial *structure* is derived conditionally on the bigraphical signature; spatial *geometry* is not.

### 2.3 Causal categories: deriving a causal structure and no-signaling from composition plus postulates

Coecke and Lal (*Causal categories: relativistically interacting processes*, arXiv:1107.6019, 2011) ask exactly whether causal structure can be encoded in an SMC. Their construction is the strongest composition-first result found:

- An **environment structure** is a family of effects `⊤_A : A → I`; a **CJ-universe** requires a Choi state `η_A : I → A* ⊗ A` injectively representing processes as bipartite states. With the **causal consistency postulate** (bipartite states cannot induce signaling between causally unrelated systems), they prove **Theorem 17 (p. 16)**: the tensor unit `I` is terminal. Consequently effects are unique, all states are normalized, and no operation can signal without a connecting process.
- They define **spatial slices** as tensors of pairwise disconnected objects (Def. 22, p. 20). **Theorem 25 (pp. 21–22)**: in an SMC with terminal unit, a slice admits a local state for every scenario containing it iff it is a spatial slice; when it exists, the local state is independent of how the slice was reached. **Corollary 27 (p. 23)**: local states do not depend on the choice of foliation (“general covariance”); **Theorem 28 (p. 24)** gives the converse in a CJ-universe.
- A **causal category (caucat)** is a symmetric strict *partial* monoidal category with terminal unit, where `A ⊗ B` exists iff both hom-sets `C(A,B)` and `C(B,A)` are disconnected (Def. 31, p. 26), and each object has at least one state. Then (Def. 35, p. 27): `A ⊗ B` existing = “space-like separated”; `C(A,B)` connected and `C(B,A)` disconnected = “A causally precedes B”; both connected = “causally intertwined”. This is a direct algebraic derivation of a causal/spatial vocabulary.

**But the derivation has costs and limits.**
1. The partial tensor axiom is not a theorem of SMC axioms; it is imposed to make local states well-defined. It is a substantive extra condition.
2. Causal precedence defined this way is **not guaranteed transitive**: connectedness of hom-sets need not be preserved by composition. Coecke–Lal explicitly exhibit a three-object “3-loop” caucat where connected morphisms compose to a disconnected one (Example 10, p. 31). So a caucat supplies a directed *precedence graph*, not in general a partial order. Transitivity/acyclicity must be added if “time” is to be a causal order.
3. Compact closure and dagger structure are incompatible with a nondegenerate caucat. **Proposition 36 (p. 28)**: if `A ≅ B` for causally ordered or spacelike-separated objects, then `A ≅ I ≅ B`. **Proposition 39 (p. 28)**: objects with compact structures have disconnected identities; a compact subcategory of a caucat is trivial. **Proposition 40 (p. 29)**: with a dagger functor every object has only one state. CQM structure must be recovered externally by carving from a `†`-SMC with a supplied directed graph (Section 6; Example 10 p. 31, Example 12 p. 32). Compact/dagger data therefore sit outside the causal-category axioms.

### 2.4 Information as operational distinguishability; type fixed by extra laws

In an SMC, states are morphisms `ψ : I → A`, effects are `e : A → I`, and two states are operationally indistinguishable if every effect gives the same scalar. A terminal unit gives a unique effect and hence the no-signaling/unique-effect structure above (Coecke–Lal Thm 17). This is a rigorous derivation of *information as distinguishable by interventions* from composition + effects.

The *kind* of information is not fixed by composition alone:
- A `CDU` category adds natural copy `A → A⊗A`, discard `A → I`, and uniform state `I → A`; stochastic matrices form a CDU category, and **Proposition 3.1** of Jacobs, Kissinger and Zanasi (*Causal inference by string diagram surgery*, arXiv:1811.08338v2; Math. Struct. Comput. Sci., 2019) gives a bijection between Bayesian networks on a DAG `G` and CDU functors `Syn_G → Stoch`. Classical copying is an algebraic addition.
- In compact categories, a *uniform* cloning map (monoidal natural diagonal) is incompatible with nontrivial structure: Abramsky (*No-Cloning in Categorical Quantum Mechanics*, arXiv:0910.2401v2) **Theorem 11 (p. 22)**: if a compact category has uniform cloning, every endomorphism satisfies `f = Tr(f) · id_A`; **Proposition 15 (p. 29)**: compact + uniform deleting is a preorder. Both `Rel ×` and `FdVec` are compact closed (Abramsky p. 11), so compact closure by itself does not separate quantum from relational/classical information.
- Cartesian categories supply natural diagonals and projections automatically; Joyal’s lemma (Abramsky, Prop. 1 p. 5) says a cartesian closed category with a dualizing object collapses to a preorder. So the presence/absence of copying and duality laws, not composition per se, decides whether the information theory is classical, quantum-like, or trivial.

---

## 3. Obstructions and counterexamples

### O1. Interleaving semantics erases causal dependence

In CCS (Milner, *A Calculus of Communicating Systems*, LNCS 92, 1980), the process `a | b` (independent actions) and `a.b + b.a` (a choice between two totally ordered runs) are strongly bisimilar: both have exactly the transitions `--a--> b` and `--b--> a`. Their traces are `{ab, ba}`. Yet their causal structures differ: the first has a concurrent antichain, the second has a choice between two orders. Any interleaving/bisimulation semantics that identifies them cannot recover causal order. True-concurrency semantics must add event structures, causal trees (Darondeau–Degano), or pomsets (Pratt) as extra structure. Van Glabbeek and Goltz’s action-refinement work (*Refinement of actions and equivalence notions for concurrent systems*, Acta Informatica 37 (2001), 229–327; earlier note 1989) makes the obstruction sharp: interleaving equivalences are generally not preserved by action refinement, while linear-time partial-order semantics is; even there, not all partial-order bisimulations are preserved. So the choice of algebraic semantics determines whether “time” survives refinement.

### O2. Symmetric monoidal axioms have no intrinsic dimension or geometry

Selinger’s coherence theorem (Theorem 3.12, p. 17) identifies the equivalence of diagrams with diagram isomorphism (ambient isotopy in 4 dimensions). No 2D/3D metric, distance, dimension, direction, or neighbourhood is an invariant of an SMC; all of these are added by a model (`Vect`, `Cob(n)`, `E_n`-spaces). Moreover, the same SMC axioms admit models with different information theories (`Set`, `Rel`, `Vect`, `Stoch`). The phrase “composition derives space” is defensible only for abstract parallel factorization, not for geometry.

### O3. Operads quotient away tree histories; tree topology is extra data

An operad is a colour set `C` with operations `P(c_1,…,c_n;c)` and associative symmetric substitution (Moerdijk–Weiss, *Dendroidal Sets*, Algebr. Geom. Topol. 7 (2007), 1441–1470, §2, p. 2). The free operad is described by rooted trees with operations decorating vertices, and graft/substitution is composition (Loday–Vallette, *Algebraic Operads*, Springer 2012, Ch. 5, §5.4–5.5, pp. 120–126; Moerdijk–Weiss §3, pp. 4–5: a tree `T` generates an operad `Ω(T)` whose colours are edges and whose generators are vertices). This looks like a causal tree: vertices are events, edges are dependencies, ancestor order is a partial order. **Obstruction:** the operad axioms include associativity, which identifies different parenthesizations, so the particular tree history is not retained in the operad. To retain trees one must pass to the category `Ω` of trees and presheaves (dendroidal sets), i.e. put causal histories back as objects (Moerdijk–Weiss §4, p. 8). Symmetric-group actions are algebraic permutations, not spatial distances; and `E_n`-operads such as the little `n`-cubes operad carry an externally supplied `n`-dimensional geometry of configurations (May, *The Geometry of Iterated Loop Spaces*, LNM 271, 1972). Thus operadic composition alone yields neither durable causal histories nor geometry.

### O4. Trace, compact closure and dagger break acyclicity and direction

Traced monoidal categories axiomatize feedback `Tr^U_{A,B} : C(A⊗U, B⊗U) → C(A,B)` (Joyal–Street–Verity, *Traced Monoidal Categories*, Math. Proc. Cambridge Philos. Soc. 119 (1996), 447–468); compact closed categories carry a canonical trace (Abramsky, §3.5, p. 14). Feedback creates cyclic dependencies incompatible with a global acyclic causal partial order; cups and caps allow bent wires and apparent causal reversal in teleportation (Abramsky, §3.7, p. 19: “apparent reversal of the causal order”). Coecke–Lal’s Propositions 39–40 (pp. 28–29) show the incompatibility in the other direction: compact and dagger structure collapse a nondegenerate causal category to triviality. Hence causal time must exclude or delimit feedback; it is not a consequence of compact tensor structure.

### O5. No definite global causal order from local quantum composition and no-signaling

Oreshkov, Costa and Brukner (*Quantum correlations with no causal order*, Nat. Commun. 3 (2012), 1092; arXiv:1105.4464v3) retain local quantum mechanics in closed laboratories and composition of local processes, but do not assume a global causal structure. Their framework produces positive process matrices `W` satisfying `W ≥ 0` and trace normalization for all local CPTP maps (conditions (4)–(5), p. 4), with probabilities `Tr[W(M_A ⊗ M_B)]`. **Causal separability** is defined as mixtures of processes compatible with `A ≺ B` and `B ≺ A` (Eq. (6), p. 4). They construct a valid causally **non-separable** process (Eq. (7), p. 5) that lets two parties achieve success probability `(2 + √2)/4 > 3/4` on a communication task bounded by `3/4` under any definite causal order (Eq. (8), p. 5). They also show classical local processes are always causally separable (p. 5). **Obstruction:** local composition, tensor products, and no-signaling do not force a definite global causal order. A definite global time/causal order is an additional assumption (causal separability), not a theorem of composable quantum information theory.

### O6. Quantum histories do not recover their underlying causal structure

Markopoulou (*Quantum causal histories*, Class. Quantum Grav. 17 (2000), 2059; arXiv:hep-th/9904009v5) defines a QCH by attaching finite-dimensional Hilbert spaces to events of a supplied causal set and unitary evolution operators between acausal sets (pp. 6–7); reflexivity, antisymmetry and transitivity of the causal order become conditions on the operators (p. 6). This is explicitly a geometry-first construction. In §5.3 (p. 8) she notes that “we get the same acausal poset `A` for many different causal sets” and the operator `E_ab` “does not distinguish the different possible underlying causal sets.” Transitivity of the causal order is described as a strong extra condition, motivated by pointlike events, not derived (pp. 9–10). **Obstruction:** an algebraic quantum history does not uniquely determine its causal geometry; different causal fabrics realize the same compositional quantum data.

### O7. Causal DAGs and interventions are supplied syntax, not algebraic consequences

Jacobs–Kissinger–Zanasi (arXiv:1811.08338v2) show that a Bayesian network over a DAG `G` corresponds to a CDU functor from the free CDU category `Syn_G` to `Stoch` (Prop. 3.1, p. 7), and an intervention `do(A)` is implemented by a diagram-surgery endofunctor `cut_A : Syn_G → Syn_G` (Def. 5.1, p. 10). The causal structure is the chosen DAG/syntax; the algebra supplies a semantics and a calculus for interventions once that structure is given. They explicitly note that in general interventional distributions cannot be computed from observational data alone (p. 1). So this algebraic success does not derive causality from a distribution or from composition alone.

### O8. Dimension is an input to cobordism/TQFT classification

Kock (*Frobenius Algebras and 2D Topological Quantum Field Theories*, LMS Student Texts 59, CUP 2003, **Theorem 3.4.14**, PDF p. 37) proves that `2Cob` is the free symmetric monoidal category on a commutative Frobenius object; equivalently, symmetric monoidal functors `2Cob → Vect` correspond to commutative Frobenius algebras (also Lurie, *On the Classification of Topological Field Theories*, arXiv:0905.0465, Example 1.1.11, pp. 6–7). This is a genuine algebraic derivation of 1+1-dimensional TQFT data from a Frobenius object. But the category `2Cob` already has circles as objects and surfaces as morphisms; the dimension `2` is built into its definition. More generally, `Cob(n)` has closed oriented `(n−1)`-manifolds as objects and `n`-bordisms as morphisms (Lurie, Def. 1.1.1, pp. 2–3), and the framed cobordism hypothesis (Lurie, Thm. 2.4.6, p. 44) classifies symmetric monoidal functors `Bord_n^fr → C` by fully dualizable objects of `C`. **Obstruction:** the theorem is a classification of representations of an already supplied `n`-dimensional bordism category; it does not derive `n`, let alone a metric or Lorentzian signature, from an algebra of composition. `n` is an input parameter.

---

## 4. What survives as a derivation, and at what price

### 4.1 A conditional reconstruction theorem (the positive core)

From a symmetric monoidal category with extra structure one can recover:

1. **A partial temporal order.** If one adds a symmetric independence relation (trace monoid) or a causal net/event structure, the dependence closure of sequential composition is a labelled poset; its linear extensions are schedules, not a canonical time. For an SMC, a caucat adds a terminal unit and partial tensor; then “A causally precedes B” is definable as connectedness of `C(A,B)` with disconnectedness of `C(B,A)`. This yields a directed precedence graph; transitivity is an additional axiom, and compact/dagger structure must be excluded.
2. **A parallel/spatial factorization.** The tensor product/internal hom of an SMC gives a notion of simultaneous independent systems; bigraphs refine this to a forest of places plus a hypergraph of links. Causal categories identify “space-like separated” with the existence of the partial tensor. None of this yields a metric, dimension, or continuum.
3. **An operational information notion.** Distinguishability by effects, uniqueness of the deterministic effect (no-signaling), availability of cloning/discarding, and compact/dagger duality are all algebraically definable. Their combination determines whether the resulting information theory is classical, quantum-like, relational, or trivial; composition alone does not.

Thus the correct form of “emergence” here is **conditional reconstruction**, not unconditional derivation:
- *Intrinsic to composition + explicit dependence/partial-tensor axioms:* causal partial order (or precedence graph), parallel factorization, operational distinguishability.
- *Supplied by the model/signature:* the independence relation `D`, the choice of DAG `G`, the geometry of bigraph nesting/linking, the manifold dimension `n` in `Cob(n)`, and the `n` in `E_n`.
- *Not obtained:* metric, dimension from pure SMC axioms, Lorentzian signature, definite global causal order in general quantum composition, and any dynamical law or generativity.

### 4.2 Minimal extra axioms for a “compositional spacetime” program

A rigorous successor theorem would need at least:
- **(A1) Independence/dependence structure** on sequential generators, or an event structure with conflict, to convert words into causal posets; otherwise interleaving collapses causal dependence (O1).
- **(A2) Acyclicity / no-feedback** (or a controlled directed trace) plus transitivity of precedence, to obtain a partial order from a caucat’s precedence graph (Coecke–Lal Example 10 shows transitivity fails otherwise).
- **(A3) Terminal unit + environment + causal consistency** (Coecke–Lal Thm 17) to get unique effects/no-signaling and local states on spatial slices; these are physically motivated extra axioms, not SMC theorems.
- **(A4) Partiality of tensor** (`A⊗B` exists iff `A,B` disconnected) to make “space-like separation” intrinsic and local states foliation-independent (Thm 25, Cor. 27).
- **(A5) A geometric datum** — a local dimension function, a metric/resource cost, or a bordism structure — because SMC coherence provides none (O2, O8).
- **(A6) Dynamics** — reaction rules, string-diagram surgery, or rewriting — because composition alone gives kinematic configurations, not generativity (Milner bigraph dynamics; Jacobs–Kissinger–Zanasi interventions).

Each axiom is independently testable: dropping it yields a specific counterexample or collapse (trace monoid with `D=∅`; interleaving CCS; caucat 3-loop; compact/dagger collapse; process-matrix violation; QCH non-identifiability).

---

## 5. Assessment for the central question

**Answer to J2.** The distinction between space, time, and information does **not** emerge from an algebra of composition alone. It emerges *conditionally*:
- **Time** emerges as a causal *partial order* (or directed precedence graph) only after adding a dependence relation or event structure plus acyclicity/transitivity; it is never a unique global clock. Interleaving process algebras cannot recover it, and compact/traced structures destroy it unless excluded.
- **Space** emerges only as abstract parallel factorization/tensor independence, or as bigraph place/link structure supplied by a signature; it is combinatorics, not geometry. The planar string-diagram “space” is a presentation whose equivalence is ambient isotopy in 4 dimensions.
- **Information** emerges as operational distinguishability and no-signaling/local-state constraints, but whether it is classical, quantum-like, relational, or trivial depends on additional copying/discarding/duality laws, and no quantitative information measure follows from composition.

This is a **boundary result**, not a negative one: it identifies exactly which algebraic additions are load-bearing and suggests a principled route to a “compositional spacetime” — a caucat-like partial monoidal structure with explicit dependence, acyclicity, and geometric axioms. It also sharpens the pressure on the central question from `DIRECTION.md`: coherent, extended, generative computation requires not only composition but *persistent, dynamic reconfiguration* (bigraph reactions, diagram surgery) whose compatibility with causal partial order and spatial locality is still largely unproved. The next decisive step is to formulate and model-check a nondegenerate causal category with dynamics, testing whether persistence/repair/generativity can be defined invariantly across its realizations.

---

## 6. References (checked primary sources)

- S. Abramsky, *No-Cloning in Categorical Quantum Mechanics*, arXiv:0910.2401v2 (2012); in *Semantic Techniques in Quantum Computation*, CUP. Theorem 11 p. 22; Prop. 15 p. 29; Prop. 1 p. 5; Prop. 3 p. 7; §3.5 p. 14; §3.7 p. 19.
- J. Baez and J. Dolan, *Higher-Dimensional Algebra and Topological Quantum Field Theory*, J. Math. Phys. 36 (1995), 6073–6105; arXiv:q-alg/9503002.
- B. Coecke and R. Lal, *Causal categories: relativistically interacting processes*, arXiv:1107.6019v1 (2011); Found. Phys. 43 (2013), 458–501. Thm. 17 p. 16; Thm. 25 pp. 21–22; Cor. 27 p. 23; Thm. 28 p. 24; Def. 31 p. 26; Def. 35 p. 27; Props. 36, 39 p. 28; Prop. 40 p. 29; Ex. 10 p. 31.
- P. Darondeau and P. Degano, *Causal trees: interleaving + causality* (1990); and *Event structures, causal trees, and refinement* (1990).
- V. Diekert and A. Muscholl, *Trace Theory* (2011), http://www2.informatik.uni-stuttgart.de/fmi/ti/veroeffentlichungen/pdffiles/DiekertMuscholl2011.pdf; V. Diekert and G. Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995.
- B. Jacobs, A. Kissinger and F. Zanasi, *Causal inference by string diagram surgery*, arXiv:1811.08338v2 (2019); Math. Struct. Comput. Sci. (2019). Def. 2.1 p. 5; Prop. 3.1 p. 7; Def. 5.1 p. 10.
- A. Joyal and R. Street, *The Geometry of Tensor Calculus, I*, Adv. Math. 88 (1991), 55–112; Thm. 2.3 (coherence for symmetric monoidal categories, as cited in Selinger Thm. 3.12).
- A. Joyal, R. Street and D. Verity, *Traced Monoidal Categories*, Math. Proc. Cambridge Philos. Soc. 119 (1996), 447–468.
- J. Kock, *Frobenius Algebras and 2D Topological Quantum Field Theories*, LMS Student Texts 59, CUP, 2003; Theorem 3.4.14 (PDF p. 37).
- C. Krattenthaler, *The theory of heaps and the Cartier–Foata monoid*, expository note, https://mat.univie.ac.at/~kratt/artikel/heaps.pdf; Def. 2.2 and §3, pp. 2–5 (after Viennot and Cartier–Foata).
- L. Lamport, *Time, Clocks, and the Ordering of Events in a Distributed System*, Commun. ACM 21(7) (1978), 558–565.
- J.-L. Loday and B. Vallette, *Algebraic Operads*, Grundlehren der mathematischen Wissenschaften 346, Springer, 2012; Ch. 5, §5.4–5.5, pp. 120–126.
- J. Lurie, *On the Classification of Topological Field Theories*, arXiv:0905.0465 (2009/2010). Def. 1.1.1 pp. 2–3; Ex. 1.1.11 pp. 6–7; Thm. 2.4.6 p. 44.
- F. Markopoulou, *Quantum causal histories*, Class. Quantum Grav. 17 (2000), 2059; arXiv:hep-th/9904009v5. §4 pp. 6–7; §5.3 p. 8; §6 pp. 9–10.
- J. P. May, *The Geometry of Iterated Loop Spaces*, Lecture Notes in Mathematics 271, Springer, 1972.
- R. Milner, *A Calculus of Communicating Systems*, Lecture Notes in Computer Science 92, Springer, 1980.
- R. Milner, *Bigraphs and Their Algebra*, Electron. Notes Theor. Comput. Sci. 209 (2008), 5–19; pp. 7–15. Also *Pure Bigraphs: Structure and Dynamics*, Math. Struct. in Comput. Sci. 16 (2006), 61–122; *The Space and Motion of Communicating Agents*, CUP, 2009.
- I. Moerdijk and I. Weiss, *Dendroidal Sets*, Algebr. Geom. Topol. 7 (2007), 1441–1470; arXiv:math/0701293. §2 p. 2; §3 pp. 4–5; §4 p. 8.
- M. Nielsen, G. Plotkin and G. Winskel, *Petri nets, event structures and domains, Part I*, Theoret. Comput. Sci. 13(1) (1981), 85–108; pp. 88–99.
- O. Oreshkov, F. Costa and Č. Brukner, *Quantum correlations with no causal order*, Nat. Commun. 3 (2012), 1092; arXiv:1105.4464v3. Conditions (4)–(5) p. 4; Eq. (6) p. 4; Eqs. (7)–(8) p. 5; classical processes p. 5.
- P. Selinger, *A Survey of Graphical Languages for Monoidal Categories*, arXiv:0908.3347; in *New Structures for Physics*, LNCS 813, Springer, 2011. Thm. 3.1 p. 6; Thm. 3.12 p. 17.
- R. van Glabbeek and U. Goltz, *Refinement of actions and equivalence notions for concurrent systems*, Acta Informatica 37 (2001), 229–327; preliminary note (1989).
- X. G. Viennot, *Heaps of pieces, I: Basic definitions and combinatorial lemmas*, in *Combinatoire énumérative*, Lecture Notes in Mathematics 1234, Springer, 1986, pp. 321–350.
