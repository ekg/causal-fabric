# Category-Theoretic, Topos-Theoretic, Domain-Theoretic, and Operator-Algebraic Formulations of the Necessary Spacetime of Computation

**Lane:** `notes/nstc_inaugural/approaches_fresh/` (fresh-perspective investigator)
**Read before writing this memo:** `NECESSARY_SPACETIME_PROGRAM.md` only (central question + foundational commitments), per the fresh-investigator protocol. I deliberately did **not** read the living manuscript, prior-round memos, or sibling approach notes, so nothing below is anchored to the prevailing internal theory. Where the brief itself states a prior result (e.g., the Round-32 counterexample), I use only what the brief says.

## 0. Claim-labeling convention

Every substantive claim below carries one of:

- **[ESTABLISHED]** — prior art, with exact citation in §10.
- **[REFORMULATION]** — known mathematics repackaged for this program's inverse problem.
- **[NEW-FORMULATION]** — a definition/construction proposed here for the Necessary Spacetime program.
- **[EXECUTED]** — run by me today on this machine (exact integer/rational arithmetic, Python 3.12.3; algorithms in Appendix A; no files created other than this memo).
- **[PROVED-HERE]** — complete elementary proof given in this memo, usually plus machine certificate.
- **[CONJECTURE]** / **[SPECULATION]** — unproved; falsifiable small tests proposed.

---

## 1. The inverse problem as a fiber: the common skeleton of all four formulations

The central question — *what spacetime properties are deducible from the computations that must occur within it* — becomes precise once we fix three things: a category of **universes**, a category of **behaviors**, and an **observation functor** between them.

**Definition 1.1 (Universe, behavior, observation — schematic).**
- **Univ**: objects are "physical organizations" — each of the four formulations below instantiates this differently (labeled event posets; causal sites/sheaves; causal categories; algebra assignments).
- **Beh**: objects are *interface behaviors* — what an observer can confront at a designated interface, with no commitment to how it is produced.
- **Ω: Univ → Beh**: the observation functor, sending a universe to the behavior it induces at the interface.

**Definition 1.2 (Realization; fiber; necessary structure).** A universe U *realizes* a behavior B if Ω(U) ≅ B. The **fiber** Fib(B) is the category of realizations of B and behavior-preserving transformations. A property of universes is **necessary for B** if it holds for every object of Fib(B). The *necessary spacetime of B* is the maximal structure common to the fiber — concretely, the equalizer/invariant part of Fib(B). Dually, the **causal content** of B is the set of constraints a universe must satisfy to realize it.

This is a Galois connection between behavioral descriptions and universe classes (the pattern is that of formal concept analysis / rough-set closure; **[REFORMULATION]**). The two closure operators — *behavioral saturation* (what else must an observer see, given what it has seen) and *causal/resource closure* (what else must a universe contain, given what it realizes) — are the program's central computational targets. Everything below feeds this skeleton:

| Formulation | Univ | Beh | Ω |
|---|---|---|---|
| D (domain/event-structure) | locally finite labeled event posets | distributions/relations on interface observables | induced interface law |
| T (topos) | causal sites (poset + commitment coverage) + sheaves | compatible families over past-contexts | pullback to interface |
| C (causal categories) | causal categories `Caus[C]` (Uijlen–Kissinger) | morphisms modulo the static image | forget causal factorization |
| O (operator-algebraic) | site algebras + resource states + independence pattern | behavior algebras A_B | factorization through site subalgebras |

**Key discipline** (from the brief): any universe must *declare* its resources — causal order, communication, shared information, initialization. The inverse problem is then: given B and an admissible-resource class, characterize Fib(B); find what is invariant across it; quantify the resource costs of alternative organizations.

---

## 2. Formulation D: universes as locally finite labeled event posets

This is the domain-theoretic / event-structure formulation, and the one my executable laboratory below is built on.

### 2.1 Precise definitions

**Definition D.1 (universe, [NEW-FORMULATION]).** A *(finite, first-model) computational universe* is a triple U = (E, ≤, λ) where:
- (E, ≤) is a finite poset — the **causal/dependency order** on *events* (atomic local commitments). Poset = exactly a causal set in the sense of Bombelli–Lee–Meyer–Sorkin **[ESTABLISHED]** and the poset underlying a prime event structure in the sense of Nielsen–Plotkin–Winskel **[ESTABLISHED]**.
- λ: E → A labels each event with a *local action*: (reads(e), writes(e), update(e)) — a finite set of interface variables read, written, and the local state update performed.

**Well-formedness (locality axiom) W(U):** for every event e and every variable v ∈ reads(e): v is either a *free input* or v ∈ writes(↓e \ {e}) — every datum used is exogenous or supplied by the causal past. This is Lamport's happens-before discipline made into an axiom relative to a chosen order **[REFORMULATION]** (Lamport 1978). Note carefully: W is *relative to (E, ≤)* — the whole inverse problem is *which* orders satisfy W for a given behavior.

**Definition D.2 (configurations).** Conf(U) = finite down-closed subsets of E, ordered by inclusion. This is the domain of "accumulated irreversible commitments"; by NPW it is a finitary distributive lattice, and the assignment U ↦ Conf(U) is the event-structure-to-domain bridge **[ESTABLISHED]**. Note the built-in *monotonicity*: events, once in a configuration, persist — irreversibility is here an **assumption**, not a theorem (see §8).

**Definition D.3 (behavior and realization, [NEW-FORMULATION]).** Fix an *interface* (I, χ): I ⊆ E is a set of observable events; χ: I → {FREE, OUT} designates each interface event as an **exogenous input** or an **endogenous output**. The **behavior** of U at I is the induced family of finite-support distributions (or exact support constraints) on the observable data of I, conditionally on the FREE events. U **realizes** B if the induced behavior equals B. **The designation χ is part of the behavior's type** — §7 E1/E2 shows this single bit flips causal conclusions entirely.

**Definition D.4 (time, clock-free).** For x ≤ y in E:
- the **passage spectrum** of (x,y) is the multiset of lengths of inclusion-maximal chains in the interval [x,y];
- the **relative depth** d(x,y) = max chain length − 1;
- the **time variance** τ(x,y) = max − min over that spectrum.
A **clock** is a maximal chain; a **foliation** is a linear extension of (E,≤) — a choice of global time convention. There is no primitive global clock: time is the chain structure, and different clocks through the same interval can disagree (τ > 0). The **foliation entropy** of U is log₂|Lin(E,≤)| — the number of bits of "synchrony convention" an observer must invent.

**Definition D.5 (intrinsic geometry, three exactly computable candidates).**
1. **Ordering fraction** r = (# comparable pairs)/(# pairs) and the Myrheim–Meyer dimension estimate from it **[ESTABLISHED]**: r(d) = (3/2)·C(3d/2, d)^{-1} inverted in d.
2. **Dushnik–Miller order dimension** dim(E,≤) = least k such that the order embeds in a product of k chains = least number of linear extensions whose intersection is the order **[ESTABLISHED]**. *Fresh reading:* the minimal number of independent "coordinate registers" any physical co-ordinatization of the causal order must provide — a candidate for *spatial* degrees of freedom ([NEW-FORMULATION]; hypothesis, not theorem — see §8).
3. **Interval volume** |[x,y]| and its growth with d(x,y) (Myrheim's other estimator; needs a density hypothesis — §8).

### 2.2 How the brief's targets emerge here

- **Causal order** emerges as the transitive closure of data dependency — but only relative to the chosen variables/labels; different data ontologies give different posets for the same behavior (representation dependence, §8).
- **Time** emerges as chain structure: no foliation is distinguished; τ > 0 makes "elapsed time between two events" genuinely path-dependent — *time is not a function of its endpoints*.
- **Observation** emerges via the interface: an observer sees a *behavior*, a universe supplies a *realization*; identifiability is the fiber problem.
- **Geometry** emerges as the three invariants of D.5 — dimension-like quantities computable from the order alone, in the spirit of the causal-set program (§10) and of Malament's theorem that causal structure determines conformal geometry in globally hyperbolic spacetimes **[ESTABLISHED]** — but now for *computational* orders.

### 2.3 Executed certificates (details in §7 and Appendix A)

- **[EXECUTED]** Exhaustive enumeration of all unlabeled universes with ≤ 5 events (16 at n=4, 63 at n=5; labeled counts 219, 4231 match OEIS A001035 — validation of the lab).
- **[EXECUTED]** *No universe with ≤ 5 events has Dushnik–Miller dimension ≥ 3.* The smallest genuinely 3-dimensional universe is the 6-event **standard example S₃** (three minimal events aᵢ, three maximal bⱼ, aᵢ < bⱼ iff i ≠ j), with dim(S₃) = 3 machine-certified (48 linear extensions; all 1,128 pairs fail; an explicit triple works); dim(S₄) = 4 certified (720 extensions; all 258,840 pairs fail; 4 coordinate orders certify ≤ 4; the classical critical-pair argument gives ≥ 4). Grids: dim([4]×[4]) = 2 and dim([2]³) = 3 by explicit coordinate witnesses. *Interpretation:* three "spatial directions" cannot be forced with fewer than six events, and the unique(†) minimal pattern is precisely an input–checker–verdict web S₃ († uniqueness among 6-event posets not checked — open).
- **[EXECUTED]** *Identifiability in principle:* the set of all linear extensions of a finite poset determines the poset (verified on all 79 unlabeled universes with ≤ 5 events: every incomparable pair flips in some extension; every extension respects the order). **Resource caveat:** the observer must see *all* extensions — in a bounded-observation world this is unavailable, and the sharp quantitative version is exactly the classical **1/3–2/3 conjecture** territory **[ESTABLISHED]** (Kislitsyn 1968; Brightwell–Felsner–Trotter bound 0.2764). **[EXECUTED]** Empirically, the minimum over all ≤ 5-event universes of the best pair balance is *exactly 1/3*, attained by the 4-event **N-poset** (bottom element, floating element, 2-chain): for all universes with ≤ 5 events, some incomparable pair is ordered between 1/3 and 2/3 of the time in a random interleaving — consistent with, and empirically sharp for, the conjecture.
- **[EXECUTED]** *Path-dependent time first appears at five events:* exactly 1 of the 63 five-event universes (up to isomorphism) has τ > 0. Witness: relations 4 < 0 < 3 and 4 < 1 < 2 < 3 (all other pairs incomparable): in the interval [4,3] the maximal chains are (4,0,3) with 3 events and (4,1,2,3) with 4 events — one "clock" registers two intermediate commitments between 4 and 3, another registers one. Elapsed time is route-dependent; no four-event universe has this property.
- **[EXECUTED]** Foliation entropy is nontrivial even for tiny universes: the 16 four-event universes have |Lin| ∈ {1, 2, 3, 4, 5, 6, 8, 12, 24} (multiset {1:1, 2:3, 3:2, 4:2, 5:1, 6:3, 8:2, 12:1, 24:1}); at five events, up to 120. The pure antichain of 4 events carries log₂24 ≈ 4.58 bits of pure synchrony-convention freedom.

---

## 3. Formulation T: causal sites, causal empirical models, and topos universes

### 3.1 Precise definitions

**Definition T.1 (causal site, [NEW-FORMULATION]).** A *causal site* is (E, ≤, J) where (E,≤) is a finite poset and J assigns to each event e a family J(e) of finite down-sets D ⊆ ↓e — the **commitment covers**: the past-finite families of events whose committed data *physically suffice* to enable e. The choice of J is a physical hypothesis (which observations are locally available); it is exactly where "locality of information" enters, and it must be declared, not smuggled.

**Definition T.2 (causal empirical model, [NEW-FORMULATION; variation of ESTABLISHED]).** Fix observation sets V_e per event. A *causal empirical model* is a family {P_D}, one distribution (or support relation) per down-set D ∈ ⋃J, of assignments D → ⋃V, satisfying **compatibility**: the marginal of P_D on D′ ⊆ D equals P_{D′}. This is Abramsky–Brandenburger's sheaf-theoretic empirical model **[ESTABLISHED]** with the measurement cover replaced by *causal pasts* — the natural cover class for a clock-free universe. A **global section** is a distribution on total assignments compatible with every P_D.

Two remarks that matter for this program:
- For single-observable classical one-shot interfaces, compatible families always extend (take the joint), so global-section failure is *not* where the interesting obstructions live in the classical case; the live obstructions are (a) **resource-topological** (§7: connectivity/SDR/consensus theorems) and (b) **contextual**, once interfaces have multiple incompatible observations per site — then AB-style "no global section" (their *strong contextuality*) reappears **[REFORMULATION]**.
- Interpretive bridge **[SPECULATION]**: a behavior that admits a global section is realizable by a *static* universe (a lookup table — a "block universe"); a behavior with no global section *forces process* — the universe must actually run. Making this precise (which commitment structures destroy global sections) is a concrete topos-lane target.

**Definition T.3 (topos universe, [NEW-FORMULATION]).** The universe (E,≤,J) presents the presheaf topos Sh(E) = Set^(E^op) (Alexandrov site on the poset; sieves ↔ down-sets). An *observation* of universe U with interface I is a morphism of sites i: I ↪ E together with a J-sheaf R of "committed data"; the behavior is B = i*R restricted to the interface. **Realization** of B in U = a sheaf R with i*R ≅ B; **hidden coordination** = the Čech data of R not determined by the J-covers — in the abelian case, classes in Ȟ¹(J; R) — and *synchronization cost* becomes a cohomological statement (the distributed-computing topology of Herlihy–Shavit is the established deep precedent for task-level versions of this idea **[ESTABLISHED]**).

**T.4 (identifiability of the topos, [REFORMULATION; standard, Lean target]).** For a finite poset E, the presheaf topos Set^(E^op) determines E up to isomorphism (recover E as the tiny/projective generators; posets are Cauchy-complete). So *in principle* the whole causal order is encoded in the topos. *In practice* an observer sees a small subcategory — the gap between "reconstructible from the topos" and "inferable from bounded observation" is the program's observer problem, and mirrors the linear-extension identifiability result of §2.3.

**T.5 (clock-freeness as absence of global sections, [NEW-FORMULATION]).** Define the **stage object** St on Sh(E): St(p) = monotone maps ↓p → [k]... — concretely, *foliations* of E = linear extensions = factorizations of the site through a chain. The brief's first commitment ("no primitive global clock") becomes: *no stage object has a distinguished global section; foliations form a torsor of conventions of size |Lin(E,≤)|* — the foliation entropy of D.4. Endogenous time — if needed at all — must be *guarded* time: the topos-of-trees model of guarded recursion **[ESTABLISHED]** (Birkedal–Møgelberg–Schwinghammer–Kristiansen, LMCS 8(4:1), 2012) internalizes a minimal "later" modality rather than a global clock; the fresh question is whether the guard can be *derived* from commitment irreversibility rather than assumed (§9).

**T.6 (bridge D ↔ T).** Winskel's "Event structures as presheaves — two representation theorems" (BRICS RS-99-7, 1999) embeds event structures fully faithfully into presheaves over finite pomsets, with an intrinsic characterization (nonempty, Mono, Separated; + Confluent for general morphisms) **[ESTABLISHED]**. This is exactly the D↔T dictionary for this program: universes-as-posets (D) are a shadow of universes-as-presheaves that retains computation *shapes* rather than interleavings.

### 3.2 What this buys

- A precise home for "observation" (compatible families over *causal* contexts), with the program's demanded distinctions (causal order vs logical dependence vs observation vs synchronization) appearing as: site order / coverage / sheaf condition / global sections.
- Topos-internal statements of physical law in intuitionistic logic, in the spirit of Isham–Döring's topos physics **[ESTABLISHED]** — with the classical/quantum boundary handled by Bohrification (§5.4).
- Lean-ready combinatorial statements (T.4, T.5) that are small but load-bearing.

---

## 4. Formulation C: causal categories and process theories

**C.1 (causal categories, [ESTABLISHED]).** Uijlen–Kissinger define *causal categories*: symmetric monoidal categories whose objects carry distinguished "causal states" ⊤_A, morphisms preserving them being the *causal* ones (no signaling from outputs to inputs). `Caus[C]` uniformly presents definite causal orders (DAGs), one-way signaling, non-signalling, quantum combs — and, outside the definite case, indefinite orders such as the quantum switch **[ESTABLISHED]** (arXiv:1701.04732).

**C.2 ([NEW-FORMULATION]) The static image and the causal gap.** For a process theory C with generators, define the **static image** of a morphism as its class modulo all *causal* structure: what it is as an abstract relation/function, forgetting which sequential/parallel factorization produced it. The program's "static descriptions vs causal execution requirements" (brief) is then: given an object of the static image, characterize its liftings to actual causal factorizations — i.e., the non-empty fibers of the forgetful "factorization" assignment, and the *resources* (wire typings, feedback guards, copy/discard structure) each lifting needs. The brief's Round-32 statement (two-component machine, 3 local states each, requiring (6,3) or (3,6) lossless profiles) reads in this language as: *a specific lifting does not exist through the marginal-support static description functor; the obstruction is asymmetry of component-state cardinalities* — a target for a clean categorical restatement (§9).

**C.3 (feedback and endogenous time, [REFORMULATION + CONJECTURE]).** Traced monoidal categories (Joyal–Street–Verity 1996) model feedback/iteration **[ESTABLISHED]**. Denotational well-definedness of a trace on *total* maps requires a delay/guard — in computation, the "later" modality. **[CONJECTURE C-1]**: in a process theory, the free feedback (trace) on a subcategory exists and is consistent exactly when every cycle contains at least one guarded morphism; "endogenous time" = the guard. This conjecture's topos shadow is T.5; its proof target is a categorical no-go theorem for unguarded cycles (relativistic flavor: closed timelike curves are exactly unguarded cycles).

**C.4 (boundary of the global-poset picture, [ESTABLISHED + OPEN]).** The process-matrix framework drops the assumption of a global causal order: Oreshkov–Costa–Brukner exhibit quantum correlations with no definite causal order (Nat. Comm. 3:1092, 2012) **[ESTABLISHED]**; crucially for a *classical* program, Baumeler–Feix–Wolf ("Maximal incompatibility of locally classical behavior and global causal order in multiparty scenarios," Phys. Rev. A 90, 042106, 2014; arXiv:1403.7333) show classical correlations, locally compatible with classical probability, with deterministic signaling among ≥ 3 parties **incompatible with any predefined global causal order** **[ESTABLISHED]**. So Formulation D's *global poset* is a falsifiable assumption, not a given. **[OPEN]**: characterize the classical behaviors that force non-posetal universes in *our* resource setting; my Consensus Theorem (§7 E4) is a first hint that n-way (non-pairwise-decomposable) resources are exactly where the posetal picture strains.

---

## 5. Formulation O: behavior algebras and operator-algebraic universes

### 5.1 Precise definitions

**Definition O.1 (behavior algebra, [NEW-FORMULATION]).** For a finite classical behavior B given by support constraints on observables X₁,…,Xₙ ∈ finite sets, define the **behavior algebra**
A_B := ℂ[Z₁,…,Zₙ] / (Zᵢ^{|Xᵢ|} = 1, constraint relations),
the commutative semisimple algebra of functions on the behavior's support. *Example (parity-0, n sites):* A_B = ℂ[Z₁,…,Zₙ]/(Zᵢ² = 1, Z₁⋯Zₙ = 1), of dimension 2ⁿ⁻¹. The single relation Z₁⋯Zₙ = 1 *is* the behavior; everything geometric about realizations is now which subalgebras the factors can live in.

**Definition O.2 (algebraic universe, [NEW-FORMULATION]).** An *algebraic universe* is: site algebras (A_s)_{s∈sites}, a resource state ω, and an **independence pattern** — a commutation relation s ⊥ s′ ⇒ [A_s, A_{s′}] = 0. A realization of B is an assignment Xᵢ ↦ xᵢ ∈ A_{s(i)} with xᵢ self-adjoint, satisfying the constraint relations *identically*, with ω inducing the behavior's law. Shared information enters as ω's correlation structure across the A_s (in §7's micro-lab: independent coin algebras ⊗_e ℂ² visible to the two endpoint sites).

**O.3 (two realization geometries, [ESTABLISHED]).** "Spatially independent sites" can be modeled by *tensor products* (A ⊗ B) or merely by *commuting* subalgebras inside a common algebra. These geometries differ: Slofstra proved the tensor-product correlation set is not closed (arXiv:1703.08618), and Ji–Natarajan–Vidick–Wright–Yuen's MIP* = RE (arXiv:2001.04383) yields the strict inclusion C_qa ⊊ C_qc — correlations realizable by commuting-operator strategies with no tensor-product realization **[ESTABLISHED]**. *For this program this is the spectacular precedent that* **realization-geometry separations can be fundamental and even undecidable-flavored** *—* the exact species of result "necessary spacetime" wants, in the quantum setting. **[CONJECTURE O-1]**: there is an analogous (necessarily weaker, since classical correlations are polytopes) separation landscape for *classical constraint systems vs resource topology* — §7 E4's consensus dichotomy is a small instance: the constraint algebra ℂ[Z₁,Z₂,Z₃]/(Zᵢ²=1, Z₁=Z₂=Z₃) admits factorizations through *pairwise* resource algebras for **no** pairwise pattern (n = 3), though it factors trivially through one global algebra.

**O.4 (finite causal memory, [ESTABLISHED + CONJECTURE]).** Fannes–Nachtergaele–Werner's finitely correlated states on spin chains (Commun. Math. Phys. 144 (1992) 443–490) are exactly the states generated by finite-dimensional transfer maps — the operator-algebraic formalization of *finite causal memory*, and the ancestor of matrix product states **[ESTABLISHED]**. **[CONJECTURE O-2]**: for sequential (1-D causal) universes, a behavior admits a realization with finite memory iff its state is finitely correlated (classical shadow: hidden-Markov/WSS processes; the program's "correlations substituting for memory" becomes an algebraic property of ω). Small finite tests are immediate; the Round-34-style "correlation-elimination memory premium" (mentioned in the brief) should re-derive as the gap between a state's transfer dimension and its correlation length.

**O.5 (Bohrification; context topos, [ESTABLISHED] + [SPECULATION]).** Heunen–Landsman–Spitters build, for a C*-algebra A, the presheaf topos over the poset C(A) of commutative subalgebras, inside which A becomes a commutative object whose internal Gelfand spectrum is the "phase space" (CMP 291 (2009) 63–110; Bohrification, arXiv:0909.3468) **[ESTABLISHED]**. **[SPECULATION — ContextPoset Conjecture]**: for a behavior algebra A_B, the poset of commutative subalgebras that are *co-observable in one run* recovers the causal poset of a minimal realizing universe. Falsifiable small test: compute C(A_B) for the parity and consensus behaviors on 3 sites and compare with the realizing universe posets from §7. I expect this to be *false* in general (the context poset forgets direction/time) — the counterexample search is itself the deliverable.

### 5.2 Why keep an operator-algebraic lane in a classical program

Because it is the natural language for (i) constraint/support geometry (ideals = behaviors), (ii) resource topology (subalgebra patterns), (iii) the classical/quantum boundary of every "correlation vs causation" question — the program's resource-variation axis — and (iv) asymptotic separations with known deep precedents (MIP* = RE). The finite classical core stays exact and enumerable; the algebra gives the right generalizations.

---

## 6. Emergence map (synthesis)

| Brief's target | D (posets/domains) | T (topos/sheaves) | C (causal categories) | O (algebras) |
|---|---|---|---|---|
| **Causal order** | data-dependency closure (axiom W relative to chosen (E,≤)) | site order; sieve structure | causal-state-preserving morphisms; DAG orders in `Caus[C]` | commutation/independence pattern; constraint factorization |
| **Time** | chains; passage spectra; τ; depth = irreversible commitments | stage objects; guarded "later"; no global sections of clocks | guards/traces; feedback well-foundedness | transfer maps (FNW); causal memory dimension |
| **Observation** | interface behavior Ω(U) | compatible families over past-contexts; global sections | static image of morphisms | states ω restricted to observable subalgebras |
| **Geometry** | ordering fraction; DM dimension; interval volumes | recovered site (T.4) up to topos equivalence | wire/typing structure of factorizations | context poset; realization geometry (tensor vs commuting) |
| **Resources** | declared labels + shared info + messages | declared coverage J | declared monoidal/guard/copy structure | declared algebras + state + pattern |

The four formulations are not rivals; they are four *coordinate systems* for the same fiber problem of §1. The program's question "which conclusions depend on which assumptions" becomes: which invariants of Fib(B) survive as the universe model is weakened from D to the others' greater generality.

---

## 7. Executed micro-laboratory: exact small results and counterexamples

All experiments below were run today (Python 3.12.3, exact integers/`Fraction`s, deterministic seeds where randomness entered; algorithms in Appendix A). The universe model for E1–E5: *sites* (interface events), *shared coins* = independent fair bits on edges of a graph G (each coin visible to exactly its two endpoint sites; a *declared* initialization resource), *no runtime communication* unless stated. Realization = arbitrary local functions of a site's visible coins. This isolates the **shared-information coordinate** of the universe, with the causal-order coordinate set to "empty" (antichain) — the two coordinates are then contrasted in E1/E2.

### E1. Two-event universes: when behavior *forces* causal order — [EXECUTED + elementary proof]

Interface: event e reads a FREE input a ∈ {0,1}; event f writes output b. Universe A: chain e < f (one-bit message possible). Universe B: antichain e ∥ f, shared coin, no message.
- All four deterministic behaviors: `b=0`, `b=1` realizable in **both**; `b=a`, `b=¬a` realizable **only** in the chain.
- **Theorem (n = 2 base case, [PROVED-HERE]).** A behavior forces the causal order e < f *iff it is signaling*, i.e., P(b | a) depends on a. (⇐ coin independent of the free input cannot correlate with it; ⇒ a message realizes any conditional.) **[REFORMULATION]** of elementary information theory — but it is the *complete* solution of the inverse problem for the smallest nontrivial interface, and it exposes the exogeneity flag χ as load-bearing.

### E2. Counterexample: outputs-only interfaces kill causal inference — [EXECUTED]

Behavior: two endogenous output events write (a,b) jointly uniform on {(0,0), (1,1)} (perfect correlation).
- Universe A (chain): event 1 samples coin s, sends it as a message; a := s, b := s. Induced law: {(0,0): 1/2, (1,1): 1/2}. ✓
- Universe B (antichain): shared initial coin s (declared resource); a := s, b := s, no message. Induced law: identical. ✓

**Conclusion (counterexample to "correlation implies causation" at the level of universes):** the fiber over an outputs-only behavior contains both a chain-type and an antichain-type universe. **No causal order whatsoever is deducible from outputs-only behavior**; with a free input, exactly the signaling order is forced (E1). *The single bit χ (which interface events are exogenous) is the difference between "all of causation is forced" and "nothing is".* This is the sharpest hidden-assumption discovery of the fresh pass.

### E3. Parity behavior forces *connectivity* of shared information — [PROVED-HERE + EXECUTED]

Behavior Parity-0 (n sites): output tuple uniform over even-parity n-tuples (2ⁿ⁻¹ atoms).
- **[EXECUTED]** n = 3, exhaustive over all 8 coin-graphs: realizable exactly on the 4 connected graphs (paths/star with 2 edges, and the triangle); all 4 disconnected graphs fail. Explicit path witness: x₀ = c₀₁, x₁ = c₀₁ ⊕ c₁₂, x₂ = c₁₂ — coins (0,0)→(0,0,0), (1,0)→(1,1,0), (0,1)→(0,1,1), (1,1)→(1,0,1): exactly the four even triples, each once.
- **[EXECUTED]** n = 4: the spanning-tree XOR construction (xᵢ = ⊕ of incident tree coins) realizes Parity-0 on **all 16** labeled trees (verified distribution = uniform over the 8 even 4-tuples, each twice); disconnected graphs (no edges, single edge + isolated sites, two disjoint edges, 2-edge path + isolated) all fail by brute force; connected non-trees (star K₁,₃; triangle+pendant) succeed by brute force.
- **Theorem (Connectivity Theorem, [PROVED-HERE]).** Parity-0 is realizable on coin-graph G **iff G is connected**. *Sufficiency:* for a spanning tree T, the GF(2)-linear map c ↦ B_Tᵀc (incidence matrix) has image = the even subspace (rank n − 1 over GF(2)), parity vanishes identically, uniform coins → uniform outputs, every site touches ≥ 1 coin. *Necessity:* if G splits into components, outputs factorize across the split; but for the even-parity law, P(all-zero on a component C, all-zero on the rest) = 2^{|C|} · 2^{n−|C|} · 2^{−(n−1)} ≠ product of marginals (2^{−n} vs 2^{−(n−1)}) — contradiction.

**Methodological surprise:** my first conjecture for E3 (by analogy with consensus-style cohomological obstructions) was that Parity-0 would force a **cycle** (an Ȟ¹-type obstruction). Exact computation refuted it immediately: paths and trees suffice. The correct invariant is **H₀-level**: connectivity. The lab caught my own wrong intuition within minutes — this is precisely why the program demands executable exactness, and I record the refuted conjecture rather than the tidy one.

### E4. Consensus behavior forces an *n-way* resource — pairwise coins never suffice (n ≥ 3) — [PROVED-HERE + EXECUTED]

Behavior Consensus: output tuple uniform on {(0,…,0), (1,…,1)}.
- **[EXECUTED]** n = 3: exhaustive over all 8 coin-graphs — **none** realizes Consensus. n = 4: path, star, triangle, 4-cycle, triangle+pendant — **none** (functions of incident coins cannot even reproduce the two-atom support).
- **Theorem (Consensus Theorem, [PROVED-HERE]).** For n ≥ 3, Consensus is realizable on **no** pairwise-coin graph, connected or not. *Proof:* all outputs equal a common value v, so v is measurable w.r.t. σ(coins of site i) for every i. If sites 1, 2 share a coin, v ∈ σ(S₁) ∩ σ(S₂) = σ(shared coins) = σ(c₁₂) (the σ-algebra meet of two independent-plus-common families is the common part; a variable measurable in both of two independent families is constant — the Gács–Körner/Witsenhausen engine **[ESTABLISHED]**). A third site never sees c₁₂ (pairwise coins), so v ∈ σ(c₁₂) ∩ σ(S₃) with c₁₂ ⊥ S₃ forces v constant — contradicting uniformity. If 1, 2 share no coin, v ∈ σ(S₁) ∩ σ(S₂) with S₁ ⊥ S₂ is already constant. ∎
- **Interpretation (the forced-geometry hierarchy):** Parity-0 = *one linear global constraint* → pairwise (edge) resources suffice, forcing **connectivity** (an H₀-type invariant). Consensus = *perfect global agreement* → no decomposition into pairwise resources exists; the behavior forces either a genuinely n-way shared resource or **causal communication** (a leader samples and messages everyone). This is the cleanest small instantiation of the brief's agenda line "correlations substituting for memory, communication, synchronization — and where they *cannot*."
- **[REFORMULATION + prior-art flag]:** the proof engine is Gács–Körner (1973) / Witsenhausen (1975) common information (statistical dependence ≠ extractable common data). The packaging — consensus as a behavior whose *cheapest realization requires causation or higher-order sharing* — I have not seen stated this way; flag for a dedicated prior-art deep-check (secret-sharing access structures and "global coin" folklore in distributed computing are adjacent; the connectivity requirement for global coins in networks is likely folklore there).

### E5. Full-independence behavior forces private randomness — [EXECUTED + OPEN]

Behavior Indep: output tuple uniform over **all** 2ⁿ tuples.
- **[EXECUTED]** n = 3: only the triangle (3 coins) works; every 2-coin graph fails. n = 4: 4-cycle and triangle+pendant (4 coins) work; matching/path/star (≤ 3 coins) fail.
- **[PROVED-HERE]** *Necessary:* |E(G)| ≥ n (entropy: 2^|E| coin outcomes must cover 2ⁿ atoms) and every site has degree ≥ 1 (isolated sites output constants). *Sufficient:* a system of distinct representatives of coins to sites (each site a private coin) — by Hall's condition. **[OPEN]:** the exact characterization (is SDR-equivalent to realizability? the even-parity trick shows overlapping coins can still give pairwise independence, so the necessity side is subtle).

### E6. Geometry experiments: deterministic universes are *over-ordered* — [EXECUTED, fresh discovery]

Ordering fractions r = (comparable pairs)/(all pairs), N = 16 events, exact rational arithmetic:

| Universe (16 events) | r (exact) | Myrheim–Meyer sprinkle-calibrated r(d) |
|---|---|---|
| chain [16] (1-D) | 1 | r(1) = 1 |
| grid [4]×[4] (2-D) | **7/10 = 0.7000** | r(2) = 1/2 |
| grid [2]⁴ (4-D hypercube) | **13/24 ≈ 0.5417** | r(4) = 0.1 |
| Poisson sprinkle, d = 2 (mean of 300 runs, N = 16) | ≈ 0.5116 | 2^{1−2} = 0.5 (parallelepiped domain) |
| Poisson sprinkle, d = 3 | ≈ 0.2585 | 2^{1−3} = 0.25 |
| Poisson sprinkle, d = 4 | ≈ 0.1232 | 2^{1−4} = 0.125 |

Two findings:
1. **Deterministic computational orders are causally over-ordered relative to Poisson ensembles.** The flat 4-D grid [2]⁴ *looks sub-2-dimensional* (r = 0.5417 > r(2) = 0.5) to a sprinkle-calibrated estimator; the 2-D grid (0.70) is far off 0.5. **Geometry recovery from order statistics carries an implicit ensemble prior** — for computational universes (low-entropy, product-structured orders), sprinkle-calibrated dimension estimators misestimate badly. The program's "emergent geometry" lane must either model the computational ensemble or build estimator classes robust to entropy level. **[NEW-FORMULATION level observation; not previously known to me; flag for prior-art check on causal-set estimators for non-Poisson orders.]**
2. **Region-shape prior:** Myrheim's r(d) = (3/2)C(3d/2,d)^{−1} is calibrated on sprinklings into *Alexandrov diamonds*; my sprinklings use parallelepiped (product) domains with expected r = 2^{1−d}, which differs already at d = 3 (0.25 vs 0.2286). Any dimension-from-order claim must declare its sampling-region geometry — a hidden assumption in the causal-set literature that the computational setting inherits with interest.

Interval volumes on the grid [4]×[4] (corner intervals): to (2,2): volume 4, longest chain 3; to (3,3): 9 and 5; to (4,4): 16 and 7; to (2,4): 8 and 5 — volume ≈ quadratic in depth as expected for a flat 2-D order, but *converting counts to geometric volume requires a density/discreteness-scale hypothesis* (§8).

### E7. Dimension certificates — [EXECUTED]

Summary of §2.3: dim = 1 iff chain; every universe with ≤ 5 events has dim ≤ 2 (exhaustive); dim(S₃) = 3, dim(S₄) = 4, dim([4]×[4]) = 2, dim([2]³) = 3 — all with explicit witnesses/brute-force non-existence of smaller families. The classical critical-pair argument (one linear extension can "kill" at most one of S_k's k critical pairs, else a cycle) gives the general lower bound dim(S_k) ≥ k and is the engine behind "k independent spatial directions require ≥ 2k events in a standard-example web".

---

## 8. Hidden-assumption audit

Per formulation (severity in bold):

**D (posets/domains).**
1. **Global-poset assumption** — directly challenged for multiparty classical interfaces by Baumeler–Feix–Wolf (PRA 90, 042106 (2014)); the class of universes must be widened or the boundary theorematized (§4 C.4).
2. **Irreversibility is built in** — configurations only grow; the arrow of time is assumed, not derived. The program should derive persistence from the operational notion of a *commitment* (e.g., via cadence-style operationalism; flagged as a derivation target, not assumed here).
3. **Atomic, instantaneous events** — no durations; concurrent structure = incomparability, so "speed" has no representation.
4. **Local finiteness** — excludes unbounded nondeterminism/infinite branching (Plotkin's powerdomain territory); fine for the finite lab, an explicit specialization.
5. **Variable/label ontology** — the poset is relative to a chosen data decomposition; behaviorally identical universes with different λ-carvings are representationally distinct. The brief's "representation change" axis lives exactly here.
6. **Bounded-observation gap** — identifiability theorems (all extensions determine the poset) assume unbounded observational access; the 1/3–2/3 phenomenon quantifies the cost of bounded access.

**T (topos).**
1. **The coverage J is a physical hypothesis** — "which pasts suffice to enable an event" is exactly the locality assumption; nothing in the math chooses it.
2. **In-principle ≠ in-practice identifiability** — the topos determines the poset, but an observer holds a small subcategory; the reconstruction theorems give no bounded-observer guarantees.
3. **Intuitionistic internal logic** — "the global state is X" is not an internal statement without global sections; classical external reasoning about internal claims can smuggle excluded middle.
4. **Guarded time** — the topos of trees assumes a "later" modality: a minimal tick. Deriving it from commitments (T.5/C.3) is required by the brief's first commitment, else it is a hidden clock.

**C (causal categories).**
1. **Tensor = spatial independence** — the very notion the Tsirelson/MIP* results show is geometry-dependent (tensor vs commuting); "monoidal juxtaposition" cannot be the definition of "apart".
2. **Sequential composition presupposes "after"** — the causal-state discipline constrains but still uses an order of composition.
3. **Copy/discard (comonoids) = classicality** — the classical corner of the process theory; quantum resources change the whole hierarchy of §7 (see below).
4. **Traces need guards** — unguarded feedback is inconsistent or non-constructive; a guard is a one-step clock.

**O (algebras).**
1. **Commutation ≠ independence** — commuting observables can still be jointly contextual; the independence pattern is an assumed coordinate.
2. **Closure under linear combination** — A_B presumes that formal linear combinations of observations are meaningful (interference structure is inherited from the ℂ-vector-space choice).
3. **Finite-dimensionality + states-as-positive-functionals** — probabilistic mixture structure assumed; infinite-dimensional (type III-type) phenomena out of scope for the finite lab.

**Cross-cutting (the ones that flip conclusions).**
1. **The exogeneity flag χ** (E1/E2): the single most consequential hidden assumption in the entire memo — with it, causation is exactly signaling; without it, nothing causal is deducible. Any "necessary spacetime" claim must state its interface typing.
2. **Classical finite probability + exact realizability** — ε-approximate realizability and quantum resources both change §7's hierarchy: e.g., pairwise *entanglement* cannot reproduce GHZ-type tripartite nonlocality **[ESTABLISHED, with caveat]** — the quantum mirror of the Consensus Theorem — but the precise resource-theoretic parallel needs a dedicated study (see PRL 129, 060401 (2022) for genuine tripartite nonlocality under strict locality, and the caveat that genuine multipartite entanglement alone does not automatically imply simulation-resistance).
3. **Pairwise-coin model of shared information** — shared randomness was modeled as edge-resources; hypergraph resources (coins visible to > 2 sites) are the natural next tier — and E4 says exactly when that tier becomes necessary.
4. **Initialization** — coins must be *loaded*: a physical act with storage/addressing costs; the brief's demand to expose initialization assumptions is satisfied by declaring coin-edges, but the cost accounting of *creating* them is an open ledger.
5. **Single-shot vs multi-round** — all of §7 is one-shot; multi-round interfaces open communication-complexity effects (Yao 1979; Kushilevitz–Nisan) — the resource-costing theory of alternative causal organizations is literally communication complexity in the two-party case **[REFORMULATION]**.
6. **Density normalization** — converting event counts to geometric volumes (E6) requires a discreteness-scale/density hypothesis; "geometry from order" is only ever geometry *up to* such a normalization.

---

## 9. Conjectures, proof targets, and Lean candidates (prioritized)

1. **[Lean-1, small]** Intersection-of-extensions determines a finite poset (verified ≤ 5 events); statement is elementary and constructive.
2. **[Lean-2]** The n = 2 Signaling Theorem (E1) over finite alphabets, with the exogeneity flag explicit in the statement.
3. **[Lean-3]** Connectivity Theorem (E3): full GF(2) proof, both directions, arbitrary n.
4. **[Lean-4]** Consensus Theorem (E4): the σ-algebra-meet argument, classical, finite coins — needs a light measure-theoretic formalization layer (Gács–Körner engine).
5. **[THEOREM-5]** *Forced-topology map.* Define Ξ: Beh → {universe properties}, Ξ(B) = the properties common to Fib(B) over declared resource classes. Prove Ξ is a closure operator (Galois); compute Ξ exactly for the behavior families: linear-constraint behaviors (connectivity-type), agreement behaviors (n-way-resource-type), independence behaviors (SDR-type). Conjecture: every support-uniform behavior on n sites with support an affine subspace over GF(2) forces exactly (a) connectivity of the coin graph if the constraint space has codimension 1, (b) 2-edge-connectivity-type/SDR conditions at higher codimension. (The codim-2 case is the immediate experiment: Parity of 2 independent constraints.)
6. **[THEOREM-6]** *Bounded-observer identifiability.* Minimum number of random interleavings to determine the causal order of an n-event universe with confidence 1−δ; connect the worst case to the 1/3–2/3 conjecture and the Brightwell–Felsner–Trotter bound.
7. **[THEOREM-7]** *Non-posetal classical universes.* Which classical behaviors force universes without any consistent global event poset (Baumeler–Feix–Wolf boundary)? Hypothesis: exactly those whose cheapest realization requires an n-way resource with n ≥ 3 *and* a signaling cycle among ≥ 3 parties (Consensus Theorem as the n-way prototype).
8. **[THEOREM-8]** Categorical restatement of the Round-32 phenomenon: the marginal-support static functor admits no lifting for the (6,3)/(3,6) profiles; find the general obstruction class (C.2). Deliverable: a lifting-diagram whose failure is checkable on small machines.
9. **[CONJECTURE C-1]** Guarded-trace characterization of consistent feedback (C.3).
10. **[CONJECTURE O-2]** Finitely-correlated ⟺ finite-causal-memory realization for 1-D sequential universes (O.4).
11. **[SPECULATION]** ContextPoset Conjecture (O.5) — run the 3-site parity/consensus computations of C(A_B) and attempt the falsification.
12. **[Estimator program]** Dimension/order statistics for computational (non-Poisson) ensembles; define entropy-robust estimators and test on products of chains vs sprinkles at matched N (extends E6).

---

## 10. Prior-art map (exact citations; established vs reformulation vs new)

**Established — causal order as geometry:**
- Bombelli, Lee, Meyer, Sorkin, "Space-time as a causal set," Phys. Rev. Lett. 59, 521 (1987). https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.59.521
- Myrheim, "Statistical geometry" (CERN-TH-4939/88, 1988) — ordering-fraction dimension r(d) = (3/2)C(3d/2,d)^{−1}; Meyer's refinement. See also Surya, "The causal set approach to quantum gravity," arXiv:1903.11544 (review).
- Malament, "The class of continuous timelike curves determines the topology of spacetime," J. Math. Phys. 18, 1399–1404 (1977); and Malament, "Classical General Relativity" (arXiv:gr-qc/0506065) — causal structure determines topology and, up to conformal factor, metric.
- Martin & Panangaden, "A Domain of Spacetime Intervals in General Relativity," Commun. Math. Phys. 267, 563–586 (2006); arXiv:gr-qc/0407094 — globally hyperbolic spacetimes ↔ interval domains; order-theoretic reconstruction.
- Major, Rideout, Surya, "On recovering continuum topology from a causal set" (arXiv:gr-qc/0604124); "Stable homology as an indicator of manifoldlikeness in causal set theory" (arXiv:0902.0434); Rideout & Wallden, "Emergence of spatial structure from causal sets."
- Dushnik & Miller (1941) — order dimension; standard example S_k, dim(S_k) = k; dimension of products of chains. Survey: Trotter, *Dimension Theory*; Trotter, "Comparing Dushnik-Miller Dimension, Boolean Dimension and Local Dimension" (https://trotter.math.gatech.edu/papers/150-Comparing_Dushnik_Miller.pdf).
- Kislitsyn (1968); Fredman; Linial — 1/3–2/3 conjecture; Brightwell–Felsner–Trotter best bound ≈ 0.2764 (https://trotter.math.gatech.edu/papers/98.pdf); recent ε-improvement arXiv:2609.30888.

**Established — concurrency, events, domains:**
- Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," CACM 21(7), 558–565 (1978).
- Nielsen, Plotkin, Winskel, "Petri nets, event structures and domains, part I," Theor. Comput. Sci. 13, 85–108 (1981). https://www.cl.cam.ac.uk/~gw104/PetriNetsPart1.pdf
- Winskel, "Event Structures as Presheaves — Two Representation Theorems," BRICS RS-99-7 (1999). https://tidsskrift.dk/brics/article/view/20064
- Winskel's presheaf models for concurrency (https://www.cl.cam.ac.uk/~mpf23/Mini-courses/2000-01/Winskel.html).

**Established — sheaves, toposes, contextuality, distributed topology:**
- Abramsky & Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," New J. Phys. 13, 113036 (2011); arXiv:1102.0264.
- Isham & Döring, "A Topos Foundation for Theories of Physics" I–IV (J. Math. Phys. 49, 2008; arXiv:quant-ph/0703060 etc.); Döring, "Topos theory and 'neo-realist' quantum theory," arXiv:0712.4003.
- Heunen, Landsman, Spitters, "A topos for algebraic quantum theory," Commun. Math. Phys. 291, 63–110 (2009); arXiv:0709.4364; "Bohrification," arXiv:0909.3468.
- Herlihy & Shavit, "The Topological Structure of Asynchronous Computability," J. ACM 46(6), 1999 (STOC 1993 with Saks–Zaharoglou; and the t-resilient theorem). https://www.cs.yale.edu/homes/aspnes/pinewiki/attachments/CS425%282f%29Schedule/HerlihyShavit1999.pdf
- Birkedal, Møgelberg, Schwinghammer, Kristiansen, "First steps in synthetic guarded domain theory: step-indexing in the topos of trees," LMCS 8(4:1) (2012); arXiv:1208.3596.
- Christensen & Crane, "Causal sites as quantum geometry," arXiv:gr-qc/0410104; "Towards Point-Free Spacetimes," arXiv:2406.15406 (ordered locales — recent adjacent line).

**Established — causal categories, indefinite order, operator algebras:**
- Uijlen & Kissinger, "A categorical semantics for causal structure," LICS 2017; arXiv:1701.04732.
- Joyal, Street, Verity, "Traced monoidal categories," Math. Proc. Camb. Phil. Soc. 119, 447–464 (1996).
- Oreshkov, Costa, Brukner, "Quantum correlations with no causal order," Nat. Commun. 3:1092 (2012); arXiv:1105.4464. Oreshkov & Giarmatzi, "Causal and causally separable processes," New J. Phys. 18, 093020 (2016); arXiv:1506.05449. Araújo et al., "Witnessing causal nonseparability," arXiv:1506.03776.
- **Baumeler, Feix, Wolf**, "Maximal incompatibility of locally classical behavior and global causal order in multiparty scenarios," Phys. Rev. A 90, 042106 (2014); arXiv:1403.7333 — *classical* multiparty correlations incompatible with any predefined global causal order: the boundary theorem for Formulation D's global-poset assumption.
- Fannes, Nachtergaele, Werner, "Finitely correlated states on quantum spin chains," Commun. Math. Phys. 144, 443–490 (1992).
- Slofstra, "The set of quantum correlations is not closed," arXiv:1703.08618; Ji, Natarajan, Vidick, Wright, Yuen, "MIP* = RE," arXiv:2001.04383 (C_qa ⊊ C_qc).
- Gács & Körner, "Common information is far less than mutual information," Problems of Control and Information Theory 2(2), 119–162 (1973). https://cs-web.bu.edu/faculty/gacs/papers/commoninf.pdf
- Witsenhausen, "On sequences of pairs of dependent random variables," SIAM J. Appl. Math. 28(1), 100–113 (1975) — common information determined by the support's zero-pattern (exactly the engine of E4).
- Yao, "Some complexity questions related to distributive computing," STOC 1979 — communication complexity as the two-party resource-cost theory (Kushilevitz–Nisan book for the developed theory).

**Labeling of this memo's own content:**
- [NEW-FORMULATION]: the Ω-fiber skeleton (§1); causal sites + causal empirical models over *past* contexts (§3); static-image/causal-gap dictionary and the Round-32 lifting target (§4); behavior algebras + independence-pattern universes (§5); the forced-topology experiments and their theorem statements (§7 E3–E5); the over-ordering discovery and the estimator-prior critique (§7 E6).
- [REFORMULATION]: E1 (signaling ⟺ forced order); E2 (a compact outputs-only degeneracy counterexample); the Gács–Körner/Witsenhausen engine inside E4; communication-complexity as resource costing.
- [PROVED-HERE + machine-certified]: E3 Connectivity Theorem; E4 Consensus Theorem; E5 necessary conditions; small-case certificates for dimension, identifiability, τ, foliation counts.
- Honest negative: my E3 cycle-conjecture (Ȟ¹-style obstruction) was refuted by E3's own computation; the correct invariant is connectivity (an H₀-level condition). Also recorded: an earlier coin-indexing bug in my brute force briefly produced a plausible-looking but wrong realizability table; it was caught by disagreement with the hand proof of E4 — a concrete argument for the program's "independent certificates" discipline.

---

## 11. Findings / Surprises / Open questions

### Findings
1. A single skeleton — observation functor Ω: Univ → Beh, fibers = realizations, necessary structure = fiber-invariants — cleanly hosts all four proposed mathematical formulations (D/T/C/O), each supplying a different coordinate: causal order, coverage/locality, process/feedback, algebraic resources.
2. Complete solutions at the bottom of the inverse problem: (n = 2) causation is forced exactly by signaling; (outputs-only) no causal structure is forced at all; (Parity-0) the forced shared-information geometry is exactly connectivity; (Consensus) pairwise shared information never suffices for n ≥ 3 — the first rung of a *forced-geometry hierarchy* where stronger behaviors force higher-order resources or causation itself.
3. Sharp small facts about computational universes: intrinsic (Dushnik–Miller) dimension ≥ 3 requires ≥ 6 events (S₃, certified); path-dependent time τ > 0 requires ≥ 5 events (exactly one such universe up to isomorphism); foliation entropy is already 4.58 bits at 4 events; every ≤ 5-event universe has a pair balanced within [1/3, 2/3] over random interleavings, with the N-poset attaining 1/3 exactly.
4. Dimension-recovery from order statistics carries an ensemble prior: deterministic grids are causally over-ordered vs Poisson sprinkles at the same size ([2]⁴ scores r = 13/24 against a sprinkle-calibrated r(4) = 0.1, i.e., *below 2-D*). Geometry-from-order for computational universes needs computational ensemble models, not just counts.
5. The interface typing (which events are free/exogenous vs endogenous) is the single most consequential hidden assumption discovered: it is the difference between "all of causation is deducible" and "nothing is".

### Surprises
1. My own first geometric conjecture (parity forces a cycle — an Ȟ¹-type obstruction, by analogy with cohomological distributed-computing arguments) was **refuted by my own exact computation** (paths and trees realize Parity-0); the true forced invariant is connectivity (H₀-type). The lab earned its keep within one afternoon.
2. Consensus is *unrealizable* on every pairwise shared-information topology for n ≥ 3 — a clean dichotomy: linear parity constraints live at the connectivity level, agreement constraints demand genuinely n-way resources. This gives the brief's "correlations substituting for communication — and when they cannot" a sharp, provable base case.
3. The MIP* = RE / Tsirelson line shows that *realization-geometry separations* (tensor vs commuting) can be as deep as undecidability — suggesting "necessary spacetime" separations are not boutique but fundamental, and worth piloting in classical resource-topology form (Conjecture O-1).
4. A classical multiparty result (Baumeler–Feix–Wolf) already breaks the global-poset assumption for ≥ 3 parties: the "universe = poset" picture of the domain-theoretic lane is falsifiable, and my Consensus Theorem hints the break points are exactly n-way resource demands.

### Open questions
1. Exact forced-topology characterization for GF(2)-affine behaviors at codimension ≥ 2 (Theorem-5's conjectural SDR/2-connectivity tiers); ε-approximate versions; hypergraph (not just pairwise) shared information.
2. Which classical behaviors force non-posetal universes (Theorem-7)? Relate to n-way resources; produce the smallest explicit classical behavior with no global event-poset realization in our resource model.
3. The bounded-observer identifiability problem: how many interleavings (and of what kind) must an observer see to pin down the causal order — with the 1/3–2/3 conjecture as the extremal combinatorics.
4. Categorical restatement of the Round-32 marginal-support non-lifting (Theorem-8), stated so its obstruction class is enumerable on small machines.
5. Derive (not assume) the guard/later modality from commitment irreversibility (T.5/C.3) — the last hidden clock in the topos/process formulations.
6. ContextPoset Conjecture (O.5): compute C(A_B) for parity/consensus and try to falsify.
7. Quantum tier of the hierarchy: does pairwise entanglement vs GHZ-type resources mirror the classical pairwise/n-way dichotomy of E3/E4 exactly (resource-theoretic parallel to the Consensus Theorem)?
8. Ensemble-robust geometry estimators for computational orders (E6 program), including density-normalization-free invariants.

---

## Appendix A: Exact algorithms and key outputs (reproducibility)

All computations ran on this machine today as `python3 - <<'EOF'` heredocs (no files created). Randomized parts use `random.seed(12345)`. Exact arithmetic: integers and `fractions.Fraction` throughout; no floating-point enters any realizability or counting verdict (floats only display r values).

**A.1 Poset enumeration (validated against OEIS A001035).** Enumerate antisymmetric relations by 3-state orientation of each unordered pair (3^C(n,2) candidates); keep transitive ones; dedupe labeled by full ordered-pair bitvector; canonicalize unlabeled by minimal bitvector over all n! relabelings. Output: n=4: 219 labeled / 16 unlabeled; n=5: 4231 / 63 — exact match to the known counts. *(Methodological note: an earlier version keyed bitmasks by one direction per pair only — every poset canonicalized to the antichain's key; caught because unlabeled count collapsed to 1. Invariant keys must encode both directions.)*

**A.2 Linear extensions.** DP/count + recursive enumeration over down-set-closed subsets. Used for: foliation counts (n=4 multiset {1:1,2:3,3:2,4:2,5:1,6:3,8:2,12:1,24:1}); intersection theorem (all 79 unlabeled posets ≤ 5 events pass: every extension respects the order; every incomparable pair flips in some extension); 1/3–2/3 empirical (min over non-chain posets of best pair balance = 1/3 at both n=4 and n=5, attained by the N-poset with nle = 3); Dushnik–Miller dimension (dim 1 iff chain; dim ≤ 2 iff some pair of extensions intersects to the order — all 79 have dim ≤ 2).

**A.3 Standard examples.** S_k: aᵢ < bⱼ iff i ≠ j. |Lin(S₃)| = 48: all 1,128 pairs fail, an explicit triple certifies dim = 3. S₄: |Lin| = 720; all 258,840 pairs fail; 4 coordinate orders (from the embedding aᵢ = eᵢ, bⱼ = 1 − eⱼ into [2]⁴, with a-before-b tie-break) certify dim ≤ 4; the critical-pair argument (bᵢ < aᵢ and bⱼ < aⱼ in one extension would force the cycle aⱼ < bᵢ < aⱼ) gives dim ≥ k for S_k. dim([4]×[4]) = 2 and dim([2]³) = 3 by coordinate witnesses; S₃ ⊆ [2]³ verified.

**A.4 τ (path-dependent time).** For all ordered comparable pairs (x,y) (both label directions — an earlier version checked only x < y in label order and missed the witness), enumerate chains in the interval [x,y], keep inclusion-maximal ones (a chain is maximal iff no interval element inserts between consecutive members), take the length spread. Result: τ > 0 for 0/16 four-event and 1/63 five-event universes; witness relations {(4,0),(4,1),(4,2),(4,3),(0,3),(1,2),(1,3),(2,3)} with maximal chains (4,0,3) [3 events] and (4,1,2,3) [4 events].

**A.5 Ordering fractions.** Exact comparable-pair counts: chain[16]: 120/120 → r = 1; [4]×[4]: Σ(i·j−1) = 100−16 = 84 → r = 7/10; [2]⁴: Σ∏i = 3⁴ = 81 → 65/120 = 13/24. Sprinkles: 300 runs of N = 16 uniform points in the unit d-cube with product order; means: d=2: 0.5116, d=3: 0.2585, d=4: 0.1232 (expected parallelepiped values 0.5, 0.25, 0.125; Myrheim diamond values 0.5, 0.2286, 0.1).

**A.6 Realizability brute force (E3–E5).** Universe: sites 0..n−1; coins = independent fair bits, one per graph edge; site i's output = arbitrary function of its incident coins (function tables enumerated exhaustively; correct **global** coin indexing — an earlier local-indexing bug scrambled tables and produced a plausible-but-wrong verdict table, caught by cross-checking against the E4 hand proof). Verdict = induced distribution exactly uniform on the target support. Outputs: Parity-0 realizable exactly on connected graphs (n = 3 exhaustive: 4/8; n = 4: all 16 trees by the XOR construction, disconnected spot-checks all fail, star/triangle+pendant succeed); Consensus realizable on none of the tested pairwise graphs for n ∈ {3,4}; Indep realizable exactly when ≥ n coins with all sites covered (n = 3: triangle only; n = 4: 4-cycle, triangle+pendant; fails: matching, path, star).

**A.7 E1/E2.** Two-event universes: all four deterministic behaviors b = g(a) checked against chain-with-message vs antichain-with-coin; E2's two universes induced bit-identical laws {(0,0): 1/2, (1,1): 1/2}.

*End of memo.*
