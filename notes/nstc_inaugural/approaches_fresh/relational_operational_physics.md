# Relational and Operational Spacetime: Embedded Observers, Representational Redundancy, and the Line Between Derivation and Analogy

**Lane:** `approaches_fresh` (fresh-investigator lane, Stage 1 inaugural cycle).
**Files read before writing this memo:** `NECESSARY_SPACETIME_PROGRAM.md` only. This is deliberate: per the brief's fresh-investigator protocol (Research strategy, item 4), this memo was produced without exposure to the living manuscript, prior lane notes, or inherited experimental artifacts. Any overlap with existing repository results is therefore *rediscovery to be audited by a non-fresh lane* (§6.7, §8), not silent borrowing.

**Epistemic labels used throughout (the brief's classification discipline):**

- `[EST]` — established literature; independently web-verified this session; exact citation in §9.
- `[STD]` — standard bibliographic fact recalled from memory, whose *content* was verified via a checked secondary source; primary source not re-inspected this session.
- `[UNVER]` — recalled from memory, not re-verified this session; treat as a lead, not as fact.
- `[MODEL]` — a theorem proved inside some model whose correspondence to physical spacetime is contested or partial.
- `[NEW-FORM]` — a new formulation, definition, or experimental design proposed by this memo (not established; possibly rediscovery).
- `[HYP]` — an exact, refutable conjecture; the refuting experiment is specified.
- `[SPEC]` — speculation; no derivation path exists yet; the upgrade path (what would convert it) is stated inline.

**A note on "operational."** Following the operational tradition (Hardy's causaloid and operational GR [EST]; generalized probabilistic theories [EST]), every primitive invoked below must be a *finite, readable or writable datum produced by a mechanism inside the model*. Claims that presuppose an external analyst with global access are *exterior* claims; the brief's question 6 ("What can an observer infer about the universe in which it operates?") demands *interior* claims (§3). Much of this memo is about how much of the literature's rigor survives the move from exterior to interior.

---

## 1. The three relational stances, and why the program needs all three

The phrase "relational spacetime" bundles three distinct commitments that the literature runs together and that our program must keep separate, because they support different claim types and fail in different ways.

**S1. Relational ontology** — physical facts are facts about relations among events/systems, not about absolute objects or absolute position. Historical line: Leibniz against Newton; Mach's critique of absolute inertia; Einstein's *point-coincidence* reasoning, published in the 1916 review paper (the argument is *not* in the 1914 "Formal Foundations" paper, which presents the earlier Entwurf theory — a chronology worth keeping exact, see §9 [2.4–2.6]) [STD, verified via Howard and Norton pages]. Its mature form in general relativity is the **hole argument** (Earman & Norton 1987 [STD]) and its standard resolution, **Leibniz equivalence**: diffeomorphism-related models represent one physical situation [EST]. In Barbour & Bertotti's Machian mechanics, even time and inertial frames are reduced to relative configurations (1977, 1982) [EST]. In quantum theory, Rovelli's relational quantum mechanics makes *facts* relative to interacting systems (1996) [EST].

**S2. Operational epistemology** — a theory is a commitment about *which operations produce which records*. This is the stance of Hardy's causaloid (2005) and operational GR (2016) [EST], of generalized probabilistic theories (Barrett 2007) [EST], of the informational axiomatizations (Chiribella–D'Ariano–Perinotti 2011) [EST], and of process theories with indefinite causal order (Oreshkov–Costa–Brukner 2012) [EST]. It is also the stance of Reichenbach's analysis of synchronization: what is *measured* is the round-trip time; the one-way split is a convention [STD, content verified].

**S3. Representational economy** — a theory's symmetries are redundancies of its encodings; "gauge" names the orbit structure of admissible re-descriptions. The hole argument/Leibniz equivalence is the archetype in physics; in discrete computation, Gorard's Wolfram-model result "updating-order changes ↔ discrete gauge transformations" is the echo (2020) [MODEL; contested correspondence, see §4.4, §5.4].

**Why the program needs all three.** S1 without S2 produces metaphysics that cannot be tested (and, historically, the point-coincidence move shows the repair: relations become *observable coincidences*). S2 without S3 produces naive operationalism that mistakes encoding artifacts for physics (an update schedule mistaken for time; a site-indexing mistaken for space). S3 without S1 and S2 produces mathematics of quotient structures with no operational content. The brief's central question — what properties of spacetime can be *deduced from the computations that must occur within it* — is, in my reading, the demand to run all three at once: primitive data are records (S2), physical content is quotient-invariant under re-description (S3), and no structure may be posited beyond what relational records can bear (S1).

**Claim taxonomy used below** `[NEW-FORM]`. Let a *universe* be a finite formal object `U` (made precise per model in §6), an *encoding* a map of `U` into a data structure, and a *record* the part of an encoding an observer can read. Then:

- **T1 (invariance claim):** a function `f` of encodings is constant on orbits of the admissible re-description group.
- **T2 (identifiability claim):** a structural property `P` is *record-determined*: any two universes yielding the same records agree on `P`.
- **T3 (necessity claim):** every universe realizing a given behavior shares property `P`. (This is the program's core: the "necessary spacetime of computation.")
- **T4 (resource claim):** realizing a behavior under conventions `C` costs at least `r` resources.

Every literature result and every proposal below is typed by this taxonomy. Much confusion in the field is type confusion: proving a T1 and claiming a T3, or exhibiting a T2 failure for a weak observation policy and claiming non-identifiability for all policies.

---

## 2. What is already proved: the hard core, with exact hypotheses

The relevant prior art splits into four bodies. I state each with its exact hypotheses, because the *hypotheses* are where analogy quietly re-enters.

### 2.1 Exterior rigidity: order determines geometry (continuum)

- **Kronheimer & Penrose 1967** axiomatized "causal spaces" from two abstract relations (causal precedence and chronological precedence), deliberately decoupled from manifolds [EST]. This is the founding move of *order-only* spacetime.
- **Hawking, King & McCarthy 1976** defined a topology (the *path topology*) built from timelike curves and showed that for strongly causal spacetimes it determines the causal, differential, and conformal structures [EST].
- **Malament 1977** proved: if `f : M → M'` is a bijection between spacetimes such that `f` and `f⁻¹` both carry future-directed continuous timelike curves to timelike curves, then `f` is a homeomorphism; corollary: the topology of every past- and future-*distinguishing* spacetime is determined by its causal structure; corollary: the HKMcCarthy path topology encodes topological, differential, and conformal structure [EST]. Exact hypotheses matter: the bijection must preserve curves in *both* directions, and the clean "causal structure determines topology" corollary needs the distinguishing condition.
- **Martin & Panangaden 2004** recast globally hyperbolic spacetimes order-theoretically: the causal order makes events a *bicontinuous poset*, the interval topology recovers the manifold topology, and intervals between events form a domain; globally hyperbolic posets and interval domains are equivalent at the category level [EST]. This is the bridge result for our program: domain theory is native to the semantics of computation, so here the "spacetime from order" program and the "computation" program already touch.

**Status:** these are genuine T2 results for an *exterior analyst*: the poset/order structure plus continuity hypotheses are given, and geometry (topology, differential and conformal structure) is determined. What is *not* given anywhere in this line: that the order structure is available to an embedded, resource-bounded observer, or that it arises from computation.

### 2.2 The discrete/operational core: causal sets and kinematic discretization

- **Bombelli, Lee, Meyer & Sorkin 1987** proposed spacetime as a locally finite partial order ("causal set"); Sorkin's program slogan is **"Order + Number = Geometry"** — the order relation supplies light-cone structure and element counts supply volume [EST]. Meyer's dimension estimators (from the Myrheim–Meyer line: Myrheim's unpublished 1978 CERN preprint "Statistical Geometry"; Meyer's 1988/1989 work on causal-set dimension) extract Minkowski dimension from the *proportion of related pairs* in an interval [STD].
- **Rideout & Sorkin 1999/2000** is the key *clock-free dynamics* precedent for our program: "starting from certain causality conditions and a discrete form of general covariance," they derive stochastic *sequential growth* dynamics for causal sets in which the auxiliary growth parameter is not a physical time [EST]. Dynamics without a background clock has already been done in one framework; our program's task is to do it for *arbitrary computation*, and to charge every auxiliary parameter as representational.
- **Benincasa & Dowker 2010** introduced a discrete, Lorentz-invariant-but-nonlocal scalar operator on causal sets approximating `□` (flat) and `□ − ½R` (curved), yielding an approximately local action [EST]; **Belenchia–Benincasa–Dowker 2016** established the continuum limit of the *mean* of the 4D causal-set d'Alembertian over Poisson sprinklings: `□` in Minkowski space, `□ − ½R` in curved spacetime *under stated conditions* (there must exist a frame in which the field varies slowly on the discreteness scale) [EST]. The quantifier discipline here is exemplary: the result is about *expectations over ensembles of discrete structures*, not about individual causal sets.
- **Bombelli, Henson & Sorkin 2009** proved a rigidity theorem of direct relevance to us: there is *no equivariant measurable map from sprinklings to spacetime directions* (even locally); hence an intrinsically defined discrete structure associated with a sprinkling cannot pick a preferred frame, and *no finite-valency graph can be associated to a sprinkling consistently with Lorentz invariance* [EST]. Note the exact title: "Discreteness without symmetry **breaking**."
- **Kleitman & Rothschild 1975** showed the number of partial orders on `n` labeled elements is asymptotically dominated by a special "three-level" class [EST]; the standard reading (used in the causal-set literature) is that almost all finite posets have height three — i.e., *generic* discrete orders are wildly non-manifoldlike. Any "spacetime emerges from order" claim therefore needs a selection principle or a dynamics, not just an order relation [STD reading, see §5.5].

### 2.3 The interpretive/relational line: time, clocks, frames

- **Einstein's point-coincidences:** all spacetime verification reduces to coincidences (worldline intersections, clock-hand meets dial-mark); coordinate distinctions that preserve all coincidences are representational. Published in the 1916 review; formulated in letters of Dec 1915–Jan 1916 in response to the hole argument [STD, verified via Howard's paper and Norton's pages].
- **Reichenbach's ε-convention:** from send/reflection/return times `(t_A, t_B, t'_A)` one may assign `t_B = t_A + ε(t'_A − t_A)` for any `0 < ε < 1`; the *measured* round-trip time is invariant, the one-way split is conventional (Einstein synchronization is `ε = ½`) [STD, content verified via checked secondary sources].
- **Barbour & Bertotti (1977, 1982):** Machian relational dynamics in configuration space; time as change, not a container [EST].
- **Page & Wootters 1983:** a stationary global state can condition relative dynamics: the subsystem "evolves" relative to the clock reading; the idealized setup assumes a noninteracting clock correlated with the system in a stationary joint state [EST]. The interior-time move *inside quantum theory*; the assumptions (stationarity, the existence of the joint state, the clock system) are exactly the resource conventions our program must charge.
- **Quantum reference frames:** Aharonov & Kaufherr 1984 (reference frames attached to finite-mass quantum objects) [EST]; Giacomini, Castro-Ruiz & Brukner ("Quantum mechanics and the covariance of physical laws in quantum reference frames," Nat. Commun. 2019) [EST]. These are the beginnings of a genuine *covariance of descriptions among interior observers* theory.
- **Rovelli 1996 (relational QM):** quantum facts are relative to the systems that interact [EST]. Interpretively radical; formally, a source of interiority discipline.

### 2.4 The computational line: universes as computations

- **Zuse 1969** (*Rechnender Raum*, "Calculating Space"): space computes; one of the founding statements of digital physics [EST]. **Fredkin** ("Finite Nature"): finite state, discrete updates, a cellular-automaton-like substrate [EST]. **Wheeler 1990** ("it from bit"): physical reality from information-bearing yes/no events [STD].
- **Wolfram 2002**, *A New Kind of Science*, ch. 9: causal networks from substitution systems; *causal invariance* (different update orders yielding the same causal structure) proposed as the origin of observer-independent spacetime structure, with the large-scale limit argued to capture the key idea of special relativity [STD; the argument as presented there is conceptual, not a theorem].
- **Wolfram 2020** ("A Class of Models with the Potential to Represent Fundamental Physics," Complex Systems 29(2), 107–536): hypergraph rewriting models; multiway systems; causal invariance proposed to underwrite general covariance [EST as a document; the physics claims are programmatic].
- **Gorard 2020** ("Some Relativistic and Gravitational Properties of the Wolfram Model," Complex Systems 29(2), 599–654; arXiv:2004.14810): proves *within the model* that causal invariance is equivalent to a discrete general covariance, with updating-order changes as discrete gauge transformations, from which a discrete analog of Lorentz covariance is deduced, plus discrete curvature/Einstein-equation analogs [MODEL]. My independent `source_check` on the claim "causal invariance ⇒ relativistic invariance" returned status **unclear (confidence 0.30)**: the within-model theorem is real; the correspondence to physical Lorentz invariance is contested and, per the project's own technical documentation, update-order independence is not automatically full physical Lorentz symmetry, and causal invariance holds only for *some* rules. Aaronson's published review of NKS (predating the hypergraph work) is a standing source of skepticism [STD].
- **Crutchfield & Young 1989** (statistical complexity, ε-machines): reconstructing minimal causal models *from measurement sequences* — the founding result for embedded-observer model inference [EST].

### 2.5 What the union of this literature establishes, and does not

Reading §2.1–2.4 through the T1–T4 taxonomy:

| Body | Established (T-type) | Not established |
|---|---|---|
| Continuum rigidity (§2.1) | T2 (exterior): order + continuity ⇒ topology/conformal structure | T2 for *embedded* observers; T3 (why order is there at all) |
| Causal sets (§2.2) | T1 (Lorentz-invariant discretizations exist at ensemble level); partial T2 (dimension/curvature estimators in the manifoldlike regime) | T3: a dynamics or selection principle producing manifoldlike orders (Kleitman–Rothschild shows generic orders are not manifoldlike) |
| Relational clocks (§2.3) | T1 for specific models (ε-quotient; Page–Wootters conditioning; QRF covariance) | T3: that *only* relational time is needed for arbitrary computation |
| Computational universes (§2.4) | Within-model theorems (Gorard) [MODEL] | T2 and T3 for physics: nonvacuity (which rules?), manifoldlike limits, observer correspondence |

**Reading.** The literature has proved, impressively, that *geometry is not needed as a hypothesis* — order, counts, and records carry more than intuition suggests. It has *not* proved — anywhere, to my current knowledge — that computation *forces* any of this. The program's T3 questions are open territory, and that is the opportunity.

---

## 3. Embedded observers: the interiority constraint

### 3.1 Definitions `[NEW-FORM]`

Work in finite universes throughout (the program's executable laboratory; see §6 for instantiations).

- A **history** is a finite labeled poset `U = (E, ≤, λ)`: events `E`, causal order `≤` (reflexive-transitive antisymmetric), labels `λ` recording component identity, local transition, and payload where applicable.
- An **observer** is a designated set of components `O` together with an **interface**: the set `I_O ⊆ E` of events at which `O` produces or consumes data.
- **Records:** `R_O(U)` is the induced labeled sub-poset on `I_O ∪ ∂I_O` (interface events plus events directly coupling to them), as read by `O`. Weaker **observation policies** coarsen further (bounded probing radius, lossy channels, withheld labels).
- **Epistemic cone:** `Cone(R) = { U' : R_{O}(U') = R }` — the class of universes consistent with records `R`.
- A property `P` of universes is **record-determined** (policy `π`) iff `R(U) = R(U') ⇒ P(U) = P(U')`. This is the exact meaning of "an embedded observer can infer `P`" (T2). 
- **Interiority condition:** any quantity an observer *attributes to the universe* must be a computable function of records *plus* the observer's own internal state; the universe supplies no global parameter to anyone.

Two asymmetries organize everything that follows:

1. **Analyst/observer asymmetry.** Malament's theorem and its relatives are analyst theorems: the causal structure is *given*. For an embedded observer, the causal structure is *inferred through probing*, which is a physical, resource-consuming activity. Invariance that is free for the analyst is expensive for the observer. The exact question is not "is `P` determined by the order?" but "**under which observation policies is `P` record-determined, and what do those policies cost?**"
2. **Convention/mechanism asymmetry.** Reichenbach's ε shows a *convention* (free parameter in the description). A *mechanism* is the opposite: a physical process whose behavior constrains records no analyst can relax by fiat. Confusing the two — treating a convention as a discovery, or a mechanism's regularity as a convention — is the characteristic error of operational theories of time (§4.2, §6.2).

### 3.2 The interior-time thesis, stated exactly

The program's commitment "no primitive global clock" has an exact rendering here `[NEW-FORM]`:

- **(a) Histories are posets.** Any total order exhibited by a history is a *linear extension* chosen by a describer, not part of the universe.
- **(b) Proposition P2 (update-order gauge)** `[NEW-FORM, elementary]`: For a finite poset `(P, ≤)`, let `Lin(P)` be its set of linear extensions. Any two extensions differ by a re-description that adds no causal relations; hence every "time coordinate" `t: P → {1..n}` obtained by numbering along an extension is representational surplus. Claims invariant under `Lin(P)`-renumbering are exactly the claims of the poset. *(Proof: immediate from definitions. Nonvacuity: any poset with more than one linear extension, e.g., the three-element "V." This is the finite echo of Leibniz equivalence, and the cheapest possible Lean target for the program's formal core.)*
- **(c) Time for an observer is conditioning.** Page–Wootters is the interior version: "the state at time τ" = the state conditioned on a clock subsystem reading τ [EST]. In our finite setting: a *clock* is a component whose readable state is a finite chain; "dynamics" is the sequence of conditional states of the rest given the clock's reading. Different clock choices are different descriptions — the quotient (P2's analog *for observers*) is the set of facts invariant across admissible clock re-parameterizations. This is stated as the conjecture **C1** in §6.2.

### 3.3 What remains open (the honest gap)

To my knowledge — and this is the memo's central research claim — *no published theorem performs the Malament construction for an embedded observer*: replacing the analyst's access to all timelike curves by a resource-bounded interior probe, and characterizing what geometric structure is then record-determined. The two nearest neighbors are (i) the causal-set estimation literature (Myrheim–Meyer dimension, Benincasa–Dowker curvature — but these assume the causal set is *given*, exterior access) [STD], and (ii) Crutchfield–Young reconstruction (interior, but with no geometric question attached) [EST]. The gap is exactly the brief's question 6, and it is plausibly *the* differentiating target for this program. Proposed as Model R4 (§6.4) and Conjecture C2.

---

## 4. Symmetry, invariance, and gauge-like redundancy in representation

### 4.1 The exact finite notion

Let `𝔻` be a class of encodings of universes (data structures), and `G` a group acting on `𝔻` (or, when closure fails, an equivalence relation generated by named transformations — see the caveat below). Say `G` is a **hypothesized gauge group** for a theory when its orbits are *declared* to carry no physical distinction. Then:

- A claim is **physically meaningful** only if it is a well-defined function on orbits (T1).
- A candidate invariant `f` is **orbit-complete** iff `f(e) = f(e') ⟺ e' ∈ G·e`: it separates exactly what the gauge does not identify.

Two failure modes, both historically instantiated:

- **FM1 — spurious physics** (gauge treated as real): a coordinate time from a chosen linear extension (P2) treated as a physical clock ordering; a preferred frame read out of a discrete structure that has no preferred frame (the error Bombelli–Henson–Sorkin foreclose for sprinklings [EST]); an update schedule mistaken for dynamics.
- **FM2 — silent loss** (real distinctions treated as gauge): quotienting by too large a group erases testable structure. Example relevant to the brief's "observer-indistinguishable realizations": if two machines with different communication costs are declared "the same computation," T4 questions become unaskable. The group is a *hypothesis to be audited*, never a convenience.

**Caveat `[NEW-FORM]`:** natural re-descriptions (inserting unobservable relay steps, splitting observationally indistinguishable states) are not invertible maps on a fixed encoding class; they are morphisms between classes. The right formalization is an equivalence relation *generated* by named morphism families (a localization/homotopy-style quotient), not a group action. This must be made precise before any orbit-completeness claims are proved — flagged as a formalization task (§8, OQ-3; Lean target L3).

### 4.2 ε as a quotient statement, made finite

Reichenbach's conventionality is exactly a T1 result in the record language: round-trip records determine the round-trip time and the *message poset*, but not the one-way split; the fiber of one-way assignments consistent with fixed round-trip records is the gauge orbit. This *can* be reproduced exactly in a finite laboratory (Model R2, §6.2), where the "conventionality" becomes a theorem about which record-functions are invariant under clock re-parameterizations — no appeal to intuitions about light required. That is the upgrade path from philosophy-of-physics to executable mathematics: **state conventions as fibers of the record map; state mechanisms as invariants of re-description.**

### 4.3 The symmetry trichotomy for finite systems — and a small lemma

For finite configurations there is a basic obstruction `[NEW-FORM]`, worth stating once and using often:

**Proposition P1 (no finite support for noncompact symmetry).** Let a group `G` act on a set `X` such that every orbit is infinite (e.g., translations of `ℤ`, the Lorentz group on `ℝ⁴`). Then no nonempty finitely supported probability measure on `X` is `G`-invariant. *(Proof sketch: invariance forces every atom of mass `c > 0` to be matched on the whole infinite orbit, exceeding unit mass.)* Contrapositive: **a finite configuration cannot carry exact Lorentz-like invariance**; exact invariance for finite structures is available only for "compact-like" actions (finite orbits, e.g., translations on a finite torus index set, where normalized counting measure on an orbit works).

Consequently, "symmetry" in our finite laboratory is *exactly one* of three things — the **trichotomy**:

1. **Rule-level symmetry:** the update law treats sites/labels uniformly (e.g., a translation-invariant rule on a torus-indexed system). Cheap, exact, and says nothing about individual configurations.
2. **Ensemble-level symmetry:** a *distribution* over realizations is invariant (Poisson sprinkling is Lorentz-invariant because the intensity measure is; this is how causal sets get their symmetry [EST]; Bombelli–Henson–Sorkin's theorem then says nothing intrinsic can extract a frame from it [EST]). Requires, per P1, ensembles with infinite support for noncompact groups.
3. **Quotient-level symmetry:** different descriptions by different embedded observers are related by the declared gauge, and the *invariants of that relation* are the physical claims (P2; §4.4).

Design discipline for the program `[NEW-FORM]`: any proposal that "model `M` has Lorentz-like invariance" must declare which leg of the trichotomy it means; otherwise the claim is not well-posed. P1 is a second Lean target (finite counting argument; no measure theory needed).

A second exact design constraint from the literature: Bombelli–Henson–Sorkin's no-go on finite-valency graphs [EST] means that any computational-spacetime model aspiring to Lorentz-like ensemble symmetry **cannot** have bounded-degree communication topologies — locality and exact Lorentz-like ensemble symmetry are in direct tension at the discrete level. The program's "communication topology" assumptions must therefore be declared, and their symmetry-leg named.

### 4.4 Updating order as gauge: the strongest contemporary case study

Gorard 2020 proves, within the Wolfram model [MODEL]: *causal invariance* — all causal graphs isomorphic irrespective of hypergraph updating order — is equivalent to discrete general covariance, with updating-order changes as discrete gauge transformations, from which a discrete Lorentz covariance is deduced. For our program this is the single most instructive contemporary instance of the derivation/analogy boundary, because it splits cleanly into:

- a **T1 theorem** about a quotient (updating order is gauge; invariant = the causal graph), rigorous within the model;
- a **nonvacuity question** (which rules are causal-invariant? the project's own documentation notes causal invariance holds only for some rules, and conflation warnings between confluence and causal invariance exist in the project's bulletins) [STD];
- a **limit question** (do causal-invariant rules produce manifoldlike structure at all? cf. Kleitman–Rothschild genericity in the poset case [EST]);
- an **interiority question** (are the invariant causal graphs and their "Lorentz covariance" available to *embedded* observers through records?).

My `source_check` rated the full physical claim "unclear": within-model theorem, contested physical correspondence [MODEL]. The program should treat this pattern — quotient theorem proved, nonvacuity/limit/interiority open — as the *standard shape* of a 21st-century "relativity from computation" claim, and audit every such claim against the four-part checklist (§5).

---

## 5. Derived consequence vs. analogy: the derivation contract

The brief demands we "carefully distinguish analogy, derived consequence, and speculation." Here is a working contract `[NEW-FORM]`, designed to be auditable by a reviewer lane and, eventually, partially mechanizable.

**Derivation contract D1–D6.** A claim `K` is a *derived physical consequence* of a model only if:

- **D1 (fixed vocabulary):** every term of `K` is either a primitive of the model or previously derived; physics words ("time," "light cone," "dimension," "curvature") enter only through an explicit dictionary entry mapping them to model primitives.
- **D2 (explicit hypotheses and resource conventions):** all quantifiers are fixed; all hidden resources are charged — clocks, schedulers, addressing, initialization, shared randomness, the analyst's own access.
- **D3 (proof or certified experiment):** `K` is either proved (no gaps, no `sorry`-equivalents) or established by an exact, reproducible experiment with independently checkable certificates (integer/Fraction arithmetic, enumeration bounds).
- **D4 (nonvacuity):** at least one constructed instance satisfies the hypotheses, and the family of instances is characterized beyond a single example.
- **D5 (invariance/interiority):** if `K` is about physics rather than bookkeeping, it is stated as a T1/T2 claim about the declared gauge, or as a record-determined property for a named observer policy.
- **D6 (falsifier):** a finite counterexample construction is specified that would refute `K`; if none can even be described, `K` is not yet physical.

**Analogy** = a mapping that transfers vocabulary without satisfying D1–D6. Analogies are *not* worthless: the Mach→Einstein line shows an analogy (relational inertia) becoming a derivational engine (point coincidences → general covariance → the hole argument → Leibniz equivalence [STD]). The correct role of analogy in our program is *hypothesis generation with a mandatory label*, never evidence.

**Applied case studies (calibration of the contract):**

- **Malament 1977** [EST]: satisfies D1–D6 *in the continuum setting* — the canonical derivation of the "order determines geometry" family. Its hypotheses (bijection, both-directions curve preservation; distinguishing conditions for the corollaries) are exactly what D2 forces us to copy into any finite analog.
- **Reichenbach ε** [STD]: D1–D6 *within the round-trip signal model*: a derivation of a *conventionality* (a fiber statement), not of a physical asymmetry. The finite version (R2) should be held to the same standard.
- **Benincasa–Dowker / Belenchia et al.** [EST]: D1–D6 *at the ensemble level* with explicit quantifiers (means over sprinklings; slowly-varying fields; a frame condition). exemplary D2 discipline; the per-instance claim would be a different (false) claim — the quantifier *is* the physics.
- **Page–Wootters** [EST]: D1–D6 within the stipulated quantum setup (stationary joint state; noninteracting clock). The extrapolation "time is nothing but correlation" fails D1 as a universal claim; it is an interpretive slogan, not a derived consequence.
- **Gorard / Wolfram relativity claims** [MODEL]: the within-model quotient theorem satisfies D1–D3 at the model level; D4 (nonvacuity: which rules?), D5 (interiority: which records?), and the manifoldlike-limit question are open, and the physical-Lorentz correspondence is contested (my source check: "unclear"). Verdict: *derived model-consequence; physical interpretation currently an analogy-in-progress.*
- **"It from bit" (Wheeler)** [STD]: fails D1–D6 as stated; a research directive, not a claim.

**The vocabulary-migration failure table** `[NEW-FORM]` — recurring patterns by which analogies masquerade as derivations, to be checked in every lane:

| Migration | The error | The audit question |
|---|---|---|
| "time step" → "time" | analyst's schedule read as physics | Is the schedule in `Lin(P)` (gauge, P2)? Who pays for the scheduler? |
| "neighbors in the graph" → "locality" | encoding artifact read as geometry | Is adjacency orbit-invariant, or site-label-relative? |
| "looks Lorentzian" (e.g., cone-shaped order plots) | visual/numerical resemblance | Which trichotomy leg (§4.3)? What ensemble is invariant? |
| "invariant of our simulation" → "law of physics" | invariance under the wrong group | Is the group declared and is the invariant orbit-complete? |
| "observer sees X" → "X is true" | interior/exterior conflation | Is X record-determined under a stated policy (§3.1)? |
| "dimension estimator returns d" → "space has dimension d" | estimator validity regime ignored | Manifoldlike regime certified? (Kleitman–Rothschild [EST]) |

---

## 6. Testable finite operational models and exact questions

Five models are proposed, ordered by (my estimate of) ratio of expected insight to cost. For each: setting, observation policy, exact questions with `[HYP]` labels, refutation conditions, resource conventions, and non-identifiability targets. All arithmetic is exact (integers, `Fraction`s); all enumerations are brute-force with certificates. None of these has been executed in this lane; they are designs for the program's executable laboratory.

### 6.1 Model R1 — Finite causal spaces and the order→structure question (T2, exterior baseline)

**Setting.** Finite labeled posets `(E, ≤)` with `|E| = n ≤ 6` (labeled poset counts: 1, 3, 19, 219, 4231, 130023 for n = 1..6 [STD, re-verify in lab; OEIS A000112]). Encodings: Hasse diagrams + labelings.

**Questions.**
- **Q1.1 `[HYP]`**: For the observation policy "interval probing of radius r" (an exterior probe may ask, for event pairs within causal distance r, whether `x ≤ y`), characterize the record-determined invariants. Conjecture C3: for r = 1, no invariant separates posets beyond their local skeletons; the minimal r restoring isomorphism-determination is `⌈diam/2⌉`-scale. Refute by exhibiting two posets with identical radius-r probes and different invariant values (a discovery either way).
- **Q1.2 `[HYP]`**: Myrheim–Meyer operational test. Generate exact integer "sprinklings": random points in a finite grid region of `ℤᵈ` with order induced by a fixed causal cone; compute the pair-relation-frequency dimension estimator; measure its bias and variance as a function of density. Question: at what finite densities does the estimator distinguish d = 2 from d = 4 above chance, *for an exterior observer*? This is the calibration baseline every interior experiment (R4) needs.
- **Q1.3 (genericity audit):** verify on enumerated small posets the Kleitman–Rothschild reading (height-3 dominance) and quantify how far "manifoldlike" posets are from typical posets (fraction of posets on n = 5, 6 elements admitting a faithful sprinkling model). Expected result: vanishingly small fraction — an exact, citable obstruction number for any "generic order looks like space" claim.

**Resource conventions.** The probe channel is a declared resource; each query is charged. No scheduler: probes return order facts only, not timestamps.

### 6.2 Model R2 — Operational clocks and the synchrony quotient (T1/T2, interior) — *highest priority*

**Setting.** `k` agents; agent `i` has a private **clock**: a mechanism producing a finite chain of tick-events (readable counter values). Agents exchange messages; a send stamps the sender's current tick index; a receipt stamps the receiver's. Records: the multiset of (send-index, receive-index) pairs plus the message poset. Admissible **re-descriptions**: strictly increasing relabelings of each agent's tick indices ("the clock was coarse/fine"), i.e., tick labels are conventional.

**Exact questions.**
- **Q2.1 → Conjecture C1 `[HYP]`:** *The invariant statistics of distributed clocks are exactly the order-and-coincidence statistics.* Formally: a function of the record multiset is invariant under all tick-relabelings iff it is computable from (i) the message poset and (ii) coincidence/round-trip relations (same-clock bookended comparisons). This is the finite point-coincidence conjecture: it makes Einstein's 1916 dictum a checkable theorem about finite records. Test: exhaustive search over small tick-counts (≤ 5 per agent, k ≤ 3) for invariant functions not generated by (i)+(ii) — any found is a **discovery** (a new invariant class) and a published-quality result; failure to find any, plus an algebraic invariance argument, upgrades C1 toward a theorem.
- **Q2.2 (ε in the small):** Construct the finite Reichenbach fiber: all one-way "durations" consistent with fixed round-trip records; prove the fiber is exactly an `ε`-family. Refutation: a record pattern whose fiber is a single point (conventionality fails — would imply an operational fact I do not currently believe exists) or a strictly larger family.
- **Q2.3 (mechanism vs. convention) `[HYP]`:** Conjecture C4: *clock uniformity is a mechanism property, not a convention.* An agent can certify its clock uniform by exhibiting an internal periodic process whose cycle count is invariant under the relabelings the clock itself survives; certified-uniform pairs then determine durations up to a rational rate ratio measurable by round trips. If C4 holds, Reichenbachian conventionality of *simultaneity* coexists with non-conventional *clock quality* — a sharp, possibly controversial, exactly-testable distinction. (Related literature on slow-transport synchrony exists [UNVER]; audit before claiming novelty.)
- **Q2.4 (no-hidden-clock audit):** Prove that Model R2's records do not determine any total order of *remotely* generated events beyond the poset — i.e., the P2 quotient is record-visible, not merely analyst-visible.

**Resource conventions.** Message channels are counted; every synchronization is paid for by messages. No global tick, no external schedule: the record multiset is the only temporal datum. Refutation artifacts: any construction where two agents' records *do* determine a convention-independent global time would refute the clock-free thesis in its strong form.

### 6.3 Model R3 — Gauge orbits of machine encodings (T1, exterior; base for T3)

**Setting.** Small distributed machines: `w ≤ 2` components, each with `≤ 3` local states, explicit channel set; executions are finite posets of steps. Re-description generators (§4.1 caveat applies — formalize as generated equivalence, not group): (g1) component relabeling; (g2) **relay refinement** (replace a channel by an unmodified-forwarding chain); (g3) interleaving of causally independent steps (P2); (g4) splitting/merging observationally indistinguishable states (a bisimulation-like move).

**Exact questions.**
- **Q3.1:** Canonical forms and complete invariants of the generated equivalence for the small class (exhaustive, certificate-checked).
- **Q3.2 `[HYP]`:** Conjecture C5: *no invariant computable from the committed-state structure alone* (e.g., spectra of state-transition matrices, static observables) *is orbit-complete*; some orbit distinctions require **interference** — probing the running system (e.g., injecting a probe transaction and measuring response structure). The brief indicates the repository has prior evidence in this direction (spectral equivalence of differently-causal systems); framed fresh, the open part is the *lower-bound* direction: prove there exist orbit pairs no static observable separates. Refute by exhibiting an orbit-complete static invariant.
- **Q3.3 (hidden geometry, exact):** Exhibit a declared gauge orbit no embedded observer can detect through the given policies — a **silent quotient**. This is the exact formalization of the danger FM2 (§4.1) and directly supports the brief's "hidden clock/synchronization/geometry" audit: a silent quotient is a place where the analyst's freedom silently deletes physics. Deliverable: smallest machine pair witnessing it, with certificates.

### 6.4 Model R4 — Embedded-observer inference: interior Malament (T2, interior) — *the differentiator*

**Setting.** Generator/inference protocol per the brief's experimental program: Team A generates universes from a declared family (poset dynamics + observation policy + observer placement), publishes *only* the observers' records; Team B, blinded, infers structural properties; predictions are logged before unblinding.

**Exact questions.**
- **Q4.1 → Conjecture C2 `[HYP]`:** *Interior non-rigidity:* there exist pairs of universes with identical interior records but different "geometric" structure (in the finite analog: different order dimension, different interval growth rates, different reachability cones) — even though an exterior analyst with full poset access distinguishes them in the Malament style. Any such pair is a certified **non-identifiability theorem** for the given policy, i.e., a discovery. Measure the *minimum policy strengthening* (probe transactions? horizon extension? cross-observer communication?) that collapses the ambiguity, and its message cost (T4).
- **Q4.2:** Ambiguity lower bounds: given a record set, the size of the epistemic cone (§3.1) is computable for small instances; produce tables (cone size vs. policy strength). These numbers are the program's "observer-indistinguishable realization" tariffs.
- **Q4.3 (horizons):** Define an interior horizon (events an observer cannot probe within budget `B`); measure how record-determination of *global* properties degrades as `B` shrinks. Exact curves, small systems.

**Resource conventions.** All inference runs on records only; the generating team's coordinates, labels, and schedules are withheld (the blinding is precisely the enforcement of §3's interiority condition). Predictions-before-reveal is mandatory, per the brief.

### 6.5 Model R5 — Statistical gauge: priced symmetry (T1/T4)

**Setting.** Finite index sets (torus `ℤ_Nᵈ`); finite group `G` (translations, permutations); "sprinklings" = random embeddings of a fixed `n`-event structure into the index set; exact uniform-orbit distributions (available per P1's compact-like case).

**Exact questions.**
- **Q5.1:** Minimal ensemble size (orbit size) for a radius-`r` observer to be *unable* to extract a preferred frame/location from the sprinkled records: an exact covering/derangement-style combinatorial quantity, computable for small `N, r`. This *prices* symmetry in bits — the entropy of the randomization that restores it — making "symmetry" a T4 resource `[NEW-FORM]`.
- **Q5.2:** Contrast leg with the noncompact case: implement the continuum contrast (Bombelli–Henson–Sorkin) as the `N → ∞` limit of the torus experiments and verify the P1 obstruction numerically (exact integers, no floats): finite-torus invariance exists; any attempted Lorentz-like configuration invariance fails with a certificate.
- **Q5.3 `[HYP]`:** Conjecture C6: hiding an `n`-event structure to probing radius `r` under a transitive group requires orbit size growing at least like a known covering bound — settle the exact growth for the translation group on `ℤ_N²` (candidate: Θ((N/r)²)-style; the point is to have the theorem, not the guess).

### 6.6 Formal targets (parallel Lean track, per the program's commitments)

- **L1:** P2 (linear-extension gauge) — elementary; verify nonvacuity and that the Lean statement says "schedules add no order facts," not a vacuous variant.
- **L2:** P1 (finitary version: counting argument, no measure theory) — elementary; the statement must include the infinite-orbit hypothesis explicitly.
- **L3:** The generated-equivalence formalization of §4.1 (re-descriptions as morphisms, physical = invariants of the generated equivalence) — this is the load-bearing definitional infrastructure for R3/R4 and should be done *before* any orbit-completeness theorem.
- **L4 (later):** C1, C2, C4 as they graduate from conjectures.
Standards: no `sorry`/`admit`/`native_decide`/`unsafe`, no axioms beyond the ambient library, nonvacuity witnesses attached, and independent statement-correspondence review (a reviewer lane must confirm each theorem's English reading).

### 6.7 Rediscovery-risk flags (for the audit lane)

This lane deliberately read nothing of the repository's Round ≤ 37 artifacts. Likely overlaps to audit: R3's static-vs-interference question with the program's known "equivalent static spectral descriptions, different causal execution requirements" and the Round-32 marginal-support counterexample; R4 with "constructive inverse realization of distributed machines" and "observer-indistinguishable realizations"; R2 with "clock-free causal realization / Cadence operationalism"; R5 with "causal streaming capacity" resource accounting. The memo's contribution, if these overlap, is the *relational/gauge framing and the D1–D6 contract*, which I have not seen applied to those artifacts (I have not looked, per fresh-lane protocol).

---

## 7. Speculation (explicitly labeled, with upgrade paths)

- **S1 `[SPEC]` Lorentzian signature from ordering + recordability.** That the *sign* of the emergent metric could be forced by "ordering + local finiteness + interior observability" — nowhere derived; even the causal-set program assumes manifoldlike sprinklings rather than deriving signature. *Upgrade:* a theorem in a Model R4 family showing all record-determined cone structures are "one-timelike-dimensional" in a precise finite sense. *Refute:* a record-determined finite family with Euclidean-signature-like cones.
- **S2 `[SPEC]` Physical gauge groups = automorphism groups of representation orbits.** The idea that what physics calls gauge freedom is exactly the re-description redundancy of a computational encoding — the hole argument and Gorard's updating-order gauge are two data points, not a theory. *Upgrade:* for a nontrivial machine class (R3), exhibit an orbit structure whose complete invariants reproduce a recognizable gauge-theoretic pattern (connection-like, covariant-derivative-like). Otherwise this is analogy.
- **S3 `[SPEC]` Arrow of time = accumulation of irreversible commitments.** Compatible with the brief's stance and with Rideout–Sorkin's gauge-treated growth order [EST]; but no derivation exists that the *asymmetry* of commitments is forced. *Upgrade:* in a clock-free dynamics (R2/R3 hybrid), prove that any record-determined "earlier/later" relation must coincide with the commitment partial order's orientation. 
- **S4 `[SPEC]` Dimension is interior-non-identifiable.** The Myrheim–Meyer estimators are exterior; perhaps *no* interior observer can determine dimension of its universe from feasible records — a clean impossibility theorem if true. *Upgrade:* R4 experiment producing certified dimension-ambiguous record pairs. *Refute:* a policy with feasible cost whose records determine dimension in the manifoldlike regime.
- **S5 `[SPEC]` Observer complementarity.** Two embedded observers with different clock conventions may hold individually consistent, jointly incompatible world-descriptions (resonating with Rovelli's relational facts [EST] and Wolfram multiway branchial observations [MODEL]). No theorem. *Upgrade:* a finite record pair, per R4, with two consistent reconstructions contradicting on a record-determined property — careful: genuine contradiction of *invariants* is impossible by definition; the speculation must be reworded to "contradicting on non-invariant (gauge) descriptions," which is exactly what P2 predicts and hence *not* a discovery. (Included anyway, as an instructive case of how quickly a speculation collapses under the taxonomy.)
- **S6 `[SPEC]` "It from bit" as a derivable limit.** Wheeler's directive as a theorem-to-be: every physical claim reduces to record correlations. *Upgrade:* none currently known; the D1–D6 contract shows what would count.

---

## 8. Findings, surprises, open questions

### Findings
1. The exterior "order determines geometry" program (Kronheimer–Penrose → Malament → Martin–Panangaden) is mathematically mature, including a domain-theoretic bridge directly into the semantics of computation (§2.1). The *interior* (embedded-observer) version appears to be open everywhere — the program's sharpest opening (§3.3, C2).
2. The literature already contains the exact formal patterns our program needs: quotient-theorem + convention-as-fiber (Reichenbach; Leibniz equivalence), ensemble symmetry replacing configuration symmetry (Poisson sprinkling; Bombelli–Henson–Sorkin no-go on finite valency), clock-free dynamics via gauge-treated growth order (Rideout–Sorkin), conditioning-based interior time (Page–Wootters). None of these is about *arbitrary computation*; the program's differentiator is running them there.
3. A precise, small obstruction (P1) shows exact Lorentz-like invariance of finite configurations is impossible, forcing the rule/ensemble/quotient trichotomy (§4.3) — this should be standing design law for every lane that claims a symmetry.
4. The Gorard/Wolfram relativity line supplies the canonical *shape* of modern claims — quotient theorem proved inside the model; nonvacuity, manifoldlike limits, and interiority open; physical correspondence contested (§4.4) — and the D1–D6 contract + vocabulary-migration table (§5) give review lanes an audit instrument for exactly this shape.

### Surprises
1. The point-coincidence argument is *not* in Einstein's 1914 "Formal Foundations" paper but in the 1916 review, with the letters of Dec 1915–Jan 1916 as the crucible [STD, verified]: historical precision matters when we cite the founding move of operational spacetime.
2. Bombelli–Henson–Sorkin's theorem forecloses *finite-valency graphs* under Lorentz-invariant ensembles [EST] — a direct, quantitative tension between "communication topology" assumptions and Lorentz-like symmetry that the program must confront head-on.
3. Benincasa–Dowker's published PRL still contains a known typo per the arXiv v4 comments [EST] — a reminder that even load-bearing references carry version caveats; our manifest discipline (exact versions) is not pedantry.
4. My source_check on "causal invariance ⇒ relativity" returned *unclear (0.30)* — the correct epistemic state for a currently-celebrated claim; the contract in §5 is calibrated to keep our program out of that ambiguity.

### Open questions (ranked)
1. **C1 (synchrony quotient):** exact characterization of re-parameterization-invariant statistics of distributed clock records (§6.2). Smallest scope: `k ≤ 3`, ≤ 5 ticks. Highest value/cost ratio; directly operationalizes "no primitive global clock."
2. **C2 (interior Malament):** which geometric-order properties survive record-determination under interiority (§6.4)? The program's flagship question 6 in miniature.
3. **C4 (mechanism vs. convention):** is clock uniformity certifiable by internal invariance rather than stipulated (§6.2)? Philosophically load-bearing (Reichenbach) and exactly decidable small.
4. **C5 (no static orbit-complete invariant):** the interference lower bound (§6.3); likely overlaps repository artifacts — audit first.
5. **Silent quotients (Q3.3):** smallest machine pair whose gauge orbit is undetectable by every embedded observer — the exact formalization of "hidden geometry."
6. **C6 (priced symmetry):** exact growth of the ensemble size needed to hide structure from radius-r observers (§6.5).
7. **Formalization of re-description equivalence** (L3, §4.1 caveat): morphism-generated equivalence, not group action — required before orbit-completeness claims anywhere.
8. **Manifoldlike selection principle:** by Kleitman–Rothschild, generic orders are height-3; *what dynamics selects manifoldlike orders?* (Rideout–Sorkin is one answer to check against; our T3 ambitions depend on this.)

---

## 9. References (with verification status)

All web verification performed in this working session (2026). "Content verified" = a primary or reliable secondary page was retrieved/read this session; "bibliography [STD]" = journal/volume details recalled, not re-inspected; "[UNVER]" = lead only.

**Exterior rigidity (continuum).**
1. E. H. Kronheimer, R. Penrose, "On the structure of causal spaces," *Math. Proc. Camb. Phil. Soc.* **63**(2), 481–501 (1967). DOI: 10.1017/S030500410004144X. https://www.cambridge.org/core/journals/mathematical-proceedings-of-the-cambridge-philosophical-society/article/abs/on-the-structure-of-causal-spaces/E484C84211A16B0876694B84C68C8F43 — [EST; abstract verified].
2. S. W. Hawking, A. R. King, P. J. McCarthy, "A new topology for curved space–time which incorporates the causal, differential, and conformal structures," *J. Math. Phys.* **17**(2), 174–181 (1976). DOI: 10.1063/1.522874. https://authors.library.caltech.edu/records/6apqj-ep466 — [EST; abstract verified: strongly causal spacetimes; determines causal, differential, conformal structures].
3. D. B. Malament, "The class of continuous timelike curves determines the topology of spacetime," *J. Math. Phys.* **18**(7), 1399–1404 (1977). DOI: 10.1063/1.523436. https://pubs.aip.org/aip/jmp/article-abstract/18/7/1399/460709/ — [EST; abstract + hypotheses verified: bijection preserving future-directed continuous timelike curves both directions ⇒ homeomorphism; corollaries for past- and future-distinguishing spacetimes; HKMcCarthy path topology codes topological/differential/conformal structure].
4. K. Martin, P. Panangaden, "A domain of spacetime intervals in general relativity," arXiv:gr-qc/0407094. https://arxiv.org/abs/gr-qc/0407094 — [EST; abstract verified: globally hyperbolic; bicontinuous posets; interval topology recovers manifold topology; interval domains].

**Causal sets and discrete orders.**
5. L. Bombelli, J. Lee, D. Meyer, R. D. Sorkin, "Space-time as a causal set," *Phys. Rev. Lett.* **59**(5), 521–524 (1987). DOI: 10.1103/PhysRevLett.59.521. https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.59.521 — [EST].
6. R. D. Sorkin, "Causal Sets: Discrete Gravity (Notes for the Valdivia Summer School)," arXiv:gr-qc/0309009 (notes prepared Jan 2002; posted Sep 2003). https://arxiv.org/abs/gr-qc/0309009 — [EST]. Slogan "Order + Number = Geometry" verified in Sorkin's program documents, e.g. https://perimeterinstitute.ca/personal/rsorkin/some.papers/132.dice08.pdf (p. 5) and https://www.einstein-online.info/en/spotlight/causal_sets/.
7. D. P. Rideout, R. D. Sorkin, "Classical sequential growth dynamics for causal sets," *Phys. Rev. D* **61**, 024002 (2000). DOI: 10.1103/PhysRevD.61.024002; arXiv:gr-qc/9904062. https://journals.aps.org/prd/abstract/10.1103/PhysRevD.61.024002 — [EST; abstract verified: derived from causality conditions + discrete general covariance; stochastic sequential growth].
8. D. M. T. Benincasa, F. Dowker, "The Scalar Curvature of a Causal Set," *Phys. Rev. Lett.* **104**, 181301 (2010); arXiv:1001.2725 (v4; note: arXiv comments record a corrected typo in Eq. (3) and `n(x,y)` definitions; published version still contains the typo). https://arxiv.org/abs/1001.2725 — [EST; abstract verified: Lorentz-invariant nonlocal operators approximating `□` (flat) and `□ − ½R` (curved)].
9. A. Belenchia, D. M. T. Benincasa, F. Dowker [author line: UNVER beyond arXiv submitter A. Belenchia; audit], "The continuum limit of a 4-dimensional causal set scalar d'Alembertian," *Class. Quantum Grav.* **33**, 245018 (2016); arXiv:1510.04656 (v2). https://arxiv.org/abs/1510.04656 — [EST; abstract verified: mean over Poisson process → `□` in 4D Minkowski; `□ − ½R` in curved spacetime under stated conditions; slowly-varying-field frame condition].
10. L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," *Mod. Phys. Lett. A* **24**, 2579–2587 (2009); arXiv:gr-qc/0605006. https://arxiv.org/abs/gr-qc/0605006 — [EST; abstract verified: no equivariant measurable map from sprinklings to directions; no preferred frame intrinsic to sprinkled structures; no finite-valency graph consistent with Lorentz invariance].
11. D. J. Kleitman, B. L. Rothschild, "Asymptotic enumeration of partial orders on a finite set," *Trans. Amer. Math. Soc.* **205**, 205–220 (1975). DOI: 10.1090/S0002-9947-1975-0369090-9. https://www.ams.org/journals/tran/1975-205-00/S0002-9947-1975-0369090-9/home.html — [EST; abstract verified: `P_n = (1+O(1/n))Q_n`, dominated by a special class; "height-3 dominance" reading is standard [STD]].
12. J. Myrheim, "Statistical Geometry," CERN preprint TH-2538 (1978), unpublished — [STD; verified via the QMUL causal-set bibliography: https://webspace.maths.qmul.ac.uk/p.j.cameron/csgnotes/causetbib.pdf]. D. A. Meyer, "The Dimension of Causal Sets" (Syracuse preprints 1988; MIT PhD thesis 1989). https://dspace.mit.edu/entities/publication/b758cff4-ba2a-4488-b396-1f2fe203300e — [STD; the pair-proportion dimension estimator line].

**Relational/interpretive line.**
13. A. Einstein, "The Foundation of the General Theory of Relativity," *Annalen der Physik* **49** (1916) — point-coincidence argument [bibliography STD]. Verified via: D. Howard, "Einstein on the 'Point-Coincidence' Argument" (https://burkeinstitute.caltech.edu/documents/8072/howard.pdf: argument published in the 1916 review; letters of 26 Dec 1915 and 3 Jan 1916) and J. D. Norton's pages (https://sites.pitt.edu/~jdnorton/teaching/HPS_0410/chapters/significance_GR_hole_argument/significance_GR_hole_argument.html), which also establish that the 1914 "Formal Foundations" (Entwurf) paper is *not* the source.
14. J. Earman, J. Norton, "What Price Spacetime Substantivalism? The Hole Story," *Br. J. Phil. Sci.* **38**(4), 515–525 (1987) [bibliography STD; text verified: https://pages.jh.edu/rrynasi1/spacetime/eprints/Earman%2BNorton1987WhatPriceSubstantivalismTheHoleStory.pdf]. See also "The Hole Argument," *Stanford Encyclopedia of Philosophy*: https://plato.stanford.edu/entries/spacetime-holearg/ [EST; Leibniz equivalence as standard resolution].
15. H. Reichenbach, *The Philosophy of Space and Time* (orig. *Philosophie der Raum-Zeit-Lehre*, 1928; Dover ed. 1958) [bibliography STD]. ε-convention content verified via https://users.ox.ac.uk/~orie2304/SR_book.pdf §7.2 (pp. 79 f.) and https://sites.pitt.edu/~jdnorton/teaching/HPS_0410/chapters/significance_conv_sim/. Slow-transport literature exists: "Conventionality of slow-transport synchrony," PSA Proceedings (Cambridge): https://www.cambridge.org/core/journals/psa-proceedings-of-the-biennial-meeting-of-the-philosophy-of-science-association/article/abs/conventionality-of-slowtransport-synchrony/3F9195BB903776CD461BD81352EC604E [content UNVER].
16. J. B. Barbour, B. Bertotti, "Gravity and inertia in a Machian framework," *Il Nuovo Cimento B* **38**(1), 1–27 (1977); "Mach's principle and the structure of dynamical theories," *Proc. R. Soc. Lond. A* **382**, 295–306 (1982) — [EST; verified via philarchive/philsci listings].
17. D. N. Page, W. K. Wootters, "Evolution without evolution: Dynamics described by stationary observables," *Phys. Rev. D* **27**(12), 2885–2892 (1983). DOI: 10.1103/PhysRevD.27.2885 — [EST; verified: stationary joint state; conditioning on clock; noninteracting clock assumption].
18. Y. Aharonov, T. Kaufherr, "Quantum frames of reference," *Phys. Rev. D* **30**(2), 368–385 (1984). DOI: 10.1103/PhysRevD.30.368 — [EST].
19. M. Giacomini, E. Castro-Ruiz, Č. Brukner, "Quantum mechanics and the covariance of physical laws in quantum reference frames," *Nature Communications* (2019). https://www.nature.com/articles/s41467-018-08155-0 — [EST; title/journal verified].
20. C. Rovelli, "Relational Quantum Mechanics," *Int. J. Theor. Phys.* **35**(8), 1637–1678 (1996). DOI: 10.1007/BF02302261; arXiv:quant-ph/9609002 — [EST].

**Operational/quantum frameworks.**
21. L. Hardy, "Probability theories with dynamic causal structure: a new framework for quantum gravity," arXiv:gr-qc/0509120 (2005). https://arxiv.org/abs/gr-qc/0509120 — [EST; causaloid].
22. L. Hardy, "Operational General Relativity: Possibilistic, Probabilistic, and Quantum," arXiv:1608.06940 (2016). https://arxiv.org/abs/1608.06940 — [EST; op-space from scalar fields; diffeomorphism treatment; 235 pp.].
23. J. Barrett, "Information processing in generalized probabilistic theories," *Phys. Rev. A* **75**, 032304 (2007). DOI: 10.1103/PhysRevA.75.032304; arXiv:quant-ph/0508211 — [EST].
24. G. Chiribella, G. M. D'Ariano, P. Perinotti, "Informational derivation of quantum theory," *Phys. Rev. A* **84**, 012311 (2011). DOI: 10.1103/PhysRevA.84.012311; arXiv:1011.6451 — [EST; purification postulate; essential uniqueness of purifications via reversible transformations].
25. O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* **3** (2012). https://www.nature.com/articles/ncomms2076; arXiv:1105.4464 — [EST; process matrices; causal order not assumed fundamental].

**Computational universes.**
26. K. Zuse, *Rechnender Raum* (Vieweg, 1969); English: *Calculating Space* (MIT Technical Translation, 1970). Springer listing: https://link.springer.com/book/10.1007/978-3-663-02723-2; translation scan: https://sidoli.w.waseda.jp/Zuse_1969_Rechnenderaum_Intro.pdf — [EST].
27. E. Fredkin, "Finite Nature." https://digitalphysics.org/Publications/Fredkin/Finite-Nature/ — [EST; proposal, not established physics].
28. J. A. Wheeler, "Information, Physics, Quantum: The Search for Links," in W. Zurek (ed.), *Complexity, Entropy, and the Physics of Information* (Addison-Wesley, 1990) [bibliography STD; essay verified via https://scienceplusplus.org/visions/assets/Wheeler1989.pdf and https://cqi.inf.usi.ch/qic/wheeler.pdf].
29. S. Wolfram, *A New Kind of Science* (Wolfram Media, 2002), ch. 9 §9.13 (causal networks; causal invariance and relativity). Excerpt PDF: https://files.wolframcdn.com/pub/www.wolframscience.com/nks/nks-ch9-sec13.pdf — [STD; the relativity argument there is conceptual, not a theorem].
30. S. Wolfram, "A Class of Models with the Potential to Represent Fundamental Physics," *Complex Systems* **29**(2), 107–536 (2020); arXiv:2004.08210 (v2, Oct 2020). https://arxiv.org/abs/2004.08210 — [EST as a document; physics claims programmatic].
31. J. Gorard, "Some Relativistic and Gravitational Properties of the Wolfram Model," *Complex Systems* **29**(2), 599–654 (2020); arXiv:2004.14810 (v2, Oct 2021). https://arxiv.org/abs/2004.14810 — [MODEL; abstract verified verbatim: causal invariance ⇔ discrete general covariance; updating-order changes ↔ discrete gauge transformations; discrete Lorentz covariance deduced; discrete Einstein-equation analogs]. Project documentation caveats: https://www.wolframphysics.org/technical-introduction/ (causal invariance holds only for some rules; confluence/causal-invariance distinctions in https://bulletins.wolframphysics.org/2020/). Independent assessment: my `source_check` returned status *unclear* (confidence 0.30) for the physical-Lorentz-invariance claim; S. Aaronson's review of NKS: https://scottaaronson.com/papers/nks.pdf (predates the hypergraph model).
32. J. P. Crutchfield, K. Young, "Inferring statistical complexity," *Phys. Rev. Lett.* **63**, 105–108 (1989). DOI: 10.1103/PhysRevLett.63.105 — [EST; ε-machines; minimal model reconstruction from measurement sequences].

**Not cited (leads for other lanes, [UNVER]):** categorical/process-theoretic operational frameworks (e.g., Coecke–Kissinger); causal dynamical triangulations; energetic causal sets; Pearl-type causal inference formalism; Bridgman's original operationalism. None of these was needed for the load-bearing claims above; each should be verified before use elsewhere.

---

## Appendix A. Correspondence to the program's foundational commitments

| Commitment (brief) | Where this memo operationalizes it |
|---|---|
| No primitive global clock | P2 (schedules are linear extensions = gauge); Model R2 (clocks as mechanisms, synchrony quotient, C1); Rideout–Sorkin precedent [EST] |
| Time from causal relationships and local commitments | R2 records; Page–Wootters conditioning as interior time; S3 (labeled SPEC) |
| No background lattice/metric/foliation | R1 (order-only); trichotomy §4.3; P1 obstruction; BHS finite-valency constraint [EST] |
| Distinguish causal order / logical dependence / communication / observation / synchronization / representation | §3.1 records vs. poset; §4.1 gauge vs. mechanism; D2 audit; R2 message costs |
| Expose hidden coordination/addressing/communication/initialization | FM1/FM2 failure modes; Q3.3 silent quotients; R5 pricing symmetry; D2 |
| Which conclusions depend on which assumptions | Hypotheses attached to every §2 result; D1–D6; vocabulary-migration table |
| Counterexamples as discoveries | C1–C6 all have explicit refuting constructions; Q4.1 ambiguity certificates |
| Prior-art discipline with exact versions | §9 with verification status, versions, and caveats (incl. Benincasa–Dowker typo note) |
| Formal Lean track in parallel | §6.6 L1–L4 with nonvacuity and statement-correspondence requirements |

**End of memo.** This memo makes no claim that any proposed conjecture is true; every `[HYP]` carries its refutation protocol, and every `[SPEC]` carries its upgrade path. Fresh-lane independence was maintained throughout: no repository artifact, manuscript, or sibling lane was read.
