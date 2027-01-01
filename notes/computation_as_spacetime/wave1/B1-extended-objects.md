# B1 — Intrinsic Extended Objects in a Complete Causal Fabric

*Independent Wave-1 angle B1. Sources read: `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`; no prior internal dialectic/round notes were consulted.*

## 0. Orientation

**Governing question.** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? This report asks the narrower B1 question: how can extended objects (gliders, signals, oscillators, defects, domains, boundaries, persistent computations) be defined *intrinsically* in the complete causal fabric, with no supplied object labels, worldlines, coordinates or temporal slices?

**Alternatives tested, not assumed.** (i) An object is a coherent substructure of causal relations; (ii) identity is structural continuity/equivalence; (iii) motion is geometry of an extended substructure relative to background structure; (iv) interaction is composition/intersection/transformation of substructures; (v) an "object" may be fundamentally ambiguous or observer-relative rather than canonical.

**What would count as progress / boundary / failure.** Progress: explicit slice-free criteria, a sharp demonstration of which are representation-invariant versus background- or observer-relative, and exact witnesses. Boundary: a precise class of fabrics (e.g. no homogeneous background, branching event structures, low-diameter geometries) where intrinsic objecthood or motion is undefined or non-unique. Failure: installing a preferred slicing, background, object template or decomposition into the definition; or mistaking the syntactic dependency fabric for effective computational dependence.

**Avoiding proxy progress.** The report contributes definitions, counterexamples and one geometric proposition; it does not treat counts of criteria, examples or citations as progress.

## 1. Setting: a complete causal fabric without slices

A **causal fabric** is a triple `F = (E, ≼, λ)` where:

- `E` is a set of events; the **complete fabric** contains every event that occurs in the world, regardless of whether any later event or observer accesses it.
- `≼` is a causal partial order (reflexive/irreflexive conventions stated when needed), possibly only a *local* order per configuration in the sense of event structures. A **chain** is a totally ordered subset; an **antichain** is a set of pairwise incomparable events; `[x,y] = {z : x ≼ z ≼ y}` is a causal interval.
- `λ : E → L` gives local observable attributes/constraints (the local state and admissible local relations). Object labels are *not* part of `λ`.

No global time coordinate, foliation, spatial coordinate, metric, dimension or cell identity is part of the definition; these may be recovered, supplied as a specialization, or absent. Two fabrics are compared through **label-preserving order isomorphisms**.

Two causal structures must be distinguished:

1. **`F_syn` (syntactic dependency fabric):** the transitive closure of the local update dependencies. In a radius-1 CA, events `(x,t)` have parent edges to `(x−1,t+1),(x,t+1),(x+1,t+1)` (or the actual dependencies of the local rule).
2. **`F_eff` (effective/interventional fabric):** `e` effectively precedes `f` if some admissible intervention on the local condition at `e` (holding other causes fixed) changes whether/how `f` occurs or is distinguishable. The syntactic DAG of a CA is homogeneous and contains no preferred object; objecthood typically appears only in `F_eff`, or in the difference between two fabrics related by an intervention. This distinction is required by the program (F) and is used below.

Event structures provide a precise warning against assuming a single global partial order. Winskel defines an event structure as `(E, Con, ⊢)` with a consistency predicate and enabling relation; a configuration is a consistent, secured subset of events (Definition 1.1.1, p. 326; Definition 1.1.2, p. 327). Stable event structures induce a causal partial order *on each configuration* (Definition 1.2.5, p. 332), and Winskel's Example 1.2.7 (p. 333) shows these local causal orders need not be restrictions of any one global partial order on all events. Thus a fabric may have branching or conflicting histories with no single global "worldline space" prior to choosing a configuration.

## 2. Prior art and the gap

### 2.1 CA domains, particles, gliders

**Cook (2004)** gives the canonical Rule 110 example. The background **ether** is a periodic lattice; gliders are described as "periodic phenomena" that "move" through a background of ether triangles (p. 12). For each glider, Cook defines its **width** as the horizontal offset, mod 14, of the ether on its right relative to a continuation of the ether on its left (p. 13); the sum of widths is conserved mod 14 and is unaffected by collisions. Fig. 5 (p. 14) lists the A glider's `(time, horizontal displacement)` period as `(3, 2)` and its width as `6`; the B glider has period `(4, −2)`, width `8`, and A and B annihilate because `6+8 = 14 ≡ 0 (mod 14)`. Cook explicitly avoids absolute coordinates: "Absolute measurements, in terms of a fixed (x, y) coordinate system, turn out to be almost impossible to work with, and so we won't use them" (p. 15); he measures only relative positions via background-derived distances (`§3.2.1–3.2.2`, pp. 15–17).

**Hanson & Crutchfield (1997)** define a *regular domain* as a process language that is temporally invariant/periodic and spatially homogeneous (p. 172), and a *particle* as "a spatially localized, temporally invariant or periodic boundary separating two adjacent regular domains" whose width never exceeds a fixed maximum (p. 173). They prove the ECA 54 domain is a period-2 domain (Proposition 1, p. 174) and build a domain filter whose deviations identify particles.

**Hordijk, Shalizi & Crutchfield (2001)** make the dependence explicit. A particle is a set `{α⁰,…,α^{p−1}}` of finite-width words ("wedges") such that `Φ(Λ αʲ Λ′) = Λ α^{(j+1) mod p} Λ′` for some finite period `p` and domains `Λ, Λ′` (Definition 1, p. 244). They also define intrinsic periodicity, displacement and average velocity `v_α = d_α/P(α)` (p. 244), and prove an upper bound on interaction products (Theorem 1, p. 246). Critically, they state: "we do not define 'particle' from first principles. Like our predecessors we take the existence of particles as a given and assume we know how to recognize them in the space–time behavior" (p. 241).

**Rupe & Crutchfield (2018)** give the closest behavior-driven, coordinate-unsupervised theory. Local causal states are equivalence classes of past lightcones with the same conditional distribution over future lightcones (`§II.A–B`, Eqs. (1)–(3), arXiv:1801.00515v1 pp. 4–5). Domains are identified by spacetime translation symmetries of the local causal state field (`§III.A`, Eqs. (8)–(11), pp. 9–11). A coherent structure is then defined as a "spatially localized, temporally persistent broken symmetry" (`§III.B`, p. 11): a contiguous non-domain region with (1) spatial locality—bounded on its exterior by domain states at time `t`—and (2) Lagrangian temporal persistence—at `t+1` a localized nondomain region lies within the depth-1 future lightcone of the region at `t`. They explicitly note that ECA 54's γ particles arise as a phase slip in the domain, and that the β particle is a "bound state" of `γ⁺ + γ⁻ → β` containing an internal phase slip (pp. 15–17); ECA 110's domain has 14 states and a single phase (p. 18). This theory is unsupervised and uses only spacetime field data, but its templates (past/future lightcones, contiguous spatial region at a time, depth-1 future step) still presuppose the CA's spatial coordinates and temporal slicing.

### 2.2 Causal sets: intrinsic distance without slices

**Rideout & Wallden (2009)** provide the relevant slice-free order-theoretic toolkit. A causal set is a locally finite poset (p. 2). Timelike distance between `x ≺ y` is the number of links in the longest chain from `x` to `y` (p. 4, Eq. (2.1)); this is intrinsic. Spacelike distance is much harder: the naive minimum timelike distance between common past and common future fails for `d > 2` because there are infinitely many independent minimizing pairs (pp. 5–6). Their proposal selects a future 2-link, finds the minimizing past element, and averages timelike distances over all future 2-links ("2-link distance", Steps 1–5, pp. 23–24); an `s-link` is a pair whose 2-link distance is below a threshold (Definition 9, p. 26). They themselves note that in curved spacetime the spacelike distance between two points is not well defined in general, though curve length is (p. 27). Related definitions: `n`-links/equidistant elements, sphere distance (Definitions 6–8, pp. 18–19); the theorem relating past/future equidistances to circumscribing-sphere diameter (Eq. (4.2), p. 18). The lesson for B1: order-theoretic apparatus can define intrinsic temporal extent (chain length) and, under extra conditions, spatial separation; but "spatial extent" is not simply antichain cardinality and requires more structure.

### 2.3 Programmatic motion/identity literature

Wolfram's essay "How Is It That Things Can Move?" (Wolfram Institute, `https://wolframinstitute.org/output/on-the-concept-of-motion`) argues that motion requires a concept of space, time and *things*, that the identity of a persistent "thing" must be tied to a collective characteristic independent of particular underlying atoms, that CA particles are only identifiable against a background, and that an observer inside the system has access only to the causal graph. This is programmatic, not a theorem, but it frames the same alternatives tested here.

### 2.4 The gap

Every formal definition above assumes at least one of: (a) a specified background/domain (`Cook`, `Hordijk et al.`, `Hanson & Crutchfield`); (b) supplied spatial coordinates/temporal slices (`Rupe & Crutchfield`, `Hordijk et al.`); (c) an externally supplied recognition/template (`Hordijk et al.` explicitly; `Rupe & Crutchfield` lightcone templates); or (d) extra causal-set geometry (`Rideout & Wallden`). No prior definition combines (i) no supplied labels, coordinates or slices, (ii) no fixed background, and (iii) explicit treatment of decomposition ambiguity and motion as geometry. That is the gap this report addresses.

## 3. The CA glider complete-spacetime example

### 3.1 Complete fabric presentation

Take a one-dimensional binary cellular automaton with radius 1 (Rule 110 or Rule 184). The **complete spacetime** is

`E = Z × Z`, `λ(x,t) ∈ {0,1}` satisfying `λ(x,t+1) = φ(λ(x−1,t), λ(x,t), λ(x+1,t))`,

with syntactic causal order generated by `(x,t) ≺ (x±1,t+1)` and `(x,t) ≺ (x,t+1)` (transitively closed). The full infinite fabric is a single labeled poset; no row `t = const` is privileged in the definition, although the rule and the presentation make the lattice directions visible. A **slice** is an artifact of choosing a maximal antichain or a retraction; nothing in `F` requires using it.

### 3.2 Rule 110 ether and the A glider

The standard ether is the 14-periodic word `00010011011111` (Cook p. 13 gives horizontal period 14; direct finite check confirms temporal period 7). A direct check of the seven temporal phases gives spatial offsets `0, 10, 6, 2, 12, 8, 4 (mod 14)` relative to `E₀`. In particular:

`E₃ = σ² E₀`, i.e. `(space shift +2, time shift +3)` is a symmetry of the pure ether.

The background therefore has a rich spacetime translation group `G_E` (generated by `(14,0)`, `(0,7)`, and `(2,3)` with the relation `7·(2,3) = (14,0)+3·(0,7)`). Cook's A glider has period `(3,2)` and width `6` (Fig. 5, p. 14); its period `(2,3)` is thus a *background symmetry vector*. The glider is not an arbitrary added substance: it is a localized phase offset/interface between two ether alignments (Cook's width is the relative offset mod 14, p. 13; cf. Hordijk et al.'s domain–particle–domain Definition 1, p. 244; Rupe & Crutchfield's γ phase slip, pp. 15–17).

**Exact checks (small exploratory computation, finite ring).** On a 420-cell ring (30 ether periods), the homogeneous ether itself satisfies `F³(E) = σ²E`; so does a bounded perturbation formed by setting block positions 12–15 to `0111`. Two consequences are exact and important:

1. The naive "traveling configuration" criterion `F^p(x) = σ^q x` (common in the literature) **does not distinguish a glider from the homogeneous background**: the pure ether satisfies it with `(p,q)=(3,2)` while having unbounded order width.
2. A bounded perturbation on a 14-periodic ring can satisfy the same `(3,2)` relation while having net background phase offset `0 mod 14` (since the ring closes); it cannot be a single width-6 A glider, whose width would need compensation (`6+8≡0` with a B glider; Cook p. 14). So the kinematic pair `(p,q)` alone does not identify the object's width/charge or decomposition.

### 3.3 The worldtube is one substructure, not a movie of shapes

Let `D = {(x,t) : λ(x,t) ≠ E_t(x)}` be the defect support of a glider relative to the ether (for a phase-slip glider, interpret "defect" relative to two adjacent ether phases; see §4.3). In the complete fabric, `D` is a single subset of events—a **worldtube**—not a sequence of objects indexed by an external time. Its "shape at a time" is the intersection with a chosen antichain; choosing different antichains changes the apparent shape and width. For the A glider, `D` is invariant under `T = (2,3)` (since `F³(E)=σ²E` and the glider period is `(3,2)`), has finite spatial/order width at every cut, infinite chain height, and quotient `D/T` finite. The invariant content is the pair `(D,T)` up to label-preserving order isomorphism, not the list of row snapshots.

**Motion is geometry of this substructure.** Relative to the ether frame, the worldtube's tilt is `Δx/Δt = 2/3`. But `T=(2,3)` is an element of `G_E`; it is the same kind of object as the pure spatial translation `(14,0)` or pure temporal translation `(0,7)`. In a different presentation of the same fabric (a different generator basis for `G_E`, a different background phase, or a different foliation), the decomposition of `T` into "space" and "time" changes, while the intrinsic order structure of `D` and its automorphism `T` do not. The "motion" is therefore the orientation of the extended worldtube relative to the background's translation symmetry—not an intrinsic property of `D` alone.

## 4. Candidate intrinsic criteria

Let `R ⊆ E` be a substructure (the restriction of `≼` and `λ` is intrinsic). Write:

- `w(R) = sup{|A| : A ⊆ R is an antichain}` (**order width**; a candidate measure of spatial boundedness);
- `h(R) = sup{|C| : C ⊆ R is a chain}` (**chain height**; a candidate measure of temporal extent);
- `R` is **order-convex** if `x, z ∈ R` and `x ≼ y ≼ z` imply `y ∈ R`;
- `R` is **causally connected** if its comparability (or cover) graph is connected;
- `G_F = Aut(E, ≼, λ)` is the group of label-preserving order automorphisms of the fabric; a **causal translation** is an element `T ∈ G_F` with infinite orbits.

The following criteria are candidates, each labelled by its status.

### C1. Coherence (representation-invariant)
`R` is causally connected and order-convex. This is purely order-theoretic; no slices or labels beyond `λ`.

### C2. Localization/bounded width (representation-invariant but weak)
`w(R) < ∞`; for a persistent object, also `h(R) = ∞` (or `h(R)` exceeding any declared finite bound). Note: `w(R)` is an order invariant, invariant under all label-preserving order isomorphisms; it is *not* a metric width, is sensitive to causal density, and is finite for an infinite vacuum strip of finite order-width (counterexample F3 below). In a random causal set, width may be large even for nearby events; it is a necessary-ish localization signal, not a sufficient geometric width.

### C3. Regular background and defect/interface (background-relative)
A **regular background** is a substructure `B` with a homogeneous local description and a transitive family `G_B` of label-preserving order automorphisms (or a declared admissible class of such backgrounds). A **defect** is a maximal causally connected component of the support where `λ` (or the local order/label pattern) deviates from `B`; an **interface** is a maximal component where the fabric matches `B₁` on one "side" and `B₂` on the other (possibly the same domain in two different phases). A localized object is a defect/interface `R` with `w(R) < ∞` and (for persistence) `h(R) = ∞` plus identity below. This is the only criterion that excludes vacuum strips, but it is **background-relative**: changing the phase convention `B → gB` (`g ∈ G_B`) or choosing a different domain decomposition changes which events are counted as defect. There is no phase-free notion of "the defect support" in general.

### C4. Identity/persistence as automorphism or causal self-similarity (representation-invariant if `T` is internal to `(F,B)`)
*Exact (periodic/stationary) worldtube:* there exists a label-preserving order automorphism `T ∈ G_F` (or of the pair `(F,B))` such that `T(R) = R`, every `T`-orbit in `R` is infinite and cofinal in `R`, and the quotient `R/T` is finite (or finitely describable from `λ`). Then `R` is a **persistent extended substructure**. This avoids supplied time entirely: time is replaced by "there exists a nontrivial label-preserving translation symmetry of the substructure." It covers static defects (`T` timelike in the background), oscillators (`T` timelike with nontrivial internal state), gliders (`T` tilted), and periodic persistent computations.

*Functional (nonperiodic) persistence:* an equivalence relation `~` ("same role/behavior") on substructures, and a directed family `R_0 ≺ R_1 ≺ …` (each `R_n` a causal extension of the previous) with `R_n ~ R_0` and a causal correspondence preserving the role. This is needed for generative computations that are not exactly periodic; it is not yet a theorem. A minimal candidate definition: **role equivalence** = identity of the observable/interventional transition profile (which interventions on the boundary distinguish futures), not identity of event labels; **functional persistence** = for every admissible intervention class, the resulting fabric contains a substructure with the same role in the corresponding causal position.

### C5. Effective autonomy/closure (intervention-relative)
`R` has a finite intrinsic boundary (e.g. boundary width bounded), and its local labels are determined by a bounded causal past within `R` plus boundary conditions; interventions on `R`'s interior affect a bounded causal future. For a **persistent computation**, additionally require that the internal transition system `R/T` is nontrivial (not merely a phase shift or pure translation) and that `R` maintains its boundary/local constraints under a declared class of perturbations. This is the criterion that separates a glider or oscillator from a *computation*; it is intervention/observer-relative because "admissible intervention class" must be declared.

### C6. Composition/decomposition (representation-relative)
An object decomposition is a partition of a defect/interface `R` into sub-worldtubes with the same criteria. Composition is only defined relative to a declared equivalence/decomposition relation. In general there is **no unique canonical decomposition** (see counterexamples); the intrinsic content is the full substructure plus its possible factorizations, not a preferred object list.

### C7. Observer-relative identification (explicitly observer-relative)
For an embedded observer `O` with access relation (a subfabric and its causal connections), define an object as an equivalence class of event regions that are indistinguishable to `O` under its available interventions/predictions—essentially a local causal-state class (`Rupe & Crutchfield`, Eqs. (1)–(3), pp. 4–5) or an observational quotient. This is the appropriate operational notion for program G, but it should not be conflated with existence in the complete fabric: an event remains in `F` even if `O` cannot access it.

**Classification summary.** C1, C2 and (when `T` is given as an actual automorphism of `F`) C4 are representation-invariant order properties. C3 is background-relative. C5 and C7 are intervention/observer-relative. C6 shows that "the object" is generally relative to a chosen decomposition. A defensible B1 definition for an **extended object** in a complete fabric is therefore a family: C1+C2+C3+C4 (with C3's background explicitly declared or shown canonical); for a **persistent computation**, add C5 and a nontrivial internal quotient.

## 5. Tests on simple abstract fabrics and counterexamples

Each test is a finite or infinite labeled poset; no coordinates or slices are supplied unless stated.

| # | Fabric | What holds / fails | Verdict |
|---|---|---|---|
| F0 | One event | `w=h=1`, convex, no automorphism with infinite orbits | No extended object; shows finite support + connectedness insufficient |
| F1 | Total order `Z` (one chain), constant label | `w=1`, `h=∞`, convex, translation `T=(0,1)` | A worldline/clock only; no space, no notion of motion; shows `w=1` may be pure time |
| F2 | 1+1D light-cone order on `Z×Z`, constant label (all-0 vacuum) | Whole fabric `w=∞`; any finite-width strip `[a,b]×Z` has `w<∞`, `h=∞`, convex, and translation symmetry | The strip satisfies C1+C2+C4 but is pure background; C3 fails. Shows C1+C2+C4 insufficient without defect/nontriviality |
| F3 | Rule 184 on all-0 background, single 1 | `R={(t,t)}` (assuming `x=t` worldline): convex, `w=1`, `h=∞`, defect relative to vacuum, `T=(1,1) ∈ G_B` | Particle moving right at speed 1; C1–C4 hold (with vacuum background). The hole in all-1 background has same `(w,h)` but opposite charge/velocity |
| F4 | Rule 110 ether + A glider | Pure ether: `w=∞`; A glider worldtube `D`: bounded width, `h=∞`, `T=(2,3) ∈ G_E`, `D/T` finite; width 6 mod 14 (Cook p. 14) | C1–C4 hold as interface between ether phases. Pure ether satisfies `F³(E)=σ²E` too, so `F^p=σ^q` alone fails. "Particle" vs "phase-slip domain wall" is a background/decomposition choice, not an intrinsic distinction |
| F5 | Rule 110 ether on 420-cell ring; bounded perturbed orbit with `F³(x)=σ²x` | Same `(p,q)=(3,2)` as A; net phase offset `0 mod 14` around the ring | Shows `(p,q)` does not identify width/charge/decomposition; ring topology restricts allowed objects (a single width-6 A cannot close) |
| F6 | ECA 54 domain and particles (Hanson & Crutchfield; Rupe & Crutchfield) | γ⁺, γ⁻ are phase slips; β is a bound state `γ⁺+γ⁻→β` containing the γ states and an internal phase slip (Rupe & Crutchfield pp. 15–17) | Same worldtube can be one object (β) or two constituents (γ⁺, γ⁻); no canonical decomposition without a minimality convention. C6 fails uniqueness |
| F7 | Rule 184 adjacent cars / blocks on a ring | Cluster can be viewed as one composite or two elementary cars depending on chosen connectedness/decomposition radius; same velocity data | Decomposition ambiguity; C6 |
| F8 | Complete layered DAG: layers of `N` nodes, all edges from layer `n` to `n+1`, constant labels; one perturbed node | Perturbation spreads to all `N` nodes at next layer; `w` grows without bound; transitive automorphism group on each layer | No localized object under C2; causal diameter is small but no spatial extension. Shows fast global communication/low diameter ≠ spatial dimension; need antichain/separator structure, not diameter |
| F9 | Random DAG / sparse random poset with trivial automorphism group and no regular background | Finite connected regions satisfy C1+C2; no nontrivial `T`, no `G_B`; isomorphic copies are interchangeable | Strong intrinsic C3/C4 objecthood undefined; only intervention-relative signals remain. Boundary result: background regularity or a declared class is needed |
| F10 | Event structure with conflict (Winskel Ex. 1.1.5, p. 327) or branching local orders (Ex. 1.2.7, p. 333) | Two conflicting histories; local causal orders differ per configuration; a linearization chooses one | Slice/linearization-based criteria report different "objects" or "motion"; intrinsic criteria must be configuration/trace invariant. Identity is branch-relative |
| F11 | Whole periodic configuration under global shift (no defect) | Uniform translation is an automorphism of the whole fabric; `w=∞` | "Everything moves" is a coordinate/automorphism gauge, not an object; shows localization/defect condition essential |
| F12 | Two causally disconnected identical patches (same finite fabric, different placements) | C1–C4 hold in each; exchange automorphism if fabric symmetric | Objects are only defined up to automorphism; absolute placement is not intrinsic |

**Proposition 1 (insufficiency of vacuum localization).** In a 1+1D light-cone fabric with constant labels, every finite-width strip `[a,b]×Z` is order-convex, causally connected, has finite `w`, infinite `h`, and admits the time-translation automorphism `(0,1)`. It is nonetheless a vacuum region, not an object. *Proof:* direct verification; order-convexity from the interval property of the strip, finite `w` because any antichain meets the strip in at most `b−a+1` events at a fixed time, `h=∞` from any vertical chain. Hence C1+C2+C4 do not suffice; a background-relative defect/interface (C3) or non-background condition is needed.

**Proposition 2 (traveling equation insufficient).** In the Rule 110 complete fabric, the pure ether `E` satisfies `F³(E) = σ²E`, the same traveling relation as the A glider's period `(3,2)` (Cook Fig. 5, p. 14), but `w(E)=∞`. *Proof:* direct check of the ether phases (offsets `0,10,6,2,12,8,4 mod 14`), plus the fact that a constant-time slice of the infinite ether is an infinite antichain. Hence `F^p(x)=σ^q x` is not a localization/object criterion; one must also require bounded order width and a background-relative defect/interface.

**Proposition 3 (non-unique decomposition).** In ECA 54, the β particle is a bound state of `γ⁺` and `γ⁻`; the same spacetime region is one coherent structure and two interacting particles (Rupe & Crutchfield pp. 15–17; Hanson & Crutchfield p. 173). Any criterion purely from `F` and `λ` that returns a unique decomposition must add a minimality/convention clause; without it, decomposition is non-canonical. *Evidence:* published descriptions of the γ⁺+γ⁻→β interaction and the β's internal phase slip.

**Proposition 4 (motion as geometry of an extended substructure).** Let `F` be a CA complete fabric with a translation-invariant background `B` whose symmetry group `G_B` contains independent spatial and temporal translations (in 1+1D, `(1,0)` and `(0,1)` in the background frame). Let `R` be a localized, persistent worldtube (C1–C4) such that `T(R)=R` for a causal translation `T ∈ G_B`. Then:

1. `R` is one extended substructure; its intersections with antichains are slice-dependent presentations.
2. In any presentation where `T = (q,p)` in the background translation basis, the apparent velocity is `q/p`. This velocity is not a property of `R` alone; it is a property of the pair `(R, G_B)` (equivalently, the orientation of `R` relative to the background's causal translation symmetry).
3. A change of background phase `B → gB` or of generator basis of `G_B` changes the defect description and the decomposed `(q,p)` while preserving the intrinsic labeled order structure of `R` and the conjugacy class of `T`. In a Lorentz-invariant fabric there is no canonical splitting of `G_B` into "space" and "time"; only the causal order (and invariant intervals) survives, so "velocity" is frame-relative while the worldtube is intrinsic.
4. If `G_B` has no translation acting as a spatial shift, or `T` is not a background symmetry, "apparent motion" has no invariant meaning. A static oscillator corresponds to a timelike `T`; a glider to a tilted `T`; a transient signal to a non-periodic difference support between two fabrics; a domain wall to an interface between two background phases; a persistent computation to a worldtube with a nontrivial internal transition system and closure (C5).

*Proof sketch:* `T(R)=R` is an order automorphism of the substructure; in the background presentation, `T` acts as `(q,p)`; CA evolution commutes with spatial shifts, so every antichain cut shows the defect translated by `q` after `p` steps. Changing coordinates conjugates `T` (abelian translation group: unchanged intrinsically; a boost in a Lorentzian presentation mixes `q,p`); the order structure of `R` is unchanged. ∎

**Corollary (static/moving are background-relative).** Without a background with at least a distinguished spatial translation direction, "static" and "moving" are not intrinsic predicates of a worldtube. What is intrinsic is the automorphism `T` of `R` (if it exists) and its action relative to the background's translation group.

**Proposition 5 (no-background obstruction, boundary).** If `F` has trivial automorphism group and no homogeneous background substructure, then no purely order-and-label-invariant predicate can distinguish a finite substructure `R` from any isomorphic copy `R′`. There is no intrinsic worldline, velocity, or unique object decomposition beyond causal-order isomorphism type; all operational object talk reduces to intervention-relative distinguishability between `F` and a compared fabric `F′` differing in a chosen region. *Proof sketch:* intrinsic predicates are `Aut(F)`-invariant; trivial automorphism group means no identification beyond isomorphism; exchange the two copies in a disjoint union to witness indistinguishability. This is a boundary result: strong intrinsic objecthood requires background regularity or a declared equivalence class, or an observer/intervention structure.

**Persistent computation: what is still missing.** Exact periodic worldtubes (C4 exact) capture gliders, oscillators and periodic defects, but not open-ended generative computation. A persistent computation should satisfy C1–C5 plus a **nontrivial internal transition system** `R/T` (not merely translation of a shape or a phase slip), **closure/maintenance** of its boundary under a declared perturbation class, and **generativity**: the capacity to transform or construct other substructures while preserving its own role (program I). None of the existing CA particle definitions supplies this; it remains an open definitional and theorem target. The right general notion is likely a **role equivalence** across causal extensions, with exact periodicity as the special case where `T` is an automorphism.

## 6. What remains unresolved

1. **Canonical background.** C3 is background-relative; can a background be singled out intrinsically (e.g. maximal symmetry group, minimal description length, unique maximal homogeneous subfabric), or is background choice always part of the object definition? The Rule 110 ether phase gauge and Rule 54 phase slips suggest non-uniqueness is generic.
2. **Order width versus geometric width.** `w(R)` is a clean representation-invariant localization test but not a geometric width or distance; in causal sets it must be supplemented by intrinsic distance (Rideout–Wallden 2-link/s-link) or interval-volume structure. Whether bounded `w` plus a causal-cone condition yields a well-defined spatial extent in sprinklings is open.
3. **Functional/generative persistence.** A precise, nonperiodic role-equivalence definition is missing; testing on universal CAs (Rule 110 cyclic tag system, Cook §4) and asynchronous event structures is the next step.
4. **Observer-relative identity.** The complete-fabric criteria above should be compared with what an embedded observer (program G) can actually reconstruct from its accessible subfabric. Rupe & Crutchfield's local causal states are a concrete but slice-and-lightcone-dependent approximation; a coordinate-free observer theory is needed.
5. **Dimension/geometry independence.** Antichain width and automorphism-based motion should be tested on non-geometric low-diameter fabrics (F8) and on 1+1D vs higher-dimensional CA spacetimes; fast global communication must not be equated with spatial extension.
6. **Formalization.** Finite versions of Propositions 1, 2, 5 and the worldtube criteria are candidates for Lean formalization (finite posets, antichain width, chain height, automorphism orbits), with infinite/bounded families handled by explicit asymptotic definitions.

## 7. References (primary sources consulted)

1. Matthew Cook, "Universality in Elementary Cellular Automata", *Complex Systems* **15**(1) (2004), 1–40. PDF: https://content.wolfram.com/uploads/sites/13/2018/02/15-1-1.pdf. Used: ether/glider discussion p. 12; width mod 14 and conservation p. 13; Fig. 5 p. 14 (A period `(3,2)`, width 6; B `(4,−2)`, width 8; width sum mod 14 conserved); relative measurements and rejection of absolute `(x,y)` coordinates p. 15; glider systems §2.3 pp. 8–11; undecidable questions §4.6 p. 37.
2. James E. Hanson and James P. Crutchfield, "Computational mechanics of cellular automata: An example", *Physica D* **103** (1997), 169–189. PDF: https://csc.ucdavis.edu/~cmg/papers/ECA54.pdf. Used: regular domain definition p. 172; particle definition and domain filter p. 173; Proposition 1 (ECA 54 domain, period 2) p. 174; particle interactions §5.
3. Wim Hordijk, Cosma Rohilla Shalizi and James P. Crutchfield, "Upper bound on the products of particle interactions in cellular automata", *Physica D* **154** (2001), 240–258. PDF: https://csc.ucdavis.edu/~cmg/papers/Hordijk.PhysicaD2001.pdf. Used: statement that particles are not defined from first principles and are assumed recognisable p. 241; domain properties p. 243; Definition 1 (particle as finite-width wedge between domains), Definition 2 (intrinsic periodicity), displacement and velocity p. 244; Theorem 1 p. 246.
4. Adam Rupe and James P. Crutchfield, "Local Causal States and Discrete Coherent Structures", *Chaos* **28** (2018), 075312; arXiv:1801.00515. PDF: https://arxiv.org/pdf/1801.00515. Used: causal equivalence and lightcone templates arXiv v1 pp. 4–5, Eqs. (1)–(3); domain definitions and translation-symmetry tiling pp. 9–11, Eqs. (8)–(11); coherent-structure definition (spatially localized, temporally persistent broken symmetry; spatial locality and Lagrangian temporal persistence) p. 11; ECA 54 γ phase slips and β bound state pp. 15–17; ECA 110 14-state single-phase domain p. 18; conclusions p. 23.
5. David Rideout and Petros Wallden, "Spacelike distance from discrete causal order", *Classical and Quantum Gravity* **26** (2009), 155013; arXiv:0810.1768. PDF: https://arxiv.org/pdf/0810.1768. Used: causal set, link, chain, antichain definitions p. 2; timelike distance as longest chain p. 4; failure of naive spacelike distance in `d>2` pp. 5–6; Definition 3 p. 17 and Definition 4/Theorem Eq. (4.2) pp. 17–18; Definitions 6–8 pp. 18–19; 2-link distance Steps 1–5 pp. 23–24 and Definition 9 (s-link) p. 26; curved-spacetime caveat p. 27.
6. Glynn Winskel, "Event structures", in *Petri Nets: Central Models and Their Properties*, Lecture Notes in Computer Science **255**, Springer (1987), pp. 325–392. PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf. Used: Definition 1.1.1 (event structure) p. 326; Definition 1.1.2 (configuration) p. 327; Examples 1.1.5 (conflict) and 1.1.6 (concurrency) p. 327; stable event structures Definition 1.2.1 p. 331; local causal order Definition 1.2.5 p. 332; Example 1.2.7 p. 333 (local causal orders need not be restrictions of a global partial order).
7. Stephen Wolfram, "How Is It That Things Can Move?" / "On the Concept of Motion", Wolfram Institute output, https://wolframinstitute.org/output/on-the-concept-of-motion (programmatic essay; not a formal theorem). Used only for framing: motion requires space/time/things; persistent identity as collective feature; CA particles against backgrounds; observer inside sees only the causal graph.

**Evidence labels.** Published definitions/results above are cited with pages; the Rule 110 ether phase check (`E₃=σ²E₀`), the 420-cell-ring bounded-perturbation check, and Propositions 1, 2, 4, 5 are this report's own derivations/coincidental finite checks, not claims of literature novelty. No novelty claim is made for antichain width or automorphism-based persistence; prior-art searches found no slice-free intrinsic object criterion combining these elements, but this was a time-boxed search and is not an exhaustive novelty audit.

## 8. Residual risks and limitations

- The finite-ring check was exploratory and not saved as a test suite; it is reported as an exact finite observation, not a formal proof.
- `w(R)` (order width) is not a metric width and may be infinite for physically localized structures in non-locally-finite or high-dimension fabrics; more intrinsic geometric measures (interval volume, 2-link/s-link distance) are needed.
- The background-relative criterion C3 is the weakest point: no canonical background selection is established; the report treats this as a boundary result, not a solution.
- Functional/generative persistence (C4 nonperiodic, C5) is a sketch; no theorem or exhaustive counterexample is given for universal computation or asynchronous fabrics.
- The motion-as-geometry proposition is proved only at the level of background translation groups in a CA-like fabric; its Lorentzian/causal-set lift is not established (there is no canonical space/time splitting in a causal set).
- No claim is made that any named candidate is necessary for all admissible fabrics; F9/F10 give explicit limits.
