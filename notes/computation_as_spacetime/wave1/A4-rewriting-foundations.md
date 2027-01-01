# A4 — Rewriting Foundations: Local Computation Without Coordinates or Global Time

*Wave 1 report, Program A4 (Computation as Spacetime). Scope: graph rewriting, string diagrams, and combinatorial foundations for local computation without a supplied coordinate system, spatial dimension, or global clock.*

---

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question (from `DIRECTION.md`).** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? This lane asks that question at the level of local rewrite structure: what is the minimum syntax/ontology of local replacement, what is the right notion of an extended causal history, and which locality, finiteness and degree conditions are load-bearing rather than accidental?
2. **Alternative explanations and competing formulations.** (i) Rewrite systems versus derivations: a rule system generates a family of histories, while a derivation or an unfolding is itself the extended object. (ii) Event structures (conflict plus enabling) versus pure partial orders or causal sets. (iii) Algebraic graph rewriting (DPO/adhesive) versus Petri nets, string-diagram/prop rewriting, 2-polygraphs and hypergraph rewriting. (iv) A single-history fabric versus a multiway branching fabric. (v) Syntactic admissibility versus dynamical/organizational meaningfulness. Assumptions: discrete, finite-interface events; no supplied metric, coordinates, global time or foliation; graph/incidence distance is used only when explicitly declared as a specialization.
3. **Advance, boundary result, failure.** A conceptual advance would be a clean minimal formal spine in which “extended causal history” is definable without coordinates or global time, together with sharp distinctions between persistence, generativity and coherence. A boundary result is a finite/infinite example or obstruction that rules out a tempting sufficiency claim (e.g. locality + finite degree ⇒ meaningful computation, or confluence ⇒ causal invariance). A failure would be either a merely syntactic criterion claimed to separate meaningful from arbitrary rewriting, or a conflation of state sequences with causal histories.
4. **Avoiding degeneracy.** The report does not count theorems, examples or formalizations as progress in themselves. The load-bearing outputs are the separations: read/write dependence versus overlap; process/event structure versus state sequence; order-local finiteness versus graph valency; syntactic admissibility versus dynamical generativity. No single scalar is proposed for “organization”.
5. **Unresolved / redirection.** The biggest unresolved question is what dynamical predicate on the admissible class captures *coherent, sustained generativity* rather than mere unbounded production or periodicity. The findings here should redirect the next objective toward concrete operational tests on local rewrite systems (persistent substructures, interventions, repair, accumulation), not further refinements of the syntactic core. Physical lifts (Lorentz covariance, gravity) are flagged as conditional and are not success conditions.

---

## 1. Summary verdict

A coordinate-free local rewrite foundation is available and quite minimal:

- **States** can be finite labelled hypergraphs (or simpler resource configurations); **rules** are finite spans `L ← K → R`; **steps** are double-pushout (DPO) derivations in an adhesive category.
- **Causal histories** should not be identified with state sequences. A derivation gives a finite **process** (an occurrence grammar): an event is a rule occurrence, and the causal relation is a well-founded asymmetric conflict determined by production, preservation and disabling, not by sequential order. Process semantics is canonical up to switch equivalence of independent steps (Baldan–Corradini–Heindel–König–Sobociński 2006, Definition 20 and Theorem 25; cf. Nielsen–Plotkin–Winskel 1981; Winskel 1987).
- For **branching** rewriting, a single partial order is insufficient: general/stable event structures (consistency + enabling, or conflict + causal dependency) are needed; an event may be enabled by alternative predecessors, so no global causal poset exists (Winskel 1987, Examples 1.1.7 and 1.2.2, Definition 1.2.5). A rewrite system alone therefore specifies a **family** or **unfolding** of histories, not one fabric.
- String diagrams modulo symmetric monoidal structure are combinatorially typed hypergraphs; diagram rewriting is exactly **convex DPO** hypergraph rewriting (Bonchi–Gadducci–Kissinger–Sobociński–Zanasi 2016, Definitions 5.1, 5.4, 5.5 and Theorem 5.6). They give a coordinate-free compositional syntax, but a diagram is a morphism, not a temporal history; histories are 2-cells/derivation diagrams, and coherence is a 3-dimensional question.
- Finite local syntax does **not** guarantee finite coherence. Squier's theory gives finite convergent 2-polygraphs whose spaces of derivations have finite homotopy bases, but also finitely presented monoids with decidable word problems and **no** finite convergent presentation; one example is even left-FP3 but not of finite derivation type (Guiraud–Malbos 2018, §§4–6). Thus finite local rules can generate a derivation/history space that provably has no finite local coherence law.
- There is **no syntactic boundary** separating arbitrary from computationally meaningful rewriting. Local bounded-degree systems include period-2 cycles, pure duplication trees, and universal systems (Rule 110; string/hypergraph rewriting). Additional sharp obstructions exist (finite-state collapse, nonlocal disconnected redexes, lack of causal coherence, P/T-net decidability), but meaningfulness remains a dynamical/organizational predicate.

---

## 2. Minimal local rewrite structure

### 2.1 A formal spine

Fix a finite signature `Σ`. A **state** is a finite `Σ`-labelled directed hypergraph (or a finite graph, as a special case), taken up to isomorphism. A **local rule** is a span

```
L ←--a-- K --b--> R
```

with `a`, `b` monomorphisms and `L`, `K`, `R` finite. A **step** `G ⇒ H` applies a rule at a matching `m : L → G` by constructing the two pushouts of the DPO diagram

```
L ← K → R
|    |    |
v    v    v
G ← D → H
```

in the adhesive category of `Σ`-hypergraphs. This is the standard DPO formulation: `K` is the preserved interface, `L \ K` is deleted, `R \ K` is created, and the pushout-complement condition enforces the no-dangling-edge condition (Baldan et al. 2006, Definitions 3–4; Lack–Sobociński 2005).

A **derivation** is a finite sequence of direct derivations with their witness diagrams. It is already an *extended object*: each step is placed in a 2-dimensional diagram recording which items are preserved, created and deleted.

This spine assumes **no** coordinates, **no** global clock, **no** metric and **no** preferred spatial dimension. It assumes only finite combinatorial incidence. A global time presentation, if desired, is a choice of linearization (a total order on independent events), not part of the fabric.

### 2.2 Events, provenance, and causal order

An **event** is an occurrence of a rule in a derivation, not a rule name. Occurrence identity is what lets two applications of the same rule be distinct causal events.

The correct direct causal relation is read/write dependence, not mere overlap. In the DPO/process framework (Baldan et al. 2006, Definition 7 and Definition 11), for rule occurrences `p`, `q`:

- `p` directly **causes** `q` (`p < q`) if some part of `q`'s left-hand side is produced by `p` and not merely preserved by `p`: `R_p ∩ L_q ⋠ K_p`.
- `p` **disables** `q` if `p` deletes something `q` needs: `L_p ∩ L_q ⋠ K_q`.
- **Asymmetric conflict** is `↗ = <⁺ ∪ (disables \ id)`. In an occurrence grammar (one occurrence per rule, acyclic `↗`, no forward/backward conflict), the events of a process are partially ordered by `↗`; every linearization respecting it is a valid firing sequence (Baldan et al., Definition 12 and Theorem 19).

This is sharper than “input of the second event has non-trivial overlap with output of the first” (the pragmatic gloss in Gorard 2020, Definition 4). Overlap with a *preserved* item does not make the earlier event a cause: the second event was already enabled without it. Danos et al. (2012, §5, p. 282) make exactly this point: two consecutive rule applications are **sequential-independent** if they overlap only on their preserved parts; the causal partial order is then obtained as “always occurs after, under any sequence of permutations of consecutive independent rule applications”. Their “Mazurkiewicz compression” is state-dependent Mazurkiewicz equivalence.

**Proposition 1 (finitary past; elementary).** *In a finite-interface local rewrite system starting from a finite state, every event in a finitary derivation has finitely many causal predecessors; the resulting causal order is well-founded and order-locally finite (every interval `[e,e']` is finite).*

*Sketch.* A step's match is a finite mono `L → G` and `L`, `K`, `R` are finite. Every item in the match is either in the finite start state or produced by an earlier event. A finite set of items has finitely many producing events. Induct on derivation rank: immediate causes are finite, and each has finite ancestry. Intervals lie in a finite past. This is precisely the order-local finiteness of a causal set (finite intervals; Surya 2019), but derived from local rewriting rather than assumed.

### 2.3 Event structures: conflict and disjunctive causation

A pure partial order of events is not general enough for local rewriting. Winskel's event structures are triples `(E, Con, ⊢)` where `Con` is a consistency predicate on finite subsets and `⊢` an enabling relation; a configuration is a consistent, secured set of events (Winskel 1987, Definitions 1.1.1–1.1.2). Two features matter:

1. **Conflict.** Events competing for the same resource are inconsistent (`{e, e'} ∉ Con`): a single history cannot contain both (Winskel, Example 1.1.5). A rewrite system with choices therefore has a *branching* set of histories, not one global event order.
2. **Disjunctive enabling.** In Winskel's parallel-switch example, an event `b` is enabled either by `0` or by `1`; `{0,1,b}` is a configuration, but `b` has no unique minimal cause (Winskel, Example 1.1.7). Stable event structures recover a partial order of causal dependency **within each configuration**, not globally (Winskel, Definition 1.2.5, Proposition 1.2.6, Example 1.2.7).

Consequences for this program:

- The minimal extended causal object for arbitrary local rewriting is a **general or stable event structure** (or an occurrence-net unfolding), not necessarily a poset.
- A “fabric” that includes *everything that happens* must include alternatives (conflict) as well as concurrent events. Whether one takes the fabric to be one conflict-free configuration or the full branching structure is a modeling decision that must be made explicit.
- In DPO process theory, occurrence grammars are deterministic (no forward or backward conflict); non-deterministic rewriting is represented by a set of processes or a full unfolding, not by a single occurrence grammar (Baldan et al. 2006, Definitions 12 and 20).

### 2.4 Fabric versus state; irreversibility is not loss from the fabric

The program charter distinguishes the entire causal fabric from what an embedded observer can access. Rewriting semantics makes this concrete. A state-based trajectory deletes items; the process/occurrence semantics retains the deleted items as past conditions and event occurrences. König et al. (2006, pp. 7–8) formulate an “unraveled” graph transition system in which item names are never reused and the union of all state graphs is a well-defined graph; this preserves identities of deleted items.

Thus:

- Irreversible erasure does **not** remove events from the extended fabric; it removes the item from future accessibility. Preservation of causal history is not the same as reversibility, injectivity, conservation of information, or recoverability of inputs.
- A process or unfolding is a candidate for the mathematical fabric; an observer's accessible state sequence is a coarse-graining or a linearization of it.

---

## 3. Coordinate-free diagrammatic and higher-dimensional foundations

### 3.1 String diagrams and hypergraph rewriting

String diagrams are the graphical syntax of symmetric monoidal categories (SMCs). Joyal–Street (1991) made them rigorous via topological isotopy; Selinger (2011) surveys when diagrammatic reasoning is sound and complete. The important point for this lane is that no planar coordinates or supplied spacetime are needed: a diagram is specified by combinatorial connectivity.

Bonchi et al. (2016) give the precise combinatorial account:

- String diagrams modulo SMC laws correspond to a class of typed hypergraphs, “Frobenius termgraphs” (Sections 3–4).
- With a chosen special Frobenius structure (equivalently, compact-closed/self-dual bending), unrestricted DPO rewriting of these hypergraphs matches rewriting in the corresponding SMC (Theorem 4.6).
- Without Frobenius, ordinary DPO is unsound as diagram rewriting. One needs a **convex matching** (the match contains every path between matched nodes; Definition 5.4) and a **boundary complement** (Definition 5.1; unique when it exists, Proposition 5.2). A step satisfying both is a **convex DPO step** (Definition 5.5).
- **Theorem 5.6:** for any rewriting system `R` on the free SMC `S_Σ`, `d ⇒_R e` iff `Φ(⌜d⌝) ⇛_{Φ(⌜R⌝)} Φ(⌜e⌝)` — a one-to-one correspondence between diagram rewriting modulo SMC laws and convex DPO hypergraph rewriting. `⇛` is the restricted relation of Definition 5.5.

So the combinatorial foundation exists. But two caveats are central:

1. **A diagram is a morphism, not a history.** The vertical direction of a string diagram is compositional nesting, not a global time. A rewrite is a 2-cell; a *history* is a derivation diagram. Causal order requires the extra occurrence/provenance structure of §2.
2. **The most permissive algebra is not the causal one.** Special Frobenius structure gives compact closure: cups and caps (`n+n → 0`, `0 → n+n`) allow bending wires (Bonchi et al., Section 2, eq. (3)). Such diagrams are correlations/processes in a compact-closed category, not acyclic causal histories. Convexity is precisely the additional soundness condition needed to prevent spurious matches where a path leaves the match and re-enters it (Bonchi et al., Example 5.3). For a causal fabric one should therefore not automatically import compact-closed or traced structure; an acyclicity/feedback-free restriction is needed.

### 3.2 Polygraphs, derivations as 2-cells, and Squier's obstruction

Higher-dimensional rewriting makes the “history as extended object” idea explicit: a 2-polygraph presents generators and directed rewrite rules (2-cells); a derivation is a 2-cell in the free 2-category. A 3-cell witnesses an equivalence between parallel derivations. A **coherent presentation** is one whose 3-cells compare all parallel derivations; a **homotopy basis** is a set of 3-cells making the presentation complex aspherical.

Squier's theory (surveyed in Guiraud–Malbos 2018):

- **Theorem 4.3.2** (after Squier–Otto–Kobayashi, Theorem 5.2): for a convergent 2-polygraph, the 3-cells associated with its critical branchings form a homotopy basis.
- **Theorem 4.3.3** (after SOK, Theorem 5.3): every monoid admitting a finite convergent presentation is of **finite derivation type** (FDT).
- **Theorem 4.2.3** (after SOK, Theorem 4.3): FDT is an invariant of the presented monoid (independent of finite presentation).
- **Theorem 5.3.5** (after Squier 1987, Theorem 4.1): a finite convergent presentation implies homological type left-FP3.
- The converse implications fail. For `k ≥ 2`, Squier's monoids `S_k` are finitely presented with decidable word problem but are not left-FP3, hence admit no finite convergent presentation for any finite generating set (Guiraud–Malbos §1 and §6). The monoid `S_1` is finitely presented with decidable word problem and left-FP3, but not FDT, hence also admits no finite convergent presentation.

**Obstruction.** Finite local 2-dimensional rewrite data need not have a finitely generated coherence law. One can have a finitely specified, decidable local equivalence whose canonical derivation space requires infinitely many independent 3-cells; there is no finite complete oriented local rewrite system and no finite homotopy basis. In the language of this program: **finite local interaction syntax does not imply a finitely coherent extended history structure.** The space of histories modulo interchange is an independent mathematical object from the local rules.

This is the strongest known boundary result found in this lane between “minimal local rewrite” and “globally coherent generative structure”. It is a boundary result, not a refutation of the local-rewrite programme: the infinite coherence structure may itself be the correct extended object.

---

## 4. Infinitude, locality, degree: sharp constructions and obstructions

### 4.1 Two different finiteness conditions

Local rewriting suggests two distinct notions that are easily conflated:

- **Order-local finiteness:** every causal interval `[e,e']` is finite; every event has a finite causal past. This is the causal-set condition (Surya 2019, abstract and §2). Proposition 1 gives it for free from finite-interface rewriting started from a finite state.
- **Bounded graph valency:** the underlying state graph (or causal event graph) has uniformly bounded degree. This is much stronger and is not implied by order-local finiteness. Bounded valency is also not necessary for universality (Rule 110 has degree 2) and is in tension with exact Lorentz invariance under sprinkling (BHS).

There is also **bounded interface** (`|L|, |K|, |R| ≤ k`) and **bounded interaction radius**. These can come apart.

### 4.2 Radius, nonlocality, and duplication

**Proposition 2 (connected bounded redex ⇒ bounded radius; elementary, for graphs).** *Suppose rules have `|L| ≤ k` and the left-hand side `L` is connected. Then any match of `L` in a state graph has diameter at most `k−1` in graph distance, independent of the ambient graph's degree or size. Hence the input to a single event lies within a bounded-radius connected region. If `R` is also connected and bounded, the output does.* Proof: a connected graph on at most `k` vertices has diameter at most `k−1`; graph distance is intrinsic to the state graph.

**Sharp caveat: finite pattern ≠ local influence.** Take the DPO rule with `L = {u, v}` (two vertices, no edge), `K = L`, and `R` adding an edge between `u` and `v`. Its interface is finite and its pattern has size 2, yet a match may send `u` and `v` to vertices at arbitrary distance `d`. One event then merges two arbitrarily distant lineages and creates a shortcut edge of length 1. Bounded size and finite interface do not imply bounded locality. To obtain a rule that is local in an intrinsic sense, one must require each rule's left pattern to be connected (or every component to overlap the interface within a bounded-diameter common subobject), or explicitly supply a metric/neighborhood relation. Without that, “local rewriting” is an algebraic finiteness condition, not a causal-locality condition.

**Pure duplication: bounded immediate valency, unbounded width.** Consider the token/hyperedge rule

```
x  →  x₁ x₂
```

(one item consumed, two produced, empty interface). Starting from one token, the unique derivation process is the full infinite binary causal tree: every event has one predecessor and two immediate successors; every interval is finite; all events at the same depth are independent. This system is local, deterministic, order-locally finite, and its process is unique up to switch equivalence. Yet it has unbounded frontier width and no persistent structured object; it is pure proliferation. It shows:

- **Generativity (unbounded production) ≠ coherent computation.** A fabric can generate unboundedly much structure without any persistent role, memory or computation.
- **Bounded immediate event degree does not imply bounded future branching.** If one requires bounded valency of the *causal graph*, each event has degree 3 here, yet one ancestor has exponentially many descendants. If one requires bounded lightcone width, duplication must be forbidden or globally bounded.
- **Read/preserve vs produce:** bounded event degree also requires care even without duplication. A preserved (read-only) item can be read by arbitrarily many later events, giving an event unbounded out-degree. Bounded causal valency needs a linear/affine use condition on produced items, not merely bounded rule size.

### 4.3 Finite-state collapse and the unbounded-state requirement

**Proposition 3 (finite-state obstruction; elementary).** *If a local rewrite system has a finite set of states (up to isomorphism) — for example, a finite labelled graph with a fixed number of vertices, fixed finite alphabet and bounded item multiplicity — then no infinite run can visit unboundedly many distinct states. Every deterministic run is eventually periodic. A nondeterministic system has a finite transition graph, so an infinite run repeats states, and the set of reachable states is finite; it cannot implement unbounded memory or open-ended state generation.*

Proof: pigeonhole. For deterministic systems the state sequence is eventually periodic; for nondeterministic systems the reachable transition graph is finite (branching labels/choices can vary, so individual runs need not be periodic in event labels, but the state space is finite).

This is the cleanest necessary condition: **open-ended generative computation requires an unbounded (infinite or growing) configuration space**, whether by an infinite fabric, unbounded length/width, or unbounded local memory. It does not tell us whether the unbounded space does anything interesting. A period-2 cycle (`x→y`, `y→x`) has an infinite causal chain but a two-state space: **infinite causal history ≠ generativity**; it persists by cycling without accumulating structure.

### 4.4 Bounded degree does not prevent universality; the right threshold is expressive local tests

- **Rule 110.** Cook (2004) proves that elementary cellular automaton Rule 110 is computationally universal, by encoding a cyclic tag system. It has two symbols, nearest-neighbor radius 1, and degree 2 on an infinite 1D tape. Hence bounded degree, finite alphabet and bounded local rule size do **not** obstruct universality. (Its standard presentation supplies a lattice and synchronous time; it is an upper-bound witness for local rules, not a coordinate-free construction. Removing the supplied schedule while preserving universality requires an asynchronous or graph-rewriting encoding.)
- **String and hypergraph rewriting.** Finite semi-Thue systems are essentially local string rewrite systems; their word problem is undecidable (Post 1947; Markov 1947, as cited in Guiraud–Malbos 2018, §1). Graph grammars are Turing complete because they can simulate string rewriting (Baldan–Corradini–König–Lluch Lafuente 2006, p. 3), and context-dependent fusion grammars — hypergraph rewriting with positive/negative context conditions — can simulate Turing machines and generate all recursively enumerable string languages (Lye 2019, abstract). Thus unbounded state + local structured pattern rewriting is enough for universality.
- **Petri-net threshold.** Ordinary place/transition (P/T) Petri nets are the minimal flat local rewrite model: tokens in places, transitions consuming/producing fixed finite multisets. Their reachability problem is decidable (Mayr 1984; Kosaraju 1982). Hence they are not Turing complete in the standard halting-reduction sense, even though they have unbounded state. Adding **inhibitor arcs** (zero-testing) yields universal nets (Ivanov–Pelz–Verlan 2013, abstract and constructions; historical source Hack 1976). So unbounded state plus finite local rules is not sufficient for universality: the *kind of local test* (zero test / pattern context) matters. Graph structure supplies such tests structurally through pattern matching and negative context.

**Conclusion.** The local/degree conditions that matter are not “finite degree” in isolation. The sharp structural distinctions are: (i) order-local finiteness (automatic from finite interface), (ii) bounded interaction radius (needs connected bounded redexes or an explicit metric), (iii) bounded valency/width (needs controlled use/duplication), (iv) unbounded configuration space (necessary for open-ended computation), and (v) expressive local tests (pattern context, zero tests) for universality.

### 4.5 Lorentzian lift: finite valency versus local causal order

Bombelli–Henson–Sorkin (2009, Theorem 1) prove that in dimensions `n > 1` there is no measurable Lorentz-equivariant map from Poisson sprinklings of Minkowski space to spacetime directions (even locally), because the Lorentz group is non-compact and the hyperboloid has no invariant probability measure. Corollary: there is no way to associate a finite-valency graph to a sprinkling consistently with Lorentz invariance; selecting finitely many neighbors would pick out a preferred direction. Causal sets survive because their order can remain locally finite in the order sense (finite intervals) while having infinite valency.

This is a conditional physical lift, not a premise of the general theory: if a fabric is required to recover Lorentz invariance from a sprinkling/continuum correspondence, then bounded graph valency is excluded, while order-local finiteness (Proposition 1) is compatible. It is a sharp caution against silently identifying “locally finite causal history” with “bounded-degree state graph”.

### 4.6 Summary table of sharp finite/infinite examples

| # | System (finite rules unless noted) | Extended history / behaviour | Lesson |
|---|---|---|---|
| 1 | `a→b`, `b→c`, `a→c` | Terminating, confluent (unique normal form `c`); derivations to `c` have 1 vs 2 events, so causal graphs differ | **Confluence ≠ causal-history invariance** |
| 2 | `a→b`, `a→c` | Not confluent; each terminal path has one event, so causal graphs are isomorphic (weak causal invariance, Gorard Def. 9) | **Weak causal invariance ≠ confluence**; no unique fabric without conflict/unfolding |
| 3 | `x→y`, `y→x` | Unique infinite alternating causal chain; two-state space | **Infinite history ≠ generativity**; persistent without accumulation |
| 4 | `x→x₁x₂` | Unique infinite full binary causal tree; locally finite; immediate degree (1 in, 2 out); unbounded width | **Pure generativity ≠ coherent computation**; bounded valency does not bound width |
| 5 | `{u,v} → {u,v} + edge(u,v)` | Rule size 2, disjoint LHS; matches at arbitrary distance; one event links distant lineages | **Bounded interface ≠ intrinsic locality** |
| 6 | Finite graph, fixed vertices, finite labels | Finite state space; deterministic runs eventually periodic; nondeterministic reachable graph finite | **Open-ended generativity requires unbounded state space** |
| 7 | Rule 110 on infinite 1D tape | Universal (Cook 2004); degree 2, radius 1 | **Bounded degree/local size do not obstruct universality**; standard presentation supplies lattice/time |
| 8 | P/T nets vs inhibitor nets | P/T reachability decidable (Mayr; Kosaraju) ⇒ not Turing complete; inhibitor arcs universal (Ivanov et al.) | **Unbounded state is not sufficient; local test structure matters** |
| 9 | Squier's `S_k` (`k≥2`), `S_1` | Finitely presented, decidable word problem; no finite convergent presentation; `S_1` is left-FP3 but not FDT | **Finite local 2D syntax need not have finite 3D coherence** |
| 10 | Poisson sprinkling + BHS theorem | No equivariant direction map; no finite-valency graph equivariantly attached; causal sets remain order-locally finite | **Bounded graph valency conflicts with exact Lorentz invariance under sprinkling** (conditional lift) |

---

## 5. The boundary between arbitrary rewriting and computationally meaningful fabrics

### 5.1 A rewrite system is not a fabric

A rewriting system generates derivations. Each complete derivation yields a process (occurrence grammar); the collection of all derivations from a state is a multiway structure/unfolding with conflicts. Only the derivation/process (or an explicitly defined unfolding) is an extended causal object. A state-transition relation by itself does not specify which history occurred.

This distinction exposes two independent notions that are often conflated:

- **Confluence** (Church–Rosser): any two descendants of a state have a common descendant (Gorard 2020, Definitions 7–8; standard rewriting theory).
- **Causal invariance:** the causal graphs generated by different update paths are all eventually isomorphic (Gorard 2020, Definition 9).

Under these stated definitions they are logically independent:

- **Causal invariance without confluence:** rules `a→b`, `a→c`, start `a`. Both paths terminate after one event; their causal graphs are one-vertex DAGs, hence isomorphic. But `b` and `c` are distinct normal forms with no common descendant. So the system is not confluent, yet satisfies Definition 9. (This is noted in the literature on causal invariance as well; it contradicts the claim in Gorard 2020, §2.2, that confluence is necessary for causal invariance, under the definitions given.)
- **Confluence without causal invariance:** rules `a→b`, `b→c`, `a→c`, start `a`. Every derivation ends at `c`, so the system is globally confluent. But the direct derivation has one event and the two-step derivation has two events; their causal DAGs are not isomorphic. So causal invariance fails.

Therefore:

1. Endpoint uniqueness does not imply history uniqueness. If one wants a fabric whose history is determined by its state, one needs a **history-invariance** condition strictly stronger than confluence: all maximal derivations from a state yield switch-equivalent processes (same process up to isomorphism). Local DPO guarantees process uniqueness **relative to a fixed derivation** (Baldan et al. Theorem 25), not across different rule choices.
2. Conversely, if the system is branching, the honest extended object is an event structure/unfolding with conflict (or a multiway causal graph whose vertices are causally inequivalent event occurrences), not one causal DAG. The multiway DAG records alternatives; it should not be silently called one causal history.

### 5.2 Admissibility conditions versus dynamical meaningfulness

The following are candidate **structural admissibility** conditions for a fabric that could support meaningful local computation. They are necessary or clarifying, not a definition of meaning.

- **A1. Effective finite presentation.** Finite signature and finite rule scheme; matching on finite states is decidable (DPO with finite patterns). This excludes non-computable transition relations and rules with infinite description. Note that reachability in the generated system may still be undecidable (semi-Thue word problem; graph grammars simulate string rewriting).
- **A2. Finite interface and provenance.** Each step has finite left/right pattern and finite interface; events are occurrences with provenance. This yields Proposition 1 (finitary past).
- **A3. Intrinsic locality of influence.** Each rule's left pattern is connected (or bounded-diameter relative to a declared intrinsic neighborhood relation). This excludes the unbounded-diameter jump of example 5.
- **A4. Controlled production/use.** Bounded production per event and (for bounded causal valency) linear/affine use of produced items; otherwise duplication yields unbounded width or read-only broadcasting yields unbounded out-degree.
- **A5. Explicit causal semantics.** Either (single-history) all maximal derivations are switch-equivalent and the process is the fabric, or (multiway) the full event structure with conflict/enabling is the fabric. Confluence alone is neither necessary nor sufficient for A5-single.
- **A6. Unbounded configuration space.** Necessary for open-ended generativity (Proposition 3), not sufficient (P/T nets).

Even A1–A6 do not isolate meaningfulness. Within this class one finds period-2 cycles (example 3), pure duplication (example 4), universal systems (example 7), and P/T nets with decidable reachability (example 8). Moreover, global properties of local rewrite systems are undecidable: the word problem for finitely presented semi-Thue systems is undecidable (Post/Markov 1947, cited in Guiraud–Malbos 2018), and graph grammars can simulate string rewriting (Baldan et al. 2006, p. 3). So there is no effective syntactic test for “this local rule system has a coherent/generative history space”.

**Verdict on the boundary.** The boundary between arbitrary rewriting and computationally meaningful fabrics is not a boundary in the space of local rule syntax. It is a conjunction of (i) structural admissibility (A1–A6), and (ii) a dynamical/organizational predicate on the generated histories: presence of persistent roles/substructures that survive interventions and participate in further structure, and unbounded accumulation of organization without collapse into periodicity or pure proliferation. That predicate is the proper subject of the operational/object/identity lanes (Programs B, C, I); this lane supplies the admissible universe and the obstructions.

---

## 6. Consequences, open problems, and formalization targets

**What this lane establishes for the central question.**

1. **Minimal structure.** Finite local interface + occurrence provenance + asymmetric conflict/read-write dependence is sufficient to define an extended causal history without coordinates or a global clock; general/stable event structures (or occurrence-net unfoldings) are the minimal correct objects when choices and disjunctive causation are present.
2. **Causal histories are not sequences.** Process semantics identifies derivations up to switching independent steps; state sequences and global time slices are presentations, not primitives.
3. **Three distinct finiteness notions.** Order-local finiteness (automatic from finite interface), bounded interaction radius (requires connected/bounded-diameter redexes), and bounded graph valency (strictly stronger; not needed for universality; in tension with Lorentz-invariant sprinkling). Conflating them produces false necessities.
4. **Sharp obstructions.** Finite-state collapse (Proposition 3), nonlocal disconnected redexes (example 5), pure duplication (example 4), P/T-net decidability versus inhibitor universality, and Squier's FDT/left-FP3 no-go for finite convergent presentations.
5. **No syntactic criterion.** Local bounded-degree finite effective systems include periodic, proliferative and universal behaviours; global history questions are undecidable. Meaningful computation is a dynamical/organizational property selected inside the admissible class.

**Open problems / next objectives.**

- Define an intrinsic notion of local influence without an assumed metric or graph topology; connectedness of patterns is only a sufficient condition in a graph presentation.
- Develop event-structure/unfolding semantics for infinite, non-terminating, non-deterministic local rewriting with resource creation and deletion; reconcile it with the complete-fabric mandate (retain alternatives and deleted items).
- Clarify when a multiway branching fabric should count as one fabric rather than a family; characterize a modal/structural logic of “possible causal histories”.
- Find operational criteria that distinguish persistent coherent organization from pure proliferation and from periodic persistence, using interventions and repair; avoid single scalars.
- Relate causal valency and order-local finiteness to emergent Lorentz symmetry and geometry (conditional physical lift; compare BHS).
- Formalize in Lean the load-bearing core: DPO rules and local finiteness of causal past, the event-structure definitions, the confluence/causal-invariance counterexamples, the finite-state obstruction, and (if feasible) the statement of Squier's theorem; the full proof of Squier's theorem is a large external development.

**Limits of this report.** The propositions above are elementary consequences of the cited definitions; no novelty is claimed for them. The literature claims are attributed below with the exact definitions/theorems read. No code, Lean formalization, or numerical experiment was produced in this timebox. Physical statements (BHS) are conditional and do not assert that our universe has a finite-valency causal graph or that Lorentz symmetry is a requirement of the general programme.

---

## 7. Primary-source ledger

Entries marked **[read]** were retrieved and read in primary form (PDF or arXiv/HTML text); **[abstract/metadata]** means the abstract or bibliographic record was checked but the full theorem/proof was not read. Search snippets were used only as leads.

1. **Winskel, G. (1987). Event structures.** In *Petri Nets: Central Models and Their Properties* (Advances in Petri Nets 1986, Part II), LNCS 255, Springer, pp. 325–392. PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf. **[read]** Definitions 1.1.1–1.1.2 (event structure; configurations), 1.1.5 (conflict), 1.1.7 (parallel switch / disjunctive enabling), 1.2.1 (stability), 1.2.5–1.2.6 (local causal dependency in a configuration), Example 1.2.7 (no global partial order), Theorem 1.2.3. Used for §2.3.
2. **Nielsen, M., Plotkin, G., Winskel, G. (1981). Petri nets, event structures and domains, Part I.** *Theoretical Computer Science* 13(1), 85–108. DOI 10.1016/0304-3975(81)90112-2. PDF: https://www.cst.cam.ac.uk/~gw104/PetriNetsPart1.pdf. **[read]** Causal nets, elementary event structures, occurrence nets, unfolding of transition nets; causal nets give partial orders of event occurrences; concurrency is neither causal dependence nor conflict. Used for §2.2–2.3.
3. **Gorard, J. (2020). Some Relativistic and Gravitational Properties of the Wolfram Model.** *Complex Systems* 29(2), 599–654. arXiv:2004.14810; HTML v2 read. **[read]** Definitions 4 (causal graph), 7 (confluence), 8 (global confluence/Church–Rosser), 9 (causal invariance), §2.2 (overlap gloss and claim that confluence is necessary for causal invariance). Used for §2.2 and §5.1; the claim of necessity is challenged by the two finite counterexamples.
4. **Wolfram, S. (2020). A Class of Models with the Potential to Represent Fundamental Physics.** *Complex Systems* 29(2), 107–536. arXiv:2004.08210. **[abstract/metadata]** Program context only; no specific theorem relied on.
5. **Baldan, P., Corradini, A., Heindel, T., König, B., Sobociński, P. (2006). Processes for Adhesive Rewriting Systems.** *FoSSaCS 2006*, LNCS 3921, Springer, pp. 202–216. DOI 10.1007/11690634_14. PDF: https://www.pure.ed.ac.uk/ws/portalfiles/portal/19293752/Baldan_Corradini_ET_AL_2006_Processes_for_Adhesive_Rewriting_Systems.pdf. **[read]** Definitions 3, 4 (rules, grammars, DPO derivations), 5 (typed grammars), 6 (sequential independence), 7 (rule relations/causes/disables), 10 (switch equivalence), 11 (asymmetric conflict), 12 (occurrence grammars), 20 (processes), 23 (process of a derivation); Theorem 9 (Local Church–Rosser), Theorem 19 (linearizations), Proposition 22, Theorem 25 (one-to-one correspondence between processes and switch-equivalence classes of typed derivations). Used throughout §2 and §5.
6. **Danos, V., Feret, J., Fontana, W., Harmer, R., Hayman, J., Krivine, J., Thompson-Walsh, C., Winskel, G. (2012). Graphs, Rewriting and Pathway Reconstruction for Rule-Based Models.** *FSTTCS 2012*, LIPIcs 18, pp. 276–288. DOI 10.4230/LIPIcs.FSTTCS.2012.276. **[read]** §5, p. 282: independence as overlap only on preserved parts; causal partial order as “always occurs after, under any sequence of permutations of consecutive independent rule applications”; Mazurkiewicz compression; reference to the adjunction between event structures and Mazurkiewicz trace languages. Used for §2.2.
7. **Lack, S., Sobociński, P. (2005). Adhesive and quasiadhesive categories.** *RAIRO – Theoretical Informatics and Applications* 39(3), 511–545. DOI 10.1051/ita:2005028. **[metadata]** Standard setting for DPO rewriting; also BRICS Report Series 10(31), 2003. Used for formal spine.
8. **Bonchi, F., Gadducci, F., Kissinger, A., Sobociński, P., Zanasi, F. (2016). Rewriting modulo symmetric monoidal structure.** *LICS 2016*; arXiv:1602.06771 (HTML v2 read), DOI 10.1145/2933575.2935316. **[read]** Abstract; §2 (SMCs, string diagrams, Frobenius, compact closure, eq. (3)); Definition 5.1 (boundary complement), Proposition 5.2 (uniqueness), Definition 5.4 (convex matching), Definition 5.5 (convex DPO rewriting step), Theorem 5.6 (adequacy equivalence); Theorem 4.6 as stated in abstract/introduction (DPO on Frobenius termgraphs corresponds to rewriting with a chosen special Frobenius structure). Used for §3.1.
9. **Joyal, A., Street, R. (1991). The Geometry of Tensor Calculus, I.** *Advances in Mathematics* 88, 55–112. **[metadata/search]** String diagrams and coherence via isotopy; cited for the diagrammatic foundation.
10. **Selinger, P. (2011). A survey of graphical languages for monoidal categories.** Springer Lecture Notes in Physics 813, pp. 289–355; arXiv:0908.3347. **[abstract]** Reference guide to monoidal graphical languages and coherence caveats. Used for §3.1.
11. **Guiraud, Y., Malbos, P. (2018). Polygraphs of finite derivation type.** *Mathematical Structures in Computer Science* 28(2), 155–201. DOI 10.1017/S0960129516000220; arXiv:1402.2587 (HTML v2 read). **[read]** Introduction and §1 (word problem, semi-Thue undecidability by Post 1947 and Markov 1947, convergence, Squier's theorems, `S_k` and `S_1` examples); Theorem 4.2.3 (FDT invariant, after SOK94 Thm 4.3), Theorem 4.3.2 (critical branchings generate homotopy basis, after SOK94 Thm 5.2), Theorem 4.3.3 (finite convergent ⇒ FDT, after SOK94 Thm 5.3), Theorem 5.3.5 (finite convergent ⇒ left-FP3, after Squier 1987 Thm 4.1). Used for §3.2.
12. **Squier, C. C. (1987). Word problems and a homological finiteness condition for monoids.** *Journal of Pure and Applied Algebra* 49(1–2), 201–217. **[metadata/search]** Original source for left-FP3 and the `S_k` no-finite-convergent-presentation result; attributed via Guiraud–Malbos.
13. **Bombelli, L., Henson, J., Sorkin, R. D. (2009). Discreteness without symmetry breaking: a theorem.** *Modern Physics Letters A* 24(32), 2579–2587. DOI 10.1142/S0217732309031958; arXiv:gr-qc/0605006 (PDF read). **[read]** Theorem 1: for `n > 1`, no measurable Lorentz-equivariant map from Poisson sprinklings `Ω` to the unit hyperboloid `H`; consequence (p. 5): no finite-valency graph consistently attachable to a sprinkling with Lorentz invariance; causal sets remain locally finite in order sense. Used for §4.5 (conditional).
14. **Cook, M. (2004). Universality in Elementary Cellular Automata.** *Complex Systems* 15(1), 1–40. DOI 10.25088/ComplexSystems.15.1.1. **[abstract]** Published abstract: proves Wolfram's 1985 conjecture that Rule 110 is capable of universal computation; proof uses cyclic tag systems (per paper; full PDF font extraction failed, so the detailed proof was not re-read here). Used for §4.4.
15. **Mayr, E. W. (1984). An Algorithm for the General Petri Net Reachability Problem.** *SIAM Journal on Computing* 13(3), 441–460. DOI 10.1137/0213029. **[metadata]** Decidability of general P/T-net reachability. **Kosaraju, S. R. (1982). Decidability of Reachability in Vector Addition Systems.** *STOC 1982*, pp. 267–281. **[metadata]** Independent proof. Used for §4.4; the implication to non-Turing-completeness is our elementary deduction from decidability.
16. **Ivanov, S., Pelz, E., Verlan, S. (2013). Small Universal Petri Nets with Inhibitor Arcs.** arXiv:1312.4414. **[abstract]** Universal Petri nets with inhibitor arcs; six small constructions and trade-offs among places, transitions, inhibitor arcs and transition degree. **Hack, M. (1976). Petri Net Languages.** MIT Project MAC Computation Structures Group Memo 124, §9.2 (inhibitor arcs and priority firing rules). **[metadata/search]** Historical source for inhibitor-arc universality. Used for §4.4.
17. **Baldan, P., Corradini, A., König, B., Lluch Lafuente, A. (2006). A Temporal Graph Logic for Verification of Graph Transformation Systems.** Workshop paper; PDF: https://www.ti.inf.uni-due.de/publications/koenig/wadt06.pdf. **[read]** p. 3: “even in this basic formulation, graph grammars are Turing complete (since they can simulate string rewriting)”; pp. 7–8: unraveled graph transition systems retain item identities and deleted items. Used for §2.4 and §4.4.
18. **Lye, A. (2019). Transformation of Turing Machines into Context-Dependent Fusion Grammars.** EPTCS 309, pp. 53–70; arXiv:1912.09608. **[abstract]** Context-dependent fusion grammars are a universal computation model; Turing machines can be transformed into them, and they generate all recursively enumerable string languages. Used for §4.4.
19. **Surya, S. (2019). The causal set approach to quantum gravity.** *Living Reviews in Relativity* 22, 5; arXiv:1903.11544. **[abstract]** Causal sets are locally finite posets; local finiteness means finite order intervals; order represents proto-causality. Used for §2.2 and §4.1.
20. **Squier, C. C., Otto, F., Kobayashi, Y. (1994). A finiteness condition for rewriting systems.** *Theoretical Computer Science* 131, 271–294. **[metadata via Guiraud–Malbos]** Source of finite derivation type and the critical-branching homotopy basis; cited as [SOK94] in the survey.
