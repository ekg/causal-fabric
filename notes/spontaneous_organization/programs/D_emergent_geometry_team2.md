# Lane D, Team 2 — Emergent Geometry from Self-Maintenance

**Status.** Independent theory note, pre-experimental. Lane D (Emergent Geometry) of the
Spontaneous, Self-Maintaining Organization program. Governed by `DIRECTION.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`, `notes/spontaneous_organization/orientation.md`
and `notes/spontaneous_organization/protocol.md`. This note adds no entries to any
`claims.tsv`; it proposes definitions and discriminating experiments for the Lane D
experimental team. No physical, quantum, curvature or agency lift is claimed.

---

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions does a universe of
   locally interacting, initially interchangeable components generate a geometry that is
   *required for* its own continued organization, rather than supplied to it or imposed
   by an observer? This addresses `DIRECTION.md` "From causal relationships to physics"
   (Relativity and geometry: which notions of distance or dimension become identifiable;
   whether a shared, observer-independent large-scale structure emerges) and "Cutting
   directions" 3–4 (emergence in computational worlds; common fabric and dynamical
   geometry).
2. **Alternative explanations and assumptions.** Apparent geometry may be (i) an artefact
   of supplied adjacency, an interaction index or a lattice; (ii) what a bounded observer
   can infer from an interface; (iii) an invariant of a supplied causal order; (iv) forced
   in every realizer of a behaviour; (v) a large-size/long-time scaling limit; or (vi) a
   relabeling-invariant functional of operational structure. Competing mechanisms that
   can mimic geometry: low diameter/small-world density, latent hyperbolic space,
   order+number causal sets, dissipation gradients, and repair closure. This note assumes
   finite clockless worlds, declares disturbance and scheduler classes as parameters, and
   takes an event's enabling structure (not a supplied graph) as primitive.
3. **Advance, boundary and failure.** Advance = an operational, organization-indexed
   object built from repair requirements (Definitions 1–5) together with an explicit
   non-implication map across the six geometry notions. Boundary = counterexamples and
   limits separating the notions (low-diameter controls; dead supplied edges; cyclic
   role closure versus acyclic event order; Lorentz finite-valency obstruction). Failure =
   reporting a supplied graph metric or a fitted scalar as "emergent geometry"; treating
   an `n ≤ 5` witness as an emergent-dimension result; or adding physical curvature claims
   without extra axioms.
4. **Avoiding count/checklist progress.** The definitions and diagnostics below are to be
   judged only by whether they separate worlds sharing every declared viability signature
   and whether they survive relabeling, re-encoding and coarse-graining. Test counts,
   tamper probes, theorem counts and Lean/checker passes are verification scaffolding, not
   progress on the conceptual question.
5. **Unresolved and possible redirection.** The decisive open question is whether the
   ablation-based maintenance object has content beyond the existing operational/dependency
   geometry; if it collapses (test T3 in §5), the lane should redirect to separator profiles
   of the recovered operational structure and to bounded-observer identifiability rather
   than to a new scalar "dimension".

---

## 1. Primitive setting: worlds, disturbances, organizations

A **world** `W` is a clockless asynchronous system of components with local states, a set
of legal local **events** (each transforming a finite participant set and enabled by a
condition on local states), and legal finite **histories** built from enabled events.
Events have a generated causal/dependency order (an event depends on the events whose
writes enabled it); independent events admit several linearizations of one causal history.
No global clock, lattice, metric, foliation or supplied interaction graph is assumed; if a
supplied potential connectivity or index is used it is labelled `G_sup` (below).

A **disturbance family** `D` is a declared set of admissible context changes (component
loss/death, decay, forced state change, disablement for `t` steps, joint losses). A
**scheduler class** `S` declares which internal continuations count: existential legal
continuation, all fair schedules, or an explicit endogenous stochastic law. These must be
reported separately; existential reachability, typicality and fair robustness are the
program's levels 2–4, not interchangeable.

An **organization predicate** `O` on histories is **self-maintaining under `(D,S)`** iff
(i) `O` is nonempty; (ii) for every `h ∈ O` and every admissible `δ ∈ D`, some
`S`-admissible continuation using only internal events restores `h ∈ O`; (iii) `O` is
non-trivial: for at least one `δ`, a do-nothing continuation is not in `O`, so at least
one internal event is required (this excludes static persistence); and (iv) no external
structure-installation event or hidden coordinator is allowed. This sits at level 5 of the
seven-level scheme (self-maintenance without external repair), stated here in the robust
form `∀h∈O`; weaker `∃`-repair variants over a nonempty `C⊆O` may be declared as explicit
specializations. It does not assert generativity (level 6) or unboundedness (level 7),
and none of the geometry claims below assume those levels.

An **interface specification** `I = (interventions, readouts, horizon)` declares what an
observer may do and see. The full-behaviour *role quotient* `≡_O` uses all legal events
and interventions; the bounded quotient `≡^B_O` truncates at horizon/budget `B`. The
difference between the two is the difference between intrinsic and recoverable structure
(§2).

---

## 2. Six geometry notions, applied to self-maintenance

Let `Geo_O(W; D, S)` be the self-maintenance geometry defined in §3. All six notions refer
to it as the object whose status is being queried.

### 2.1 The six notions

1. **Supplied geometry (`G_sup`).** Any graph, metric, coordinate, index or lattice
   written into `W`'s specification. It is a parameter of the model, not an identified
   property. The in-repo pair `h06`/`h07` refutes its identification with anything
   observable: `h06` carries a supplied edge `0→3` with supplied distance `d_G = 1` while
   operational distance is `d_op = 3` (witness word `[1,2,3]`), and `h06`/`h07` have
   identical rules and all 832 queried behaviours (`notes/necessary_causal_geometry/stage1/
   lanes/A_accessibility.md`, `F_foundational_adversarial.md`). A supplied edge is
   neither recoverable nor necessary.
2. **Recoverable geometry (`G_rec(I,B)`).** Given an interface `I` and budget `B`, a
   geometric predicate `P` is recoverable iff `P` has a common value on every world
   compatible with the observed `I,B` traces. This is identifiability in principle, not
   algorithmic feasibility. Finite exact precedents: the Stage-2 non-identifiability
   certificates `dead_shortcut_n4/clean_chain_n4` and
   `dead_cycle_n4/cycle_full_n4` have identical all-query behaviour while their supplied
   edges differ (`notes/necessary_causal_geometry/stage2/report.md` §3). General limits:
   in anonymous networks the maximal local information is the infinite labelled view tree
   (Yamashita & Kameda 1996, Def. 1 and §3); bounded views are truncated universal covers,
   and universal-cover/color-refinement indistinguishability limits the identifiability of
   non-isomorphic graphs; separating truncated covers can require depth `(2−o(1))n` and
   color stabilization `(1−o(1))n` rounds (Krebs & Verbitsky 2015, abstract). Linial (1992,
   Theorem 2.1) gives radius-`t` district lower bounds for local
   distributed tasks. Hence most geometry is not recoverable from sublinear anonymous
   observation.
3. **Intrinsic geometry (`G_int`).** The full-behaviour `Geo_O(W; D, S)` of Definition 5:
   computed from the world's causal/enabling structure and the declared intervention class,
   with labels and presentation order removed. It is intrinsic relative to the declared
   `(O, D, S)` and primitive language — not to a supplied presentation. Precedents:
   operational distance from single-component interventions (Stage 1 Lane A); causal-set
   timelike distance as the longest-chain length (Rideout & Wallden 2009, §II.1); the
   Hawking–King–McCarthy–Malament theorem that causal order determines conformal geometry
   in the continuum (Surya 2019, §2 Theorem 2.1; Hawking et al. 1976; Malament 1977).
4. **Necessary geometry (`G_nec(C)`).** For an explicitly declared class `C` of admissible
   worlds and a behaviour/interface specification, a property `P` is necessary for `O`
   over `C` iff every `W ∈ C` realizing `O` satisfies `P`. The class must be named; over
   unconstrained worlds necessity is easily vacuous. An in-repo model of a non-vacuous
   class-relative lower bound is `op_cone_lower_bound` (`RespectsDeps` worlds: any word
   producing a difference at `v` from states differing only at `u` contains a dependency
   path of length `≤ |w|`; `notes/necessary_causal_geometry/stage1/lanes/A_accessibility.md`).
   Necessity is universal ("must appear in all realizations"); existence is different and
   does not justify a necessity claim.
5. **Emergent geometry (`G_em`).** A limit statement about a family `{W_n, O_n}`: there is
   a declared coarse-graining/scale map and a conditional distributional or scaling limit
   `g` such that a declared vector of representation-invariant diagnostics of
   `Geo_{O_n}(W_n)` converges to `g` over a declared scaling window and is stable across
   micro-rule families in a stated universality class. A single fitted finite-world
   invariant is not emergence; a limit need not be unique. The causal-set programme
   supplies the right caution: an order invariant such as the Myrheim–Meyer ordering
   fraction `r = 2R/(n(n−1))` (or `⟨R⟩/⟨n⟩² = f_0(d)`) identifies `d` for sprinklings,
   but this is explicitly an "`O`-Hauptvermutung" — limited agreement of an order invariant
   with a manifold invariant, not manifold-likeness (Surya 2019, §4.1; Myrheim 1978;
   Meyer 1988).
6. **Representation-invariant geometry (`G_inv`).** A functional `F` on `Geo_O` is
   representation-invariant if `F(W)=F(W')` for every `W'` obtained from `W` by (a)
   relabeling components/events, (b) a bijective re-encoding of local states preserving the
   declared interface and interventions, (c) replacing a history by another linearization
   of the same causal event set, or (d) a declared coarse-graining. Caveats: supplied-graph
   automorphism orbits are *not* behaviourally invariant — in `h06` the dead supplied edge
   breaks the `C5` cyclic symmetry into four singleton orbits although the behaviour equals
   `h07` (Stage 1 Lanes B, F). Behavioural quotients must therefore be coinductive/
   bisimulation quotients, not supplied-graph automorphism orbits. Bounded quotients remain
   depth-dependent (item 2), so depth/interface sensitivity must be reported.

### 2.2 Logical independence (non-implication ledger)

| Proposed implication | Status and witness |
|---|---|
| supplied ⇒ recoverable | **False.** `h06`/`h07` (832/832 identical behaviours, different supplied edges); Stage-2 certificates. |
| recoverable ⇒ intrinsic-unique | **False.** Same interface, different hidden causal realizations; the interface fixes a predicate, not one bearing structure (Stage-2 pairs). |
| intrinsic ⇒ recoverable with bounded `I,B` | **False in general.** Anonymous views/universal covers and local-radius limits: Yamashita–Kameda 1996; Linial 1992 Theorem 2.1; Krebs–Verbitsky 2015. |
| necessary ⇒ emergent | **Not in general.** A forced local property (e.g. a support path) need not produce any large-scale limit geometry. |
| emergent ⇒ necessary | **Not in general.** Universality permits many micro-realizers of one scaling limit; necessity must be proved separately over `C`. |
| representation-invariant ⇒ intrinsic | **Not as an implication.** Invariance is a meta-property of a functional; functionals of supplied presentations can be invariant under relabelings. |
| supplied ⇒ necessary | **False.** Dead supplied edge `h06`. |
| necessary ⇒ supplied | **False.** Transitive/enabling consequences can be forced with no supplied graph or index. |

All rows are conceptual/logical except the explicitly witnessed rows; the table is the
program's separation discipline, not a theorem about a particular material realization.

---

## 3. Self-maintenance geometry: formal definitions

The proposal is to build geometry from **what the organization needs in order to be
recoverable**, not from background adjacency.

**Definition 1 (restoration cost).** For `h ∈ O`, `δ ∈ D` and declared scheduler class
`S`, let

```
c_O(h, δ)  = min { |e| : h·δ·e ∈ O, e an S-admissible internal continuation },
```

taking `c_O(h,δ)=∞` if no such continuation exists; let `c_O(δ) = sup_{h∈O} c_O(h,δ)` be
the worst-case restoration cost. Where `S` is stochastic, also report the restoration
probability `π_O(h,δ)`; where `S` is fair, also report the worst cost over fair schedules.
Existential `c_O`, typical `π_O` and fair-robust cost must not be conflated.

**Definition 2 (vital cuts and support).** Let `X_O` be the role set (Definition 4). For
`A ⊆ X_O`, let `c_O^{-A}(δ)` be the restoration cost in the restricted world in which every
event having a participant of a role in `A` is forbidden. For `δ` with `c_O(δ) < ∞`, call
`A` a **vital cut for `δ`** iff `c_O^{-A}(δ) = ∞`, and let `V_min(δ)` be the
inclusion-minimal vital cuts. `κ_O(δ) = min{|A| : A ∈ V_min(δ)}` is the smallest joint
loss the organization cannot repair from (the **robustness margin**); `κ_O(x) = min_{δ∈D_x}
κ_O(δ)` for disturbances localized to roles `x`. A role `y` is **individually necessary**
for `x` if `{y} ∈ V_min(δ)` for some `δ ∈ D_x`; this is the special no-redundancy case.
The full structure is the **cut hypergraph**

```
K_O = { V_min(δ) : δ ∈ D, c_O(δ) < ∞ }.
```

*Redundancy is handled correctly:* if a disturbance at `x` can be repaired by either of two
disjoint routes `y1` or `y2`, neither `{y1}` nor `{y2}` is a vital cut; the minimal vital
cuts are cross-route sets of the form `{one role from each route}` of size ≥ 2. A definition
by single-role ablation alone would wrongly report "no dependence" here, so the hypergraph
(rather than a simple directed graph) is the primitive object.

**Definition 3 (repair hypergraph).** For each `δ ∈ D`, `h ∈ O`, let `E_min(h,δ)` be the
inclusion-minimal `S`-admissible event sets restoring `O`; label each by the set (or
multiset) of roles of its participating components and collect these labels as the
**repair hypergraph** `H_O`. `K_O` records what cannot be lost; `H_O` records the positive
repair routes actually used. Neither is supplied adjacency.

**Definition 4 (role quotient).** Two component positions/event participants are the same
role, `x ≡_O y`, iff there is a bijection between the disturbances/interventions localized
at them under which all restoration-cost tables, ablation tables and observable traces
agree (full version `≡_O`); `≡^B_O` truncates traces at announced budget `B`. This is a
behavioural congruence (bisimulation/Myhill–Nerode style), not a supplied-graph
automorphism orbit. If a relation such as `V_min(δ)` fails to descend to the quotient,
that failure must be reported (the quotient was too coarse or the interface under-specified).

**Definition 5 (self-maintenance geometry).**

```
Geo_O(W; D, S) := isomorphism class of ( X_O , K_O , H_O , c_O|_D ).
```

**Organization-indexed, not world-indexed.** Different predicates `O` (and different
`D,S`) in the same `W` may yield non-isomorphic `Geo_O`; the same `O` across different `W`
may yield isomorphic `Geo_O`. A claim about "the geometry of `W`" therefore requires
showing invariance across the relevant organizations/disturbance classes or explicitly
declaring the index. This is the main conceptual difference from causal-set geometry (which
is world-level); it also prevents reading a geometry off one chosen viability predicate.

**Elementary necessary facts (over the stated finite class; no novelty claimed).**

- *Lemma 1 (vital cuts exist and are nonempty).* Let `X_O` be finite and let `δ` satisfy
  `1 ≤ c_O(δ) < ∞`. Since forbidding all roles blocks every restoration,
  `V_min(δ)` is nonempty and every `A ∈ V_min(δ)` satisfies `1 ≤ |A| ≤ |X_O|`; so
  `κ_O(δ) ≥ 1`. If `δ` disables role `x` and a do-nothing continuation does not restore
  `O`, every minimal repair uses at least one role outside `x`. (Immediate from
  Definitions 1–2; recorded to rule out vacuous necessity.)
- *Lemma 2 (closure cycles under individual necessity).* On a finite role set, if every
  role `x` in a subset `X'` has some disturbance `δ_x` with an individually necessary role
  `y ∈ X'` (possibly `y=x`, self-production), then the individual-necessity digraph
  restricted to `X'` has an outgoing edge at every vertex and therefore contains a directed
  cycle; every vertex lying on such a cycle is in the **autopoietic core**. This is the
  finite-digraph restatement of organizational closure: Montévil & Mossio (2015,
  Definition 4) require each constraint to depend directly on another and at least one other
  to depend on it; our `{y} ∈ V_min(δ_x)` operationalizes "depends" by ablating a role and
  checking whether recovery of a disturbance at `x` becomes impossible. Role-level closure
  cycles live across successive event commitments while the event-level causal order stays
  acyclic; no instantaneous cycle is posited (cf. `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
  Lane C).

**Diagnostics (a vector; never one scalar called "the dimension").** All are computed on
the role quotient and reported with interface depth/horizon. If the protocol's separate
operational transport/communication cost is measured, report it alongside D3–D4 as a
comparison observable and record agreement or disagreement; maintenance diagnostics must
not silently substitute for it.

- **D1 nondegeneracy:** `|X_O|`, role-class sizes, nonemptiness of `K_O` and `H_O`. If
  `|X_O| = 1` with trivial quotient (uniform all-symmetric world), declare *degenerate* —
  no geometric claim. This is a required negative outcome, not a licence to fit `d=1`.
- **D2 reconstruction radius and robustness margin:** `ρ_O = max_δ c_O(δ)`,
  `κ_O` and the distribution of minimal cut sizes `|A|`, `A ∈ V_min(δ)`. Report scaling
  with `n` at matched event budget.
- **D3 separator/isoperimetric profile:** on a declared 2-section graph `G_M` of `K_O`
  (or, separately, of `H_O`), define
  `Π_O(k) = min_{A⊆X_O, |A|=k} |∂_M A|`, where `∂_M A = { y ∉ A : ∃x∈A, x→_M y }`.
  On a cycle `Π(k)=O(1)`; on a `d`-dimensional grid-like graph `Π(k)=Θ(k^{1−1/d})`;
  on a star `Π(1)=n−1`; on an expander/complete graph `Π(k)=Ω(k)` (linear cuts). These
  profiles separate low-diameter non-geometric fabrics from geometric-order fabrics even
  when diameters coincide. Because a 2-section is a projection of a hypergraph, its choice
  is part of the representation: report the projection rule and its sensitivity.
- **D4 cone/growth profile:** `V_r(t) = |{s : d_M(r,s) ≤ t}|` on the declared graph,
  with diameter and growth exponent fitted only over a stated window; report the mutual
  (strongly connected) core size separately from the whole role set. If the core is
  proper, no global metric exists; `Geo_O` is a directed/preorder structure only.
- **D5 local–global repair gap:** `Γ_O = sup_δ c_O^{loc}(δ) / c_O^{glob}(δ)`, where
  `c^{loc}` restricts the recovery strategy at each step to information in the disturbance
  neighborhood (declared radius `r_loc`, memory `m`), and `c^{glob}` allows full world
  knowledge and planning. This is the maintenance analogue of Kleinberg's (2000)
  decentralized-versus-diameter distinction; it is a locality diagnostic, not a metric.
- **D6 invariance audit (mandatory):** recompute D1–D5 after relabeling, state re-encoding,
  linearization choice and each declared coarse-graining; report which diagnostics are
  stable and which reverse (protocol §6). Depth/horizon sensitivity of `≡^B_O` must be
  reported alongside every intrinsic claim.

**Anti-scalar rule.** `Π`-scaling (D3), growth (D4) and the local–global gap (D5) are
distinct diagnostics; disagreement among them is a result, not noise. In particular, an
isoperimetric profile is not a dimension, and no exponent is identified with "the"
dimension without separate justification.

---

## 4. Comparisons

### 4.1 Causal sets

- **What is established.** In the continuum, causal order fixes conformal geometry: the
  HKMM theorem states that a chronological bijection between future- and past-distinguishing
  `d`-dimensional spacetimes implies conformal isometry for `d>2` (Surya 2019, §2 Theorem
  2.1; Hawking, King & McCarthy 1976; Malament 1977). Causal set theory replaces continuum
  causal order by a locally finite poset and posits cardinality = volume; order invariants
  (Myrheim–Meyer ordering fraction; chains) then estimate continuum dimension and distance
  (Surya 2019 §4.1; Myrheim 1978; Meyer 1988). Timelike distance is intrinsic: `d(x,y)` is
  the number of links in the longest chain (Rideout & Wallden 2009, §II.1). Spacelike
  distance does *not* follow simply: the naive minimising-pair construction works in
  1+1 dimensions but fails for `d>2` because infinitely many minimising pairs exist;
  Rideout & Wallden propose alternative order-based constructions and give evidence for a
  spatial nearest-neighbour relation (§II.2, abstract). Curvature reconstruction is a
  separate, later layer built under continuum-approximation assumptions: Benincasa &
  Dowker (2010) construct a causal-set operator approximating `□−½R` (abstract).
- **What transfers.** The methodology of order invariants and the distinction between
  exact reconstruction and a limited `O`-Hauptvermutung; the lesson that even a minimal
  causal structure is not enough to fix all distances without additional prescriptions or a
  scale choice. Eichhorn, Surya & Versteegen (2019) make the scale-window explicit: a
  one-parameter family of spatial distance functions from causal order and volume element
  approaches the induced continuum distance only for a mesoscale much larger than the
  discreteness scale and much smaller than the extrinsic-curvature scale. Any emergent
  length from maintenance will have an analogous window and must state it.
- **What does not transfer.** Causal set theory *supplies* the poset (as fundamental or by
  sprinkling); it does not derive the order from self-maintenance. Its poset is acyclic
  (irreflexive, transitive, locally finite; Rideout & Wallden §I.1), whereas operational
  closure is a cycle of mutual role support across successive events (Lemma 2,
  Montévil & Mossio Definition 4). A causal set alone cannot express organizational
  closure; a coarse-graining map from event histories to persistent roles/constraints is
  required. This is a structural argument, not a claim that causal sets and maintenance
  closure are in conflict.
- **Boundary result (Lorentz + finite valency).** Bombelli, Henson & Sorkin (2009,
  Theorem 1) prove that in dimension `n>1` there is no measurable equivariant map from
  Poisson sprinklings of Minkowski space to the unit future hyperboloid (no preferred
  direction, even locally); consequently there is no way to associate a finite-valency
  graph to a sprinkling consistently with Lorentz invariance. If a recovered maintenance
  graph has bounded local valency (as finite participant fan-in suggests) and a world is
  claimed to have a Lorentz-invariant continuum limit, the limit cannot be a local graph
  geometry: it must be nonlocal/coarse-grained or assume additional structure. This is a
  conditional boundary on any physical lift, not an assumption of the general program
  (which does not impose Lorentz invariance).

### 4.2 Network geometry

- **Three distinct network geometries.** Boguñá et al. (2021) distinguish the geometry
  induced by shortest-path distances, the geometry of a latent space underlying a network,
  and the effective geometry induced by dynamical processes. Mapping: shortest-path
  geometry ≈ supplied or recovered metric; latent geometry ≈ `G_sup` (hidden metric);
  dynamical effective geometry ≈ the `G_em`/`G_int` family this note attempts to define
  from *repair* dynamics rather than transport. "Network geometry" is therefore not one
  object; every claim must state which geometry and from which process it is induced.
- **Hyperbolic geometry and navigability.** Krioukov et al. (2010) show that assuming a
  hidden hyperbolic geometry naturally reproduces heterogeneous degree distributions and
  clustering, and conversely that a network with metric structure and heterogeneous degrees
  has an effective hyperbolic geometry; navigability without global topology knowledge is
  then efficient and robust. Boguñá, Krioukov & Claffy (2009) develop the navigability
  account. This is the closest prior-art template for "a functional demand selects a
  geometry", but the hyperbolic geometry is supplied and the necessity is scoped to the
  model class; it does not establish that self-maintenance forces a geometry.
- **Diameter versus navigability.** Kleinberg (2000) proves (Theorem 1) that with uniform
  random long-range links (`r=0`) on a 2D grid, expected decentralized delivery time is at
  least `α_0 n^{2/3}` (exponentially larger than the polylog diameter), while (Theorem 2)
  the inverse-square distribution `r=2` admits `O((log n)^2)` delivery time; Theorem 3
  gives lower bounds `n^{(2−r)/3}` for `0≤r<2` and `n^{(r−2)/(r−1)}` for `r>2`, and the
  `k`-dimensional condition is `r=k`. The paper explicitly distinguishes minimizing
  transmission rate from minimizing diameter (p. 7). This is the established prototype of
  "low diameter does not imply a navigable/local geometric order"; D5 (`Γ_O`) is the
  maintenance analogue of that distinction, to be tested rather than assumed.
- **Locality and bounded observers.** Linial (1992, Theorem 2.1) shows radius-`t` local
  algorithms cannot 3-color an `n`-cycle in fewer than `½(log* n − O(1))` rounds (and
  analogous tree/coloring bounds); Yamashita & Kameda (1996) characterize solvable
  anonymous-network tasks via views and symmetricity; Krebs–Verbitsky (2015) show that
  truncated universal covers can require linear depth to distinguish non-isomorphic graphs.
  Any Lane D claim about geometry "recoverable by an observer" inherits these locality
  limits and must state the observation radius, anonymity/port assumptions and depth.

### 4.3 Low-diameter controls

- **Exact finite witness (existing).** The `C5` local XOR ring and `C5` OR-star have equal
  operational diameter 2, every ordered pair accessible, and all three of persistent,
  generative and repairable true; they differ in role orbits (`[0,1,2,3,4]` vs
  `[[0],[1,2,3,4]]`) and operational distance histograms (`{0:5,1:10,2:10}` vs
  `{0:5,1:8,2:12}`) (Stage 1 Lane B; `B_results.json`). This shows that diameter plus
  declared viability signatures cannot identify local ring geometry.
- **Diameter alone is even weaker.** The complete graph `K_n` has diameter 1 and a single
  role orbit; under homogeneous rules and symmetric initial data it collapses to
  `|X_O|=1`, so D1 declares the geometry degenerate. Neither low diameter nor role-orbit
  homogeneity identifies a spatial dimension. The protocol's "star/complete saturation"
  negative control must be included for exactly this reason.
- **Expanders.** Bounded-degree expander families have `O(log n)` diameter and
  `Π(k)=Ω(k)` for all `k≤n/2` (no sparse separator). A grid-like fabric has diameter
  `Θ(√n)` but `Π(k)=Θ(√k)`. Thus `Π`-scaling separates them even when diameter is matched
  in the opposite direction; matched-budget comparisons must compare profiles, not
  diameters.
- **Conjecture [C-1] (frame to test, not a result).** For every `O` realized on a fabric
  with polynomial-growth/separator slope `α<1`, there is a matched-budget low-diameter
  family realizing the same declared persistence/generativity/repairability and role
  signatures but with `Π` slope ~1. The finite `C5` ring/star pair is consistent with this;
  the family claim is open.

### 4.4 Boundaries

Apply the six notions to boundary structure: **supplied boundary** = a fixed site subset in
`W`; **recovered boundary** = a cut detected from `I,B` traces; **intrinsic boundary** =
a minimal vital cut `A ∈ V_min(δ)` of `Geo_O`; **necessary boundary** = a lower bound on
`|A|` valid for every `W` in a declared class `C`; **emergent boundary** = a scaling law
for minimal cuts or separator profiles `Π(k)` over a family; **representation-invariant
boundary profile** = the isomorphism-invariant multiset/scaling of minimal cut sizes.

- The autopoiesis/organizational-closure tradition treats a boundary as produced and
  maintained by the system itself; Montévil & Mossio (2015, abstract and §6) propose
  closure as an operational tool for marking boundaries between interacting systems.
  Definition 2 is a formal, ablation-based version of "which roles are jointly needed for
  repair", and `V_min(δ)` gives candidate boundaries as vital cuts. Brown & Vittadello
  (2025) similarly use cycles in process-enablement graphs to capture self-organizing
  components; our contribution would be the ablation-defined necessity relation and the
  geometry diagnostics on it, not the graph-of-closure idea itself.
- **A boundary is not forced by self-maintenance.** A uniform organization with no
  interior/exterior may be self-maintaining; only the cut/separator profile `Π_O` is an
  intrinsic diagnostic. An inside/outside boundary is a *measurable result* when minimal
  vital cuts have a scale-dependent structure (e.g. `Π(k) ~ k^{1−1/d}`). Complete/expander
  worlds have `Π(k)=Ω(k)` (all roles are "boundary"); cycles have `Π=O(1)`; grids have
  `Π~k^{1/2}`. Do not identify these cuts with a physical surface, curvature or metric.

---

## 5. Testable definitions and counterexamples

### 5.1 Pre-registered tests for the Lane D experimental team

- **T1 (instrument check on calibration worlds).** Implement Definitions 1–5 on `path6`,
  the `C5` ring/star pair, `h06`/`h07`, and one homogeneous discovery world. Report
  `|X_O|`, `V_min`, `κ_O`, `Π` (declared 2-section), `ρ_O` and the invariance audit.
  *Prediction:* behavioural role quotient is identical for `h06`/`h07` while
  supplied-automorphism orbits differ; `K_n` gives D1-degenerate; `C5` ring/star separate
  on the declared profile only if their `K_O`/`H_O` structures differ (test this; do not
  assume it).
- **T2 (matched-budget geometry vs low-diameter controls).** Generate ring, grid-like,
  star, complete and expander family members at matched `n`, event budget, disturbance
  family and rule-description budget. Pre-register slope bins for `Π(k)` and `V_r(t)`; test
  whether they separate geometric from non-geometric controls. *Pre-registered refutation:*
  if the profiles do not separate at matched budgets, record the separator profile as a
  failed instrument and do not use it for emergent-dimension claims.
- **T3 (decisive collapse test).** Search exhaustively (small `n`) for two self-maintaining
  worlds with identical operational distance matrices (or identical full interfaces) but
  non-isomorphic `(K_O, H_O)`. *If none is found after exhaustive search, record a
  collapse:* `Geo_O` adds nothing beyond the operational/dependency geometry, and Lane D
  should redirect to boundary/separator profiles of that geometry and to
  observer-identifiability limits. This is the falsification criterion for the main
  formal proposal and must be run, not argued.
- **T4 (local–global repair gap).** Measure `Γ_O` scaling on grid-like versus expander
  controls under matched budgets. *Prediction (Kleinberg analogue):* `Γ_O` grows with `n`
  on expanders and remains bounded on grid-like fabrics; failure refutes the analogy.
- **T5 (bounded-observer depth/interface sensitivity).** Recompute `X_O`, `K_O`, `H_O`
  and diagnostics at increasing observation depth and horizon; compare with the
  universal-cover/color-refinement limits. Report where conclusions stabilize or reverse
  (protocol §6).

### 5.2 Counterexamples and boundary witnesses (present or targeted)

- **C1 (supplied ≠ recoverable).** `h06`/`h07` exact pair and the Stage-2 pairs
  (`dead_shortcut_n4/clean_chain_n4`, `dead_cycle_n4/cycle_full_n4`): same all-query
  behaviour, different supplied edges. Status: existing exact results.
- **C2 (low diameter and role count ≠ geometry).** `C5` ring/star (same operational
  diameter 2, different orbits/histograms); `K_n` (diameter 1, one orbit, degenerate D1);
  expanders (`Π(k)=Ω(k)`). Status: finite C5 pair and K_n argument exist; family-expander
  claim is by construction, not computed here.
- **C3 (role closure vs acyclic causal order).** A 2-role schematic: events
  `A(t1) → B(t2) → A(t3) → ...` where loss of `A` is repaired by `B`'s event and loss of
  `B` by `A`'s event. The event history is acyclic and clockless; the role-level
  individual-necessity digraph is a 2-cycle. Status: elementary construction; needs
  lifting into a concrete local-rule world (calibration only, not discovery evidence).
- **C4 (supplied-automorphism invariance failure).** `h06` breaks the `C5` orbit into four
  singletons though behaviour equals `h07`. Status: existing exact result; refutes using
  supplied-graph automorphism orbits as a representation-invariant role geometry.
- **C5 (degenerate/negative controls).** Static fixed point: no disturbance requires an
  event (violates condition (iii)); endlessly noisy activity: `c_O=∞` or no stable `O`;
  single-role homogeneous world: `|X_O|=1`. Each must be scored "degenerate / no geometric
  claim", not fitted with a dimension.
- **C6 (Lorentz finite-valency boundary).** Bombelli–Henson–Sorkin Theorem 1: no
  equivariant map from Minkowski sprinklings to directions; no finite-valency graph
  consistently associated to Lorentz-invariant sprinklings. Conditional consequence:
  bounded-valency maintenance geometry plus a Lorentz-invariant continuum limit is
  impossible without nonlocality/coarse-graining/additional axioms.

---

## 6. Prior art, novelty status, and literature ledger

**Search scope.** `web_search` and `fetch_content` were used for causal sets, causal-order
reconstruction, network geometry, small-world navigation, distributed locality/anonymous
networks, organizational closure, autopoiesis, process-enablement graphs, local causal
states, information-theoretic individuality, and viability constraints. Search results
that were only snippets (not read in primary text) are not used as load-bearing evidence.
Searches for "self-maintenance geometry", "geometry from self-maintenance" and
"organizational closure geometry" returned no peer-reviewed established theory of the
specific form proposed here (only unrelated/speculative self-published preprints, not used
as evidence).

**Status of this note's contribution (no priority claim).**
- *Established prior art:* HKMM causal-order→conformal geometry; causal-set order invariants
  and the `O`-Hauptvermutung caveat; BHS Lorentz/finite-valency theorem; hyperbolic network
  geometry and navigability; Kleinberg diameter-vs-navigability; local/anonymous-network
  observation limits; organizational closure and process-enablement cycle formalisms.
- *Transferred/rediscovered:* the six-way geometry separation (also in `DIRECTION.md`,
  `NECESSARY_GEOMETRY_PROGRAM.md`, and network-geometry's three-way split); the
  "diameter ≠ dimension" point (Kleinberg; in-repo `C5` ring/star); closure cycles
  (Montévil–Mossio; Brown–Vittadello). No priority claim.
- *Proposed here (untested):* `Geo_O = (X_O, K_O, H_O, c_O)` with ablation-defined minimal
  vital cuts; organization-indexing of maintenance geometry; `Π`/`κ`/`Γ` diagnostics and
  the six-notion boundary ledger; the T3 collapse test. These are proposals for the lane,
  not results.

**Literature ledger (primary texts consulted unless marked).**

| id | source | URL/DOI | what was verified / read status | status |
|---|---|---|---|---|
| S1 | Surya, *The causal set approach to quantum gravity*, Living Rev. Relativ. **22**, 5 (2019) | https://arxiv.org/abs/1903.11544 ; https://doi.org/10.1007/s41114-019-0023-1 | HTML v2 read: §1 overview (order invariants), §2 Theorem 2.1 HKMM, §4.1 Myrheim–Meyer `r=2R/n(n−1)`, `f_0(d)`, `O`-Hauptvermutung caveat | established review |
| S2 | Hawking, King & McCarthy, *A new topology for curved space-time...*, J. Math. Phys. **17**(2), 174–181 (1976) | https://doi.org/10.1063/1.522874 | abstract read (causal, differential and conformal structures recovered) | established |
| S3 | Malament, *The class of continuous timelike curves determines the topology of spacetime*, J. Math. Phys. **18**, 1399–1404 (1977) | https://doi.org/10.1063/1.523436 | abstract read; FPD generalization of HKM stated | established |
| S4 | Bombelli, Henson & Sorkin, *Discreteness without symmetry breaking: a theorem*, Mod. Phys. Lett. A **24**, 2579–2587 (2009) | https://arxiv.org/abs/gr-qc/0605006 ; https://doi.org/10.1142/S0217732309031958 | full HTML: Theorem 1, proof, finite-valency corollary | established theorem |
| S5 | Rideout & Wallden, *Spacelike distance from discrete causal order*, Class. Quantum Grav. **26**, 155013 (2009) | https://arxiv.org/abs/0810.1768 ; https://doi.org/10.1088/0264-9381/26/15/155013 | HTML: §I.1 poset definition, §II.1 timelike distance, §II.2 naive spatial distance failure for `d>2`, abstract | established proposal |
| S6 | Myrheim, *Statistical Geometry*, CERN TH-2538 (1978); Meyer, *The Dimension of Causal Sets*, MIT PhD thesis (1988/89) | https://cds.cern.ch/record/293594 ; https://dspace.mit.edu/entities/publication/b758cff4-ba2a-4488-b396-1f2fe203300e | characterized via S1 §4.1 only (not read directly) | established; reading debt |
| S7 | Benincasa & Dowker, *The scalar curvature of a causal set*, Phys. Rev. Lett. **104**, 181301 (2010) | https://arxiv.org/abs/1001.2725 ; https://doi.org/10.1103/PhysRevLett.104.181301 | abstract read (causal-set operator approximating `□−½R`) | established proposal |
| S8 | Eichhorn, Surya & Versteegen, *Induced spatial geometry from causal structure* (2019) | https://arxiv.org/abs/1809.06192 ; https://doi.org/10.1088/1361-6382/ab114b | abstract read: mesoscale family of spatial distance functions from `(M,≺)` and volume element; window conditions | established proposal |
| S9 | Boguñá, Bonamassa, De Domenico, Havlin, Krioukov & Serrano, *Network geometry*, Nat. Rev. Phys. **3**, 114–135 (2021) | https://arxiv.org/abs/2001.03241 ; https://doi.org/10.1038/s42254-020-00264-4 | abstract read: three network geometries | established review |
| S10 | Krioukov, Papadopoulos, Kitsak, Vahdat & Boguñá, *Hyperbolic geometry of complex networks*, Phys. Rev. E **82**, 036106 (2010) | https://arxiv.org/abs/1006.5169 ; https://doi.org/10.1103/PhysRevE.82.036106 | abstract read: hyperbolic assumption → heterogeneity/clustering; converse; robust navigability | established model |
| S11 | Boguñá, Krioukov & Claffy, *Navigability of complex networks*, Nat. Phys. **5**, 74–80 (2009) | https://doi.org/10.1038/nphys1130 | metadata/citation verified via S9; search summary only | established; partial read |
| S12 | Kleinberg, *The small-world phenomenon: an algorithmic perspective*, STOC 2000, 163–170 | https://doi.org/10.1145/335305.335325 ; PDF https://www.cs.cornell.edu/home/kleinber/swn.pdf | full PDF read: Theorems 1–3, pp. 4–7, `k`-dim `r=k`, diameter-vs-transmission quote p. 7 | established theorem |
| S13 | Linial, *Locality in distributed graph algorithms*, SIAM J. Comput. **21**(1), 193–201 (1992) | https://doi.org/10.1137/0221015 ; PDF https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf | PDF read: model, Theorem 2.1, Theorem 2.2, Theorems 3.1/4.2 | established theorem |
| S14 | Yamashita & Kameda, *Computing on anonymous networks, Part I*, IEEE Trans. Parallel Distrib. Syst. **7**(1), 69–89 (1996) | https://doi.org/10.1109/71.481599 ; PDF https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf | PDF read: §1–§3, view definition (Def. 1), symmetricity, solvable classes | established theorem/characterization |
| S15 | Krebs & Verbitsky, *Universal covers, color refinement, and two-variable counting logic*, LICS 2015, 689–700 | https://arxiv.org/abs/1407.3175 ; https://doi.org/10.1109/LICS.2015.69 | abstract read: `T(n)=(2−o(1))n`; `(1−o(1))n` quantifier depth/rounds; `(2−o(1))n` union | established theorem |
| S16 | Montévil & Mossio, *Biological organisation as closure of constraints*, J. Theor. Biol. **372**, 179–191 (2015) | https://doi.org/10.1016/j.jtbi.2015.02.029 | PDF read: Def. 1 (constraint); Def. 4 (closure: dependent + generative) via extracted text; abstract + introduction (§6 announced as boundary account) | established framework |
| S17 | Brown & Vittadello, *Studying organisational closure with process-enablement graphs*, BioSystems (2025) 105567; arXiv:2411.17012 | https://arxiv.org/abs/2411.17012 ; https://doi.org/10.1016/j.biosystems.2025.105567 | abstract read: process-enablement graphs; cycles capture self-organising components | established formalism |
| S18 | Krakauer et al., *The information theory of individuality* (2014/2020) | https://arxiv.org/abs/1412.2447 ; https://doi.org/10.1007/s12064-020-00313-7 | abstract read: individuality as bounded, ongoing information-processing units; partition discovery | established framework |
| S19 | Rupe & Crutchfield, *Local causal states and discrete coherent structures*, Chaos **28**, 075312 (2018) | https://arxiv.org/abs/1801.00515 ; https://doi.org/10.1063/1.5021130 | abstract read: behaviour-driven local causal states; coherent structures as deviations from hidden spatiotemporal symmetries | established framework |
| S20 | Beer, McShaffrey & Gaul, *Deriving the intrinsic viability constraint of an emergent individual from first principles*, ALIFE 2024, 192–200 | https://doi.org/10.1162/isal_a_00739 | only search-rendered abstract accessed (publisher 403); not used for load-bearing claims | contextual only; partial read |

**Internal precedents cited (not modified):**
`notes/necessary_causal_geometry/stage1/lanes/A_accessibility.md`,
`B_local_vs_low_diameter.md`, `F_foundational_adversarial.md`;
`notes/necessary_causal_geometry/stage2/report.md` §3;
`notes/spontaneous_organization/orientation.md`;
`notes/spontaneous_organization/protocol.md` §5–§6, Lane D checklist.

---

## 7. Open problems and redirection

1. **Collapse question (T3).** Is `Geo_O` distinct from the existing operational/dependency
   geometry, or a recoding of it? The answer determines whether Lane D's formal proposal
   survives. If it collapses, redirect to separator profiles on recovered operational
   structures and to bounded-observer identifiability, and record the collapse as a
   boundary result.
2. **Nontrivial necessity.** Are there any class-relative necessary geometric statements
   beyond Lemmas 1–2 and the transferred cone lower bound? The class `C` must be explicit;
   homogeneous discovery-world classes are the target.
3. **Scale stability of `Π`/growth profiles.** Do profiles stabilize across rule families,
   disturbance families and coarse-grainings? How do they compare with causal-set and
   network-geometry estimators (which are also scale/ensemble dependent)?
4. **Differentiation precondition.** In fully homogeneous worlds where all components remain
   behaviourally equivalent, `|X_O|=1` and no geometry exists. Nondegenerate geometry
   therefore requires spontaneous differentiation (symmetry breaking) or initial asymmetry;
   the relation between the minimum asymmetry source (Lane A) and geometry formation must
   be quantified.
5. **Formalization.** The definitions of `c_O`, `V_min`, `supp`, `K_O`, `H_O` and Lemmas
   1–2 are finite and suitable for Lean; no `sorry`/`admit`/custom axioms; standard Mathlib
   only. The `C5` ring/star and `h06`/`h07` witness comparisons can be formalized as exact
   finite checks if they become load-bearing.
6. **No physical lift.** Relativistic, quantum and gravitational interpretations remain
   conditional and unclaimed. The HKMM and BHS results show which additional axioms
   (Lorentz invariance, finite-valency/nonlocality assumptions, continuum limit) would have
   to be stated and proved, rather than imported by analogy.
