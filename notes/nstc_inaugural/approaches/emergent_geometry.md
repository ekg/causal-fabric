# Emergent Geometry from Causal and Informational Constraints — Independent Foundational Memo

**Lane:** `notes/nstc_inaugural/approaches/emergent_geometry.md` (Necessary Spacetime of Computation, inaugural cycle, Wave 1).
**Author context:** independent fresh-context researcher (glm-5.3); wrote this memo from `NECESSARY_SPACETIME_PROGRAM.md` + `manuscript_necessary_spacetime.md` + the inherited prior corpus ledgers (`ASSUMPTIONS.md`, `STATUS.md`, `sources/round10_*`, Round-24–37 manuscripts) and web prior art. **No other Wave-1 lane outputs were read**; overlap with sibling lanes is possible and should be resolved by the synthesis stage.
**Status:** complete for Wave 1. All executable results below were actually run (Python 3.12.3, stdlib only, exact integer/`Fraction` arithmetic; floats only where labeled `[float]`). Script and raw output are embedded verbatim in Appendix A/B with SHA-256 for independent replay.

---

## 1. The problem, stated without a background

The central question of the program, specialized to this lane: **which geometric notions (distance, neighborhood, volume, boundary, dimension, connectivity, curvature) can be defined and distinguished using only causal and informational structure of a finite computation — no background lattice, no metric, no coordinates, and no primitive global clock?** And the inverse question: which of those notions are *forced* by a behavior (identifiable across all admissible realizations), and which are realization-relative?

Precision on "no global clock" (this is where most hidden clocks sneak in):

- **Banned:** a primitive time coordinate `t`, a tick function, a privileged foliation/simultaneity, "the state of the whole system at time t", synchronous update as an unstated assumption, and any estimator that reads coordinates off a supplied embedding.
- **Allowed (derived, declared):** the *height* (longest-chain depth) function of a poset is order-defined and observer-independent; counts of events in intervals; chain-relative coordinates of Section 3.13 (each is a *derived* clock attached to a declared observer chain, never a global one). Any use of these must say so.
- The generator side of an experiment *may* use a background (a sprinkling into Minkowski space, a CA on a lattice); the *inference* side must receive only the unlabeled order.

Two distinct layers must never be conflated, and this memo's central negative finding (Theorem T3) lives exactly in their gap:

- **L1 (order layer):** a finite poset of computational events. Geometry defined here is isomorphism-invariant by construction.
- **L2 (behavior layer):** what an observer of the computation can see (traces at ports, input-output relation). Geometry at L1 is *a fortiori* not determined by L2 unless one proves identifiability; Section 6 shows this fails badly in general.

## 2. Primitive objects

- **P0 (event poset / computational causet).** A finite strict poset `P = (E, <)` (interval-finite trivially, since finite). Events carry no coordinates. Labels, ports, and alphabets, when used, are *declared* interface conventions, charged per the repo's `ASSUMPTIONS.md` A1–A5 (model finiteness, interface semantics, clock accounting, observation semantics, cost units).
- **P1 (behavior).** A prefix-closed set `L ⊆ Σ*` of linear traces over action alphabet `Σ` (reactive machine), or an input–output relation. This is the *least* structured behavior notion; richer notions (pomsets, event structures, partial-order traces) are explicitly different objects (Section 4, T3).
- **P2 (realization).** A machine/network whose executions generate the behavior; its *causal realization* is an event poset (plus interface labeling) admitted by that behavior. The set `R(B)` of admissible realizations of behavior `B` is the stage for identifiability questions.
- **P3 (generator classes, for experiments).** Poisson-style sprinklings into flat 1+1 and 2+1 diamonds; deterministic 1D cellular-automaton strip causets; random graph orders (Bollobás–Brightwell `P_{n,p}`); Kleitman–Rothschild-style 3-layer orders. Caps declared in Appendix A.
- **P4 (intrinsic/observer).** All constructions below take only `P` (order), or `P` plus a declared observer chain, or the behavior plus declared intervention access.

## 3. Intrinsic geometry toolkit — exact, clock-free definitions

Each entry: definition, status (established / adapted / proposed), clock audit, and what convention must be declared.

**3.1 Interval and interval volume.** `I(x,y) = {z : x < z < y}`; `N(x,y) = |I(x,y)|`. Order-only. *Volume = counting* is the causal-set convention ("number = volume"; Sorkin's causal metric hypothesis: order + number = geometry — [Sor03], [Sur19]). Declared convention: event granularity (what counts as one event) fixes the density; cf. L2 in Section 6.

**3.2 Links (transitive reduction).** `x ≺₀ y` iff `x < y` and no `z` with `x < z < y`. Order-only. Link counts are the discreteness-scale analog of null steps ([BK24] builds proper time from links).

**3.3 Height and width.** Height `h(x)` = length of the longest chain ending at `x`; `h(P)` = max; width `w(P)` = max antichain = min chain cover (Dilworth's theorem, [Dil50]; classical). Clock audit: height is *derived*, not a supplied clock — it is the order's own rank, invariant under isomorphism; using it as a coordinate is legitimate only as a derived construction. Width is the exact "number of sequential agents" invariant of a realization (width = minimum number of chains covering P = minimum number of strictly sequential sites that can host all events).

**3.4 Timelike distance.** `τ(x,y)` = number of links in the longest chain from `x` to `y`. Order-only. Established calibration for *sprinklings*: `τ_C(a,b) = α_d ρ^{-1/(d+1)} n_C(a,b) → τ_M(a,b)` in probability, `α_1 = 1/√2`, with fluctuation exponent `β_1 = 1/3` ([BK24] Eq. (1)–(2), full text inspected). **Caveat (tested in E7):** the calibration is Poisson-specific; deterministic causets have no such constant (lattice quantization instead).

**3.5 Spacelike distance via causal overlap** (adapted from [BK24]). For spacelike-separated `a,b` and `c` in their common past, with `A = I(c,a)\I(c,b)`, `C = I(c,a)∩I(c,b)`: `O(a,b) = N[C]/(N[A]+N[C]) ∈ [0,1]`; choose `c` balancing `N[A∪C] ≈ N[B∪C]` (their second filter uses only causet information). In 1+1: `d(a,b) = τ_c (1−O)/√O` ([BK24] Eq. (16),(24),(28)). Order-only. [BK24] show estimation errors vanish as `ρ→∞` even at Planck scale (their Eq. (30)–(31)). **Transfer question (E7): does this survive on deterministic computational causets?** — ordinal transfer yes (0 monotonicity violations on the CA strip), metric calibration no (ratios 0.68–0.87, nonconstant).

**3.6 The cut lattice: the `l1` geometry of global states** (established math; packaging for computation is the contribution; Theorem T1). For poset `P`, the set `Id(P)` of order ideals (downward-closed event sets = Lamport's *consistent global states* / cuts), ordered by inclusion, is a distributive lattice (meet = ∩, join = ∪); its covering graph connects cuts differing by one event; **graph distance is exactly `d(J,K) = |J Δ K|`**, an isometric embedding into the hypercube `{0,1}^{E}` (partial cube); the median of three cuts is the majority vote `(J∩K)∪(J∩L)∪(K∩L)`; join-irreducible ideals ↔ events (Birkhoff representation). Vector clocks are exactly coordinates in this hypercube ([Fid88], [Mat89]). Clock audit: no clock anywhere; cuts are the order's own "states". Established attributions: distributive-lattice representation (Birkhoff; [DP02]), partial cubes ([Djo73], [Win84]), median graph structure (classical; e.g. [Mul80], [vdV93]); consistent-cut lattice in distributed-systems theory: [Mat89], [Lam78], and the concurrency-theory literature ([NW]). What is *not* prior art to my knowledge: reading this as the computation's **intrinsic state-space geometry** (distance = "how many commitments separate two global states", volume = number of cuts, dimension classes = events) and connecting it to spatial composition laws (3.7). Novelty label: **new packaging, not new mathematics.**

**3.7 State-space volume laws (exact; verified E2).** Let `V(P) = |Id(P)|`. Then: parallel composition (disjoint union of independent subsystems) multiplies: `V(P₁ ⊔ P₂) = V(P₁)·V(P₂)`; barrier sequencing (ordinal sum) adds minus the shared final state: `V(P₁ ⊕ P₂) = V(P₁)+V(P₂)−1`. Slogan: **concurrency multiplies state volume; time adds it.** Exact, elementary, clock-free; an intrinsic signature distinguishing "parallel" from "serial" organization from order alone.

**3.8 Dimension, route 1: interval-volume growth.** Define `d_growth(P)` from the exponent of `N(x_T, y_T)` against link-separation `T` along a maximal chain direction. For geometric causets this is the exact order-theoretic version of the causal-set "midpoint-scaling" idea ([Rei03] tests such estimators; [Sur19] §3.2). **Exact certificates on deterministic causets (E4):** the 1+1 lattice cone satisfies `|I(T)| = ⌊T²/2⌋ + T + 1`, i.e. exactly `T²/2 + T + 1` on even-`T` and `T²/2 + T + 1/2` on odd-`T` events — an exact quadratic on each *intrinsic height-parity sublattice* (height parity is order-defined), with leading coefficient `1/2` matching the continuum 1+1 diamond area `T²/2` at unit density. The 2+1 cone's counts are **not** polynomial (Gauss-circle sums): certified by exact cubic fit through `T=1..4` failing at `T=5,6,7` with residuals (54 vs 38, 107 vs 67, 192 vs 96) — an exact finite witness that *arithmetic fluctuation, not curvature*, breaks polynomial volume laws in lattice causets (limitation L4).

**3.9 Dimension, route 2: Myrheim–Meyer order fraction** (established; exact rational implementation here). For a uniform sprinkling into a flat `d`-dimensional Alexandrov interval, `⟨C₂⟩/⟨C₁⟩² = f₀(d) = Γ(d+1)Γ(d/2)/(4Γ(3d/2))` with `C₁` = element count and `C₂` = unordered comparable pairs ([Myr78], [Mey88], formula as in [RSS13] Eq. (11) with their `n` = dimension). I observe `f₀(d)` is **rational for every integer d** (the half-integer Γ's cancel), so the estimator's comparison table is exact: `f₀(1)=1/2, f₀(2)=1/4, f₀(3)=4/35, f₀(4)=1/20, f₀(5)=64/3003, f₀(6)=1/112, f₀(7)=512/138567, f₀(8)=1/660` (verified against the Γ formula, E1). Estimate `d̂ = argmin_d |r/𝒞(n,2) − 2 f₀(d)|` with all comparisons in exact `Fraction` arithmetic. Caveats: finite-`n` bias, sprinkling-shape dependence, and a demonstrated false-geometry mode (E5: KR-layered orders score `d̂=2`).

**3.10 Dimension, route 3: Dushnik–Miller order dimension as a separator (not an estimator).** `dim_DM(P)` = minimum number of linear extensions whose intersection is `P` ([DM41]; [Tro92]; recognizing `dim ≤ k` is NP-complete for `k ≥ 3` [Yan82]). Load-bearing known result: the *continuum* 1+`n` Minkowski order has `dim_DM = ℵ₀` for all `n ≥ 2` (Müller 2023, [Mü23], abstract-verified preprint) — while every 1+1 causal order (finite!) has `dim_DM ≤ 2` (Theorem T2a). Above 1+1, order dimension detaches from geometric dimension; a recent preprint (Robles Elvira 2026, [RE26]) explicitly flags this detachment and builds polynomial-time *certificates* of manifoldlikeness ("causal tomography") — current frontier, unreviewed. My bounded exact search (E6) found certified 3-realizers for some small 2+1 sprinklings but none of size ≤ 3 for `n ≥ 12` within caps; all claims of absence are cap-relative only (never impossibility; repo discipline). Also related but distinct: Meyer's "Minkowski dimension" of posets via sphere containment ([Mey93]).

**3.11 Curvature/defect, computationally.** Two intrinsic defect notions, both exact and executed:
- *(a) Interval-anomaly localization (E3, run).* Delete one unknown interior event from a deterministic causet; recompute all interval sizes. The affected pairs are exactly those whose interval contained the defect; the intersection of the affected (intact) intervals localizes the defect. Result: **region of size exactly 1 = the deleted event**, both for holes `(4,4)` (576 affected pairs) and `(3,6)` (406 affected pairs) on the 9×9 CA strip. This is an exact, metric-free defect-localization certificate.
- *(b) Benincasa–Dowker-type operators.* The BD discrete d'Alembertian/action on sprinkled causets ([BD10]; [DG13]; [BBD16]) gives an order-only curvature proxy whose expectation is the Ricci scalar for manifoldlike causets. **Caveat:** its coefficients are Poisson-calibrated; on deterministic lattice causets the naive operator mis-calibrates (cf. E4's non-polynomial 2+1 counts), so the computational analog needs exact reweighting per generator class. Not executed here; proposed for the exact-lab lane.

**3.12 Boundary, intrinsically.** Two certificates: *(i) link-degree pattern* — interior events of the free 1+1 strip have exactly 3 future links (uniform degree; 3 distinct degree classes including clipped boundary classes), while sprinklings have 5–8 distinct degree values with Poisson tails (E5 table). Uniform bounded degree patterns are an *intrinsic regularity fingerprint* of deterministic lattice causets — precisely the finite-valency/regularity that Bombelli–Henson–Sorkin prove incompatible with Lorentz-invariant sprinkling-based discreteness in `n > 1` ([BHS09], repo ledger C38), and the parity sublattices of 3.8 are the same fingerprint in interval counts. *(ii)* interval-count deviation from the flat law near edges (same machinery as 3.11(a)).

**3.13 Observers: chain-relative clocks (the no-global-clock answer).** An observer is a declared maximal chain `C` (its own event history). Its *clock coordinate* of event `x` is `τ_C(x) = |{c ∈ C : c ≤ x}|` — "how many of my ticks are in `x`'s causal past". Properties (all verified exactly, E2b): it is monotone for causal order (0 violations, both observers, all 720 pairs), and different observers' coordinates disagree (52/72 events on the 9×9 strip; e.g. event `(0,0)` has `τ_{O1}=1, τ_{O2}=0` and event `(0,8)` the reverse) — i.e., **simultaneity/dating is frame-dependent while causal order is invariant: relativity of cut-foliation without any physics.** This is the operational clock the program demands (cf. cadence-lean local pass counts; causal-set "matter clocks as chains", cf. [BK24] §II and [Dow19]). Declared assumption: *which* chain is the observer is an input, not derived.

**3.14 Informational geometry (behavior layer; definitional, with one executed stub).** For behaviors with declared intervention access (repo Round-15 `do()` semantics), define the *influence hypergraph*: `e → e'` iff some intervention at interface `e` changes the response at `e'` with all else fixed; graph distance in its transitive reduction is an information-geometric "communication distance". Declared assumptions: port identity/addressing (charged), determinism or declared stochastic semantics, and a *faithfulness analogue* (no exact cancellations hiding influence) — the causal-discovery literature's core assumption ([SGS00]; minimality vs faithfulness distinction as in SGS Ch. 3; [Pea09] for `do()`), which is known to be exactly the fragile part. Constraint-system geometry gives an exact metric-free version: separator/isoperimetric profiles of the dependency hypergraph (`|E(S, S̄)| ≥ c·vol(S)^{(δ−1)/δ}` defines graph isoperimetric dimension, [CY95], [LLR95]; acyclicity/hypertree width [BFMY83], [GLS02] as "how tree-like is the information topology"). Adjacent-named prior art to not collide with: *Causal Geometry* of Chvykov–Hoel ([CH21]) is an information-geometric study of causal models — different object (no order-theoretic spacetime), cited to avoid a name clash. **Executed stub (E5-informed):** none for the interventional part — proposed as a blinded generator/inference protocol in Section 8 (influence-graph reconstruction from `do()`-queries with prediction-before-reveal), deliberately left to the observability/exact-lab lanes.

## 4. Exact statements proved or certified here

**T1 (Cut-lattice geometry; established math, restated; instance-verified).** For every finite poset `P`: `Id(P)` is a distributive lattice whose covering graph is a median partial cube, isometric under `J ↦ 1_J ∈ {0,1}^{E}` with `d(J,K) = |J Δ K|`; Θ-classes ↔ events; `V(P₁ ⊔ P₂) = V(P₁)V(P₂)` and `V(P₁ ⊕ P₂) = V(P₁)+V(P₂)−1`. *Proof:* standard (Birkhoff representation; hypercube embedding is isometric because a shortest path adds/removes exactly the events in the symmetric difference in any dependency-respecting order; median = majority ideal). Verified on instances (E2): 8-event message system (27 cuts): 0 all-pairs violations (216 ordered pairs), 0/2925 median violations, join-irreducibles = 8 = events; 10-event sprinkle (108 cuts): 0 violations, 0/4000 sampled median violations; volume laws exact. **Lean target:** elementary content, well-suited to the Lean lane (finite order theory; no analysis).

**T2 (1+1 computational causets are exactly two-dimensional in the order-theoretic sense).**
- *(a)* The 1+1 light-cone order `(t,x) ≺ (t',x')` iff `t<t' ∧ |x−x'| ≤ t'−t` equals the restriction of the product order on null coordinates `(u,v) = (t+x, t−x)`. Hence **every finite 1+1 causal order — every 1D radius-r CA event poset, every 1+1 sprinkling — has `dim_DM ≤ 2`**, with an explicit certified realizer (sort by `u`; sort by `v`). *Proof:* the coordinate map is an order embedding (both inequalities are exactly `u ≤ u'`, `v ≤ v'`; incomparable pairs have strictly opposite `u,v` order); subposets of products of two chains have order dimension ≤ 2 ([DM41]). Certified computationally on **15/15** instances (12 sprinkles n=60, 3 CA strips; E6). The two realizer coordinates *are* the CA's left/right light-cone coordinates — recovered from the unlabeled order alone.
- *(b)* Interval-volume law (E4, exact): closed-diamond size `|I(T)| = ⌊T²/2⌋+T+1`, exactly quadratic on each height-parity sublattice (fits verified by exact `Fraction` interpolation with held-out predictions exact at `T=8,10` and `T=7,9`), leading coefficient `1/2` = continuum diamond area. Consequences: an **exact, clock-free, certificate-based spacetime-dimension-2 recovery** for 1D CA causets, and an intrinsic parity (sublattice) structure invisible to sprinkling-based methods.

**T3 (Trivialization/limitation theorem: traces alone force no space).** Every prefix-closed trace language `L ⊆ Σ*` has a *sequential, width-1* realization: the prefix-tree machine with state = history prefix (finite-state iff `L` has finitely many prefixes; otherwise finitely many *reachable* states per finite horizon). *Proof:* immediate construction. Therefore **no notion of space, neighborhood, or width is identifiable from letter-level linear trace behavior alone**; concurrency is invisible at that level (the classical interleaving collapse; [NW] formalizes the level distinction: trace languages vs event structures vs pomsets). Geometry becomes identifiable only through (i) partial-order-level behavior (pomsets/event structures — where the set of linear extensions determines the poset by `x ≤ y ⟺ x precedes y in all extensions`), (ii) resource valuations (per-site state bounds, communication costs, latency — the natural home of the repo's Round-32 (6,3)/(3,6) profile asymmetry and Round-34 memory-premium results), or (iii) declared interface topology (port co-location), which is itself a *spatial assumption that must be declared, not derived*. Status: elementary observation, folklore-adjacent; the load-bearing content is *where the geometry can and cannot live*.

## 5. Executed experiments (small finite systems, exact arithmetic)

All numbers below are from the single seeded run in Appendix B (global seed 20260704; replay: `python3 emergent_geometry_lab.py`, stdlib only).

**E1 — Exact MM table.** `f₀(d)` as exact rationals for `d = 1..8` (§3.9), verified against the Γ-formula by independent exact evaluation.

**E2 — Cut-lattice verification + volume laws (T1).** As in §4: 0 violations everywhere; `V(P₁⊔P₂) = V₁²` and `V(P₁⊕P₂) = 2V₁−1` exact on chains of length 3 and 4.

**E2b — Observer chains (§3.13).** Both worldlines valid maximal chains; monotone coordinates (0 violations each); 52/72 events dated differently by the two observers.

**E3 — Defect localization (§3.11a).** Hole `(4,4)`: 1776 pairs checked, 576 intervals changed, localization region = `{(4,4)}` (size 1). Hole `(3,6)`: 1781 checked, 406 affected, region size 1. Exact, no coordinates used by the localizer.

**E4 — Interval-growth certificates (T2b, §3.8).** 1+1: `|I(T)| = [2,5,8,13,18,25,32,41,50,61]`; even-`T` quadratic `T²/2+T+1` and odd-`T` quadratic `T²/2+T+1/2`, both with exact held-out predictions. 2+1: `[2,7,12,25,38,67,96]`; the exact cubic through `T=1..4` is `−11 + (59/3)T − 8T² + (4/3)T³` and *fails* at `T=5,6,7` (predictions 54, 107, 192) — certified non-cubicity of lattice interval growth in 2+1 (arithmetic/Gauss-circle obstruction; L4).

**E5 — Blinded generator/inference corpus (n=60–80, 48 instances, declared caps).** Classes: 12× 1+1 diamond sprinkles, 12× 2+1 diamond sprinkles, 6× CA strips (T=7, W=8..10), 12× random graph orders (`p=0.03`), 6× KR 3-layer orders. Inference features computed from order only: comparable fraction (exact `Fraction`), MM `d̂`, height, Dilworth width, max interval, link-degree profile. Calibrated thresholds from 6 training M2/M3 instances; confusion on 36 held-out:
- Full rule (MM + height + width thresholds): 2D→2D 6/6; 3D→3D 4/6; non-geo→non-geo 18/18; **CA strips (geometric 2D) all misclassified** as non-geometric (height 8 < threshold 11 — a slab/boundary effect, L9); 2/12 M3 misestimated `d̂=4` (finite-size order-fraction noise, L5).
- MM order-fraction *alone*: 2D→2D 12/12 (includes the 6 CA strips, correctly); **KR-layered orders produce 6/6 false "geometric-2D"** (comparable fraction ≈ 0.39–0.47 ≈ the 1+1 value) — a certified false-geometry mode of single-invariant rules; random graph orders at `p=0.03` would read as "5-dimensional" (`d̂=5`, fraction ≈ 0.024–0.067 ≈ `2f₀(5)`).
- Held-out accuracy both rules 0.778 `[float]`, with *complementary* failure modes. **Lesson (finding, not failure):** no single order-invariant certifies geometry; the interval-growth certificate (E4) is the right replacement for raw height and is already exact for CA strips.

**E6 — DM order dimension (certificates + bounded searches).** 15/15 of the 1+1 causets (sprinkles and CA strips): certified 2-realizers via null coordinates (T2a). 2+1 sprinkles: certified 3-realizer at `n=10`; no realizer ≤ 3 found within caps at `n=12,14`. Random graph order `n=10`: certified 3; `n=12`: none ≤ 3 within caps. KR `n=12,14`: none ≤ 3 within caps. All absences are cap-relative (search caps: 300 extensions × 40 restarts), consistent with the known detachment of order dimension from geometric dimension above 1+1 ([Mü23], [RE26]); no impossibility is claimed.

**E7 — Causal-overlap distance transfer (§3.5).** On 1+1 sprinkles (n=60): only 4 same-time pairs admit a usable balancing `c`; interval counts are so small that the BK score is noise-dominated (3/6 rank violations vs true distance). This is *consistent with* [BK24]'s own error analysis (their Eq. (30)–(31) requires `ρV[C] → ∞`): **metric reconstruction from causal structure has a minimum information density** — a resource caveat, not a refutation. On the deterministic CA strip (6 pairs): BK score strictly monotone in true lattice distance (0/15 violations), `O` exact rationals (e.g. `17/23, 6/11, 7/19, 7/15, 2/3`), but `d_est/d_true ∈ [0.68, 0.87]` `[float]` and nonconstant — **ordinal geometry transfers to deterministic causets; the Poisson metric calibration does not.**

## 6. Limitations and hidden-assumption ledger (per `ASSUMPTIONS.md` discipline)

- **L1 Granularity/atomicity.** All volume/dimension constructions consume a declared event-atomicity and a "number = volume" convention; refinement/coarse-graining (causal-set thinning analog, [Sor03]) changes counts; invariance of `d_growth` and `d̂` under random thinning is *assumed in the causal-set setting and untested here* for computational causets (open question Q4).
- **L2 Generator-vs-inference honesty.** Sprinkling estimators (MM, BK, BD) are calibrated for Poisson randomness in *flat* diamonds; shape, density, and finite-`n` effects all shift them (E5: 2/12 M3 misestimates).
- **L3 Deterministic regularity vs Lorentz invariance.** Computational causets are typically regular (uniform link degree, parity sublattices, zero count-variance) — an intrinsic fingerprint (E5/E4) that is exactly what [BHS09] excludes for equivariant sprinkling discreteness in `n>1`, and what [DS20]'s zero-one law excludes as a preferred lattice for sprinklings. **No claim is made that computational causets are physically Lorentz invariant**; rather, regularity itself is an order-detectable invariant separating computational/lattice causets from sprinkled ones.
- **L4 Arithmetic obstruction.** 2+1 lattice interval volumes are provably non-polynomial (Gauss-circle sums; exact certificate E4). Dimension estimators that assume smooth power-law volume growth must handle number-theoretic fluctuation on deterministic causets.
- **L5 Estimator noise floors.** At n=60, MM misclassifies ~17% of M3 instances; BK distance needs unattainably dense intervals at that size (E7). Small systems certify *structure* (monotonicity, exact laws, realizers) far better than *metrics*.
- **L6 Bounded searches never prove impossibility.** All "no realizer found" results in E6 are cap-relative. Conversely every positive claim carries an exactly verified certificate (realizer checked against the definition).
- **L7 Identifiability boundary.** Geometry is defined on realizations (L1 objects); T3 shows the behavior layer (traces) determines none of it. The correct behavior-level notion is an *envelope* (min/max over `R(B)`, or invariants of all realizations) — formalizing this and connecting to Round-32/37 non-identifiability phenomena is open (Q2).
- **L8 Interface conventions are spatial assumptions.** Ports, addressing, co-location of observers, and intervention access must be declared and charged (repo A1–A5); the "influence hypergraph" of §3.14 inherits all of causal discovery's faithfulness fragility ([SGS00]).
- **L9 Height is not geometry.** Threshold rules on height conflate temporal extent with dimension (CA-strip false negatives, E5). Interval-growth laws replace them.
- **L10 Spatial vs spacetime dimension.** All order-only invariants estimate *spacetime* dimension; splitting off "space" requires a declared observer chain, a Cauchy-slice convention (an unextendable antichain — [BK24] note there are uncountably many choices and the choice is not intrinsic), or the balanced-`c` trick of §3.5. The split is convention-relative; the convention must be named.
- **L11 Poset-only excludes conflict/nondeterminism.** `Id(P)` models conflict-free event structures; Winskel's event structures with conflict require the configuration-set generalization ([NW]) — the cut-lattice theorem extends to those (configurations of a conflict-free event structure = ideals), but the *conflict* structure is extra information this memo does not treat.
- **L12 No manifoldlikeness theorem for computation.** Nothing proved here or known to me shows that causets generated by computations are manifoldlike; the certification program of [RE26] is the current frontier and is unreviewed. All my "geometric" verdicts are relative to declared generator classes.
- **L13 Float discipline.** Floats appear only in display and in the BK `√O` step and error ratios, all labeled `[float]`; every certificate (realizers, fits, localizations, counts, monotonicity) is exact-integer/`Fraction` verified.
- **L14 No physics claims.** All constructs are order-theoretic/combinatorial; analogies to relativity (§3.13) are structural, not physical; no claim about physical spacetime, Lorentz frames, or quantum gravity is made or implied (repo Round-10 scope discipline F8-style).
- **L15 Novelty caution.** T1's mathematics and the causal-set estimators are established; this memo's genuinely new content is limited to: the exact transfer/comparison of those tools to *deterministic computational* causets (parity sublattice law, Gauss-circle non-polynomiality certificate, BK ordinal-but-not-metric transfer), the interval-anomaly defect localization certificate, the state-space volume composition laws in this computational reading, T3's placement of geometry's identifiability boundary, and the exact-rational MM implementation. The synthesis stage should treat everything else as prior art (Section 7).

## 7. Prior-art map (exact sources, read status, relation)

| # | Source (exact citation) | Read status | Relation to this memo |
|---|---|---|---|
| 1 | Myrheim 1978, CERN preprint TH.2538 (as cited in [Sur19] §3.2) | Reported (secondary) | Origin of order-fraction dimension (§3.9) |
| 2 | Meyer 1988, PhD thesis, MIT (as cited in [Sur19]) | Reported (secondary) | MM estimator; `⟨C_k⟩` moments |
| 3 | Bombelli–Lee–Meyer–Sorkin 1987, *Phys. Rev. Lett.* **59**:521, DOI 10.1103/PhysRevLett.59.521 (repo R10-S61) | Repo-ledger Direct | Causal set program origin; "order + number" |
| 4 | Sorkin 2003, *Causal Sets: Discrete Gravity* (Valdivia notes), arXiv:gr-qc/0309009 | Abstract/snippet | Causal metric hypothesis; counting = volume (§3.1) |
| 5 | Surya 2019, *Living Rev. Relativ.* **22**:5, DOI 10.1007/s41114-019-0023-1 (repo R10-S67) | Repo-ledger Direct | Review: causet axioms, dimension estimators, manifoldlikeness, "regular lightcone lattice not boost-invariant" |
| 6 | Roy–Sinha–Surya 2013, *Discrete geometry of a small causal diamond*, arXiv:1212.0631 | Snippet (Eq. (11)) | Exact `⟨C₂⟩/⟨C₁⟩² = f₀(d)` formula used in E1 |
| 7 | Reid 2003, arXiv:gr-qc/0207103 (conformally flat tests) | Snippet | Dimension-estimator testing practice (incl. midpoint scaling) |
| 8 | Meyer 1993, *Order* **10**:107?, "Spherical containment and the Minkowski dimension of partial orders", DOI 10.1007/BF01110544 | Abstract (Springer) | *Different* poset dimension notion; kept distinct from DM dimension (§3.10) |
| 9 | Benincasa–Dowker 2010, *Phys. Rev. Lett.* **104**:181301, journals.aps.org/prl/abstract/10.1103/PhysRevLett.104.181301 | Abstract (APS) | BD action / discrete d'Alembertian (§3.11b) |
| 10 | Dowker–Glaser 2013, CQG **30**:195016; Belenchia–Benincasa–Dowker 2016, CQG **33**:245018 (IOP DOIs from search) | Abstracts | d'Alembertians in various dimensions; continuum limit |
| 11 | **Boguñá–Krioukov 2024**, *Phys. Rev. D* **110**:024008, DOI 10.1103/PhysRevD.110.024008 | **Direct (full PDF fetched)** | Spacelike distance via causal overlaps; Eqs. (1),(16),(24),(28)–(31) used in §3.4–3.5, E7 |
| 12 | Bombelli–Henson–Sorkin 2009, MPLA **24**:2579, arXiv:gr-qc/0605006 (repo R10-S63, claim C38) | Repo-ledger Direct | No finite-valency equivariant graphs `n>1` → L3 regularity fingerprint |
| 13 | Dowker–Sorkin 2020, "Symmetry-breaking and zero-one laws", CQG **37**:155007, DOI 10.1088/1361-6382/ab81cd, arXiv:1909.06070 (repo R10-S68, claim C40) | Repo-ledger Reported | Sprinklings determine no preferred lattice/orientation → L3 |
| 14 | Brightwell–Gregory 1991, *Phys. Rev. Lett.* **66**:260 | Abstract (APS) | Random discrete spacetime; metric/dimension from random orders |
| 15 | Bollobás–Brightwell 1997, "The dimension of random graph orders", in *Mathematics of Paul Erdős II*, Springer (DOI 10.1007/978-3-642-60406-5_6) | Abstract only — **no theorem quoted** | Motivates RGO controls having large dimension (E6) |
| 16 | **Müller 2023**, arXiv:2303.11237, *Dimensions of ordered spaces and Lorentzian length spaces* | Abstract-verified preprint | `dim_DM(ℝ^{1,n}) = ℵ₀ ∀n≥2` — the detachment of order dimension above 1+1 (§3.10) |
| 17 | **Robles Elvira 2026**, "Causal tomography: certifying manifoldlikeness of a finite causal order from two-dimensional shadows", Zenodo DOI 10.5281/zenodo.21181863, v2026-07-04 | Description-level (unreviewed preprint) | Manifoldlikeness certificates; "Minkowski dimension detaches from DM order dimension"; current frontier (L12) |
| 18 | Dushnik–Miller 1941, *Amer. J. Math.* **63**:600 (standard); Trotter 1992, *Combinatorics and Partially Ordered Sets: Dimension Theory* (standard); Yannakakis 1982, *SIAM J. Comput.* **11**:241 (standard) | Standard (memory; flagged) | Order dimension; NP-completeness (§3.10) |
| 19 | Lamport 1978, *Comm. ACM* **21**(7):558 (standard); Fidge 1988 (cs.uky.edu PDF); Mattern 1989 (pages.cs.wisc.edu PDF) | PDFs retrieved (F/M); Lamport standard | Happened-before; vector clocks = cut-lattice coordinates; consistent-cut lattice ([Mat89] lattice result) |
| 20 | Winskel–Nielsen, *Models for Concurrency* (cl.cam.ac.uk PDF; BRICS) | PDF retrieved | Event structures vs trace languages vs pomsets — the level distinction underpinning T3 |
| 21 | Davey–Priestley 2002, *Introduction to Lattices and Order* (standard); Djoković 1973, JCTB **14**:263; Winkler 1984, *Discrete Appl. Math.* **7**:221; Mulder 1980; van de Vel 1993 (standard) | Standard (flagged) | Distributive-lattice representation; partial cubes; median graphs (T1) |
| 22 | Spirtes–Glymour–Scheines 2000, *Causation, Prediction, and Search*, 2nd ed., MIT Press; Pearl 2009, *Causality*, 2nd ed. (standard); Chvykov–Hoel 2021, "Causal Geometry", *Entropy* **23**(1):24 (mdpi.com/1099-4300/23/1/24, search-confirmed) | Standard/search | Faithfulness/minimality (L8); `do()`; name-clack avoidance for §3.14 |
| 23 | Pastawski–Yoshida–Harlow–Preskill 2015, "Holographic quantum error-correcting codes", JHEP 2015:149, DOI 10.1007/JHEP06(2015)149, arXiv:1503.06237 | Abstract | Information constraints inducing (hyperbolic) geometry — speculative/toy; handoff to tensor lane |
| 24 | Krioukov et al. 2010, *Phys. Rev. E* **82**:036106, arXiv:1006.5169 | Abstract | Latent hyperbolic geometry of networks (empirical analog class) |
| 25 | Linial–London–Rabinovich 1995, *Combinatorica* (cs.kent.edu PDF); Chung–Yau 1995 (isoperimetric/Sobolev, hosted PDFs) | PDF retrieved (LLR) | Graph geometry: volume growth, embeddings, isoperimetric dimension (§3.14) |
| 26 | Beeri–Fagin–Maier–Yannakakis 1983, *JACM* **30**(3) (cse.unl.edu PDF); Gottlob–Leone–Scarcello 2002, *JCSS* (S0022000001918094) | PDF retrieved (BFMY) | Constraint-hypergraph acyclicity/width as information topology (§3.14) |
| 27 | Ollivier 2009, *J. Funct. Anal.* **256**(3):810; Forman 2003, *Discrete Comput. Geom.* **29**:323 (standard); network-curvature comparative paper (PMC5988801, URL-recorded) | Standard/URL | Discrete Ricci curvature — *not executed here*; proposed for curvature lane |
| 28 | Levina–Bickel 2004, NIPS (standard) | Standard | Intrinsic dimension from data — the statistical analog class of E5 |
| 29 | Konopka–Markopoulou 2006, arXiv:hep-th/0611197 (+ arXiv:0801.0861) quantum graphity/geometrogenesis | Abstract | Speculative emergent-locality precedent (flagged: later numerical work reportedly favors disconnected subgraphs) |
| 30 | Arrighi–Dowek, "Causal graph dynamics" (arXiv:1202.1098; ScienceDirect S0890540112001642, I&C); Arrighi–Costes–Maignan 2026, "Causal graph rewriting", arXiv:2609.25188 | Abstracts (author lists per listings, not re-verified) | CA generalized to time-varying graphs — adjacent formalism for "no fixed communication topology" |
| 31 | Wolfram Physics Project (wolframphysics.org technical introduction); Gorard 2020, *Complex Systems* **29**(2):3; Aaronson 2002 critique arXiv:quant-ph/0206089 | Site/abstracts | Hypergraph-reduction emergent geometry — speculative; known criticisms recorded |
| 32 | Internal: repo Round-10 source ledger (R10-S61..S75, claims C38–C40); Round-24 endogenous-time (Lamport/vector-clock/Winskel sources); Round-19 CA embedding & product-box depth/communication; Round-26/27 inverse realization; Round-32 marginal-factorization counterexample; Round-34 correlation-elimination memory premium; Round-37 arbitrary-width consistency; `ASSUMPTIONS.md` A1–A5, G1–G9 discipline | Repo-ledger (various) | T3's escape clauses (ii) are exactly these rounds' territory; L2/L3 anchored to repo R10 claims |

## 8. Open questions and proposed follow-ups (handoffs)

- **Q1 (to exact-lab/observability lanes): blinded interventional geometry.** Generator builds machine networks with known influence hypergraphs; inference team queries only `do()`-interventions at declared ports and reconstructs the influence graph; predictions recorded before reveal; measure false-edge rates under deliberate faithfulness violations (path cancellation). None of this is executed here.
- **Q2 (to synthesis/inverse-realization lane): the dimension envelope.** Define `D_min(B)/D_max(B)` = min/max of a declared geometric invariant over all realizations of behavior `B` (e.g., interval-growth exponent). T3 says traces alone collapse the envelope; the open question is which *resource-valued* behaviors separate `D_min` from `D_max` — the Round-32 (6,3)/(3,6) asymmetry and Round-34 premium suggest candidates.
- **Q3 (to Lean lane):** T1, T2a, T2b, T3 are all elementary, constructively provable, and exactly the kind of load-bearing bridge statements the program wants formalized (finite posets, ideals, Birkhoff, Dilworth-free except width; no `sorry`-risk content). Suggested module names: `NecessarySpacetime.CutLattice`, `...LightCone2D`, `...TraceTrivialization`.
- **Q4 (to exact-lab lane): coarse-graining invariance.** Test whether `d_growth`, `d̂`, and the defect-localization certificate survive random thinning (causal-set coarse-graining analog) of deterministic causets; exact, cheap, and directly probes L1.
- **Q5: curvature for deterministic causets.** Define the exactly-reweighted interval-action (BD analog calibrated per generator class, cf. L4's Gauss-circle obstruction) and test whether the E3 defect appears as a *localized curvature* signal; contrast with Ollivier/Forman curvature on the link graph (not run here).
- **Q6: multi-defect ambiguity.** E3 gives region size 1 for single holes; characterize the ambiguity sets for two/more holes (do interval counts distinguish two holes from one bigger hole? conjecture: only up to region candidates, provable by the same intersection argument).
- **Q7: computational manifoldlikeness.** Is there *any* theorem-level sufficient condition under which causets generated by local computational rules (rather than sprinklings) are manifoldlike in the sense of the [RE26] certificate program? Currently nothing is known to me (L12).

## 9. Findings / Surprises / Open questions (stage-format summary)

**Findings.** (1) A complete order-only toolkit exists for distance (timelike chain-count; spacelike causal overlap), volume (counts; state-space cut volume), boundary (link-degree/interval-anomaly), dimension (interval-growth certificates; exact-rational MM; DM separators), curvature-analog (interval anomalies; BD-type pending), and observer-relative time (chain clocks) — with every certificate computed in exact arithmetic. (2) For 1D CA causets the full "flat 2D geometry" is *exactly* recoverable from the unlabeled order: certified 2-realizer (the CA's null coordinates), exact quadratic interval law on parity sublattices with continuum-matching leading coefficient, MM order fraction `d̂=2`. (3) Geometry of the *state space* (cut lattice) is an exact `l1` median geometry with multiplicative/additive composition laws. (4) T3: letter-level traces force *no* spatial structure — geometry is identifiable only at the pomset/resource/interface level.

**Surprises.** (1) The MM order fraction certifies KR-layered random orders as "2D geometric" 6/6 — false geometry from a single invariant, caught only by combining invariants. (2) CA strips were *rejected* by the height-calibrated rule — height conflates slab extent with dimension; interval growth is the honest dimension carrier. (3) 2+1 lattice interval volumes are exactly non-polynomial (Gauss-circle), so "flat" deterministic causets fail smooth power-law tests for arithmetic reasons. (4) The BK causal-overlap distance is *ordinal* on deterministic causets (0 monotonicity violations) but metrically miscalibrated, and noise-dominated at sprinkle sizes realizable in small experiments — metric reconstruction has an information-density floor. (5) Deleting one event is exactly localizable (region size 1) from interval-count anomalies alone.

**Open questions.** Q1–Q7 above; the deepest ones are Q2 (identifiability envelope) and Q7 (computational manifoldlikeness).

---

## Appendix A — Exact laboratory script (verbatim; SHA-256 `d16044dc9901a93e78021b2c4995a4ed8c8fec6ddd860a9e3d0bdd73d56f120c`)

Replay: `python3 emergent_geometry_lab.py` (stdlib only, Python 3.12.3 tested; deterministic, global seed 20260704). Expected output hash: see Appendix B header.

```python
#!/usr/bin/env python3
# emergent_geometry_lab.py
# Exact small-system laboratory for intrinsic (background-free) geometry of finite causets.
# Lane: notes/nstc_inaugural/approaches/emergent_geometry.md  (Necessary Spacetime program, Wave 1)
# Self-contained; stdlib only. All order/count arithmetic is exact (integers / fractions.Fraction).
# Floating point is used ONLY where explicitly labeled [float] (summary comparisons against
# continuum formulas). No float enters any certificate reported as exact.
import random
from fractions import Fraction
from math import factorial, comb

GLOBAL_SEED = 20260704

# ----------------------------------------------------------------------------------
# Poset core. Elements 0..n-1 in a linear-extension index order (generators guarantee it).
# fut[i]/past[i] = bitmask of strictly greater / lower elements.
# ----------------------------------------------------------------------------------
class Poset:
    def __init__(self, n, edges_from, name):
        self.n, self.name = n, name
        fut = [0] * n
        for i in range(n - 1, -1, -1):
            acc = edges_from[i]
            m = edges_from[i]
            while m:
                lsb = m & (-m)
                j = lsb.bit_length() - 1
                acc |= fut[j]
                m ^= lsb
            if acc & (1 << i):
                raise ValueError("cycle")
            fut[i] = acc
        self.fut = fut
        self.past = [0] * n
        for i in range(n):
            m = fut[i]
            while m:
                lsb = m & (-m)
                self.past[lsb.bit_length() - 1] |= (1 << i)
                m ^= lsb

    def interval_mask(self, a, b):
        return self.fut[a] & self.past[b]  # strict open interval

    def links_from(self, i):
        out, m = [], self.fut[i]
        while m:
            lsb = m & (-m)
            j = lsb.bit_length() - 1
            if (self.fut[i] & self.past[j]) == 0:
                out.append(j)
            m ^= lsb
        return out

    def comparable_pairs(self):
        return sum(bin(self.fut[i]).count("1") for i in range(self.n))

    def height(self):
        cnt = [1] * self.n
        for i in range(self.n):
            m, best = self.past[i], 0
            while m:
                lsb = m & (-m)
                j = lsb.bit_length() - 1
                best = max(best, cnt[j] + 1)
                m ^= lsb
            if best:
                cnt[i] = best
        return max(cnt) if self.n else 0

    def longest_chain_links(self, a, b):
        S = self.interval_mask(a, b)
        elems, m = [], S
        while m:
            lsb = m & (-m)
            elems.append(lsb.bit_length() - 1)
            m ^= lsb
        cnt = {}
        for x in elems:
            best, pm = 1, self.past[x] & S
            while pm:
                lsb = pm & (-pm)
                best = max(best, cnt[lsb.bit_length() - 1] + 1)
                pm ^= lsb
            cnt[x] = best
        best_end, pm = 1, self.past[b] & S
        while pm:
            lsb = pm & (-pm)
            best_end = max(best_end, cnt[lsb.bit_length() - 1] + 1)
            pm ^= lsb
        return best_end - 1

    def width_dilworth(self):
        n = self.n
        adj = []
        for i in range(n):
            a, m = [], self.fut[i]
            while m:
                lsb = m & (-m)
                a.append(lsb.bit_length() - 1)
                m ^= lsb
            adj.append(a)
        from collections import deque
        pair_u, pair_v = [-1] * n, [-1] * n
        INF = float("inf")
        dist = [0] * n

        def bfs():
            q = deque()
            for u in range(n):
                if pair_u[u] == -1:
                    dist[u] = 0
                    q.append(u)
                else:
                    dist[u] = INF
            found = False
            while q:
                u = q.popleft()
                for v in adj[u]:
                    pu = pair_v[v]
                    if pu == -1:
                        found = True
                    elif dist[pu] == INF:
                        dist[pu] = dist[u] + 1
                        q.append(pu)
            return found

        def dfs(u):
            for v in adj[u]:
                pu = pair_v[v]
                if pu == -1 or (dist[pu] == dist[u] + 1 and dfs(pu)):
                    pair_u[u], pair_v[v] = v, u
                    return True
            dist[u] = INF
            return False

        matching = 0
        while bfs():
            for u in range(n):
                if pair_u[u] == -1 and dfs(u):
                    matching += 1
        return n - matching

    def max_interval_size(self):
        best = 0
        for a in range(self.n):
            m = self.fut[a]
            while m:
                lsb = m & (-m)
                b = lsb.bit_length() - 1
                best = max(best, bin(self.interval_mask(a, b)).count("1"))
                m ^= lsb
        return best

    def max_future_link_degree(self):
        return max(len(self.links_from(i)) for i in range(self.n))


# ----------------------------------------------------------------------------------
# Generators (exact). Generators may use a background; the inference receives ONLY the
# poset (shuffled coordinates are never used by the estimators below).
# ----------------------------------------------------------------------------------
def sprinkle_11(seed, n, T):
    rng = random.Random(seed)
    pts = []
    seen = set()
    while len(pts) < n:
        t = rng.randrange(0, T + 1)
        x = rng.randrange(-(T // 2), T // 2 + 1)
        if abs(x) <= min(t, T - t) and (t, x) not in seen:
            seen.add((t, x))
            pts.append((t, x))
    pts.sort()
    edges = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if pts[j][0] > pts[i][0] and abs(pts[j][1] - pts[i][1]) <= pts[j][0] - pts[i][0]:
                edges[i] |= 1 << j
    return Poset(n, edges, "M2_sprinkle"), pts


def sprinkle_21(seed, n, T):
    rng = random.Random(seed)
    pts = []
    seen = set()
    while len(pts) < n:
        t = rng.randrange(0, T + 1)
        x = rng.randrange(-(T // 2), T // 2 + 1)
        y = rng.randrange(-(T // 2), T // 2 + 1)
        r = min(t, T - t)
        if x * x + y * y <= r * r and (t, x, y) not in seen:
            seen.add((t, x, y))
            pts.append((t, x, y))
    pts.sort()
    n = len(pts)
    edges = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            dt = pts[j][0] - pts[i][0]
            if dt > 0 and dt * dt >= (pts[j][1] - pts[i][1]) ** 2 + (pts[j][2] - pts[i][2]) ** 2:
                edges[i] |= 1 << j
    return Poset(n, edges, "M3_sprinkle"), pts


def ca_strip(T, W):
    pts = [(t, i) for t in range(T + 1) for i in range(W)]
    n = len(pts)
    edges = [0] * n
    for a in range(n):
        t1, i1 = pts[a]
        for b in range(a + 1, n):
            t2, i2 = pts[b]
            if t2 > t1 and abs(i2 - i1) <= t2 - t1:
                edges[a] |= 1 << b
    return Poset(n, edges, "CA1D_strip"), pts


def cone_11(T):
    pts = [(t, x) for t in range(T + 1) for x in range(-min(t, T - t), min(t, T - t) + 1)]
    n = len(pts)
    edges = [0] * n
    for a in range(n):
        t1, x1 = pts[a]
        for b in range(a + 1, n):
            t2, x2 = pts[b]
            if t2 > t1 and abs(x2 - x1) <= t2 - t1:
                edges[a] |= 1 << b
    return Poset(n, edges, "CONE1"), pts


def cone_21(T):
    pts = []
    for t in range(T + 1):
        r = min(t, T - t)
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if x * x + y * y <= r * r:
                    pts.append((t, x, y))
    n = len(pts)
    edges = [0] * n
    for a in range(n):
        t1, x1, y1 = pts[a]
        for b in range(a + 1, n):
            t2, x2, y2 = pts[b]
            dt = t2 - t1
            if dt > 0 and dt * dt >= (x2 - x1) ** 2 + (y2 - y1) ** 2:
                edges[a] |= 1 << b
    return Poset(n, edges, "CONE2"), pts


def random_graph_order(seed, n, p):
    rng = random.Random(seed)
    edges = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                edges[i] |= 1 << j
    return Poset(n, edges, "RGO"), list(range(n))


def kr_layered(seed, n, p):
    rng = random.Random(seed)
    nA, nB = n // 4, n // 2
    edges = [0] * n
    for a in range(nA):
        for b in range(nA, nA + nB):
            if rng.random() < p:
                edges[a] |= 1 << b
    for b in range(nA, nA + nB):
        for c in range(nA + nB, n):
            if rng.random() < p:
                edges[b] |= 1 << c
    return Poset(n, edges, "KR"), list(range(n))


def message_system():
    # 3 processes, 8 events, 4 messages. Index order is a linear extension of the causal order.
    # chains: a0<a1<a2 ; b0<b1<b2 ; c0<c1 ; messages: a0->b1, b0->a1, b1->c1, c0->a2
    idx = {"a0": 0, "b0": 1, "a1": 2, "b1": 3, "c0": 4, "a2": 5, "b2": 6, "c1": 7}
    n = 8
    edges = [0] * n
    def add(u, v):
        edges[idx[u]] |= 1 << idx[v]
    add("a0", "a1"); add("a1", "a2")
    add("b0", "b1"); add("b1", "b2")
    add("c0", "c1")
    add("a0", "b1"); add("b0", "a1"); add("b1", "c1"); add("c0", "a2")
    return Poset(n, edges, "MSG"), idx


# ----------------------------------------------------------------------------------
# Myrheim-Meyer order-fraction table, EXACT rationals.
# f0(d) = Gamma(d+1)Gamma(d/2)/(4 Gamma(3d/2)) = <C_2>/<C_1>^2 (C_1 = #elements,
# C_2 = #unordered comparable pairs) for Poisson sprinkling into a d-dim flat interval
# (Myrheim 1978; Meyer 1988; Roy-Sinha-Surya arXiv:1212.0631 Eq. (11), their n = dimension).
# Gamma half-integers cancel: f0(d) is rational for every integer d.
# ----------------------------------------------------------------------------------
def f0_exact(d):
    if d % 2 == 0:
        k = d // 2
        return Fraction(factorial(2 * k) * factorial(k - 1), 4 * factorial(3 * k - 1))
    k = (d - 1) // 2
    num = factorial(2 * k + 1) * factorial(2 * k) * (4 ** (3 * k + 1)) * factorial(3 * k + 1)
    den = (4 ** k) * factorial(k) * 4 * factorial(6 * k + 2)
    return Fraction(num, den)

F0_TABLE = {d: f0_exact(d) for d in range(1, 9)}

def mm_dimension_estimate(P):
    n = P.n
    if n < 2:
        return None, None
    r = P.comparable_pairs()
    q = Fraction(r, comb(n, 2))
    best, bestd = None, None
    for d in range(1, 9):
        val = abs(q - 2 * F0_TABLE[d])
        if bestd is None or val < bestd:
            bestd, best = val, d
    return best, q


# ----------------------------------------------------------------------------------
# Cut lattice (ideals): exact instance checks of Theorem T1 (partial-cube l1 geometry).
# ----------------------------------------------------------------------------------
def ideals(P, cap=300000):
    full = (1 << P.n) - 1
    dist = {0: 0}
    frontier = [0]
    while frontier:
        nxt = []
        for I in frontier:
            comp = full & ~I
            m = comp
            while m:
                lsb = m & (-m)
                x = lsb.bit_length() - 1
                if (P.past[x] & comp) == 0:
                    J = I | lsb
                    if J not in dist:
                        dist[J] = dist[I] + 1
                        nxt.append(J)
                        if len(dist) > cap:
                            raise RuntimeError("cap")
                m ^= lsb
        frontier = nxt
    return dist


def check_cut_lattice_geometry(P, max_triples=4000, seed=1):
    dist0 = ideals(P)
    ks = list(dist0.keys())
    k_index = {J: i for i, J in enumerate(ks)}
    n_tr = len(ks)
    # adjacency of the covering graph of the ideal lattice
    adj = [[] for _ in range(n_tr)]
    full = (1 << P.n) - 1
    for i, I in enumerate(ks):
        comp = full & ~I
        m = comp
        while m:
            lsb = m & (-m)
            x = lsb.bit_length() - 1
            if (P.past[x] & comp) == 0:
                J = I | lsb
                adj[i].append(k_index[J])
                adj[k_index[J]].append(i)
            m ^= lsb
    # all-pairs TRUE graph distances (multi-source BFS from every ideal)
    from collections import deque
    D = [[0] * n_tr for _ in range(n_tr)]
    for s in range(n_tr):
        d = [-1] * n_tr
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if d[v] == -1:
                    d[v] = d[u] + 1
                    q.append(v)
        D[s] = d
    bad_directed = 0
    for a in range(n_tr):
        for b in range(n_tr):
            if a == b:
                continue
            if D[a][b] != bin(ks[a] ^ ks[b]).count("1"):
                bad_directed += 1
    rng = random.Random(seed)
    if n_tr <= 100:
        triples = [(i, j, k) for i in range(n_tr) for j in range(i + 1, n_tr) for k in range(j + 1, n_tr)]
    else:
        triples = [(rng.randrange(n_tr), rng.randrange(n_tr), rng.randrange(n_tr)) for _ in range(max_triples)]
    med_bad = med_checked = 0
    for (i, j, k) in triples:
        A, B, C = ks[i], ks[j], ks[k]
        m = (A & B) | (A & C) | (B & C)
        med_checked += 1
        if m not in k_index:
            med_bad += 1
            continue
        mi = k_index[m]
        if not (
            D[i][mi] + D[mi][j] == D[i][j]
            and D[i][mi] + D[mi][k] == D[i][k]
            and D[j][mi] + D[mi][k] == D[j][k]
        ):
            med_bad += 1
    ji = 0
    for J in ks:
        rest, cnt_max = J, 0
        while rest:
            lsb = rest & (-rest)
            x = lsb.bit_length() - 1
            if (P.fut[x] & (J & ~lsb)) == 0:
                cnt_max += 1
            rest ^= lsb
        if cnt_max == 1:
            ji += 1
    return {
        "n_events": P.n,
        "n_ideals(state-space volume)": n_tr,
        "l1_allpairs_violations": bad_directed,
        "median_checks": med_checked,
        "median_violations": med_bad,
        "join_irreducible_ideals(=events if Birkhoff)": ji,
    }


def state_space_volume_law():
    out = []
    for k in (3, 4):
        edges1 = [0] * k
        for i in range(k - 1):
            edges1[i] |= 1 << (i + 1)
        c1 = Poset(k, edges1, "chain")
        V1 = len(ideals(c1))
        edges2 = [0] * (2 * k)
        for i in range(k - 1):
            edges2[i] |= 1 << (i + 1)
            edges2[k + i] |= 1 << (k + i + 1)
        Vdu = len(ideals(Poset(2 * k, edges2, "du")))
        edges3 = list(edges2)
        for i in range(k):
            for j in range(k, 2 * k):
                edges3[i] |= 1 << j
        Vos = len(ideals(Poset(2 * k, edges3, "os")))
        out.append((k, V1, Vdu, V1 * V1, Vos, 2 * V1 - 1))
    return out


# ----------------------------------------------------------------------------------
# Observer chains: chain-relative clocks (no global clock). Exact.
# ----------------------------------------------------------------------------------
def observer_experiment_strip(T=7, W=9):
    P, pts = ca_strip(T, W)
    pos = {p: i for i, p in enumerate(pts)}
    def worldline(i0):
        return [pos[(t, i0)] for t in range(T + 1)]
    def is_chain(chain):
        return all((P.fut[chain[i]] >> chain[i + 1]) & 1 for i in range(len(chain) - 1))
    def coord(chain, x):
        c = 0
        for e in chain:
            if e == x or (P.fut[e] >> x) & 1:
                c += 1
        return c
    O1, O2 = worldline(0), worldline(W - 1)
    viol1 = viol2 = 0
    for a in range(P.n):
        m = P.fut[a]
        while m:
            lsb = m & (-m)
            b = lsb.bit_length() - 1
            if coord(O1, a) > coord(O1, b):
                viol1 += 1
            if coord(O2, a) > coord(O2, b):
                viol2 += 1
            m ^= lsb
    total_disagree = sum(1 for x in range(P.n) if coord(O1, x) != coord(O2, x))
    sample = {}
    for (t, i) in pts[:10]:
        x = pos[(t, i)]
        sample[f"(t={t},i={i})"] = (coord(O1, x), coord(O2, x))
    return {
        "O1,O2_are_chains": (is_chain(O1), is_chain(O2)),
        "monotonicity_violations(O1,O2)": (viol1, viol2),
        "events_with_disagreeing_coords": f"{total_disagree}/{P.n}",
        "sample_coords(O1,O2)": sample,
    }


# ----------------------------------------------------------------------------------
# Defect localization from interval-count anomalies alone (exact).
# ----------------------------------------------------------------------------------
def defect_localization(T=8, W=9, hole=(4, 4)):
    P, pts = ca_strip(T, W)
    pos = {p: i for i, p in enumerate(pts)}
    intact = {}
    for a in range(P.n):
        m = P.fut[a]
        while m:
            lsb = m & (-m)
            b = lsb.bit_length() - 1
            intact[(a, b)] = bin(P.interval_mask(a, b)).count("1")
            m ^= lsb
    h = pos[hole]
    pts2 = [p for p in pts if p != hole]
    n2 = len(pts2)
    edges = [0] * n2
    for a in range(n2):
        t1, i1 = pts2[a]
        for b in range(a + 1, n2):
            t2, i2 = pts2[b]
            if t2 > t1 and abs(i2 - i1) <= t2 - t1:
                edges[a] |= 1 << b
    Q = Poset(n2, edges, "CA1D-hole")
    pos2 = {p: i for i, p in enumerate(pts2)}
    affected = []
    region = None
    checked = 0
    for (a, b), old in intact.items():
        if a == h or b == h:
            continue
        checked += 1
        qa, qb = pos2[pts[a]], pos2[pts[b]]
        newsize = bin(Q.interval_mask(qa, qb)).count("1")
        if newsize != old:
            affected.append((a, b))
            im = P.interval_mask(a, b)
            region = im if region is None else (region & im)
    region_pts = [pts[i] for i in range(P.n) if (region >> i) & 1]
    return {
        "hole": hole,
        "pairs_checked": checked,
        "affected_pairs": len(affected),
        "localization_region": region_pts,
        "region_size": len(region_pts),
        "hole_in_region": hole in region_pts,
        "min_affected_open_interval_size": min(bin(P.interval_mask(a, b)).count("1") for (a, b) in affected) if affected else None,
    }


# ----------------------------------------------------------------------------------
# Causal-overlap spacelike distance (Boguna-Krioukov 2024), exact Fractions.
# ----------------------------------------------------------------------------------
def causal_overlap_distance(P, a, b):
    best = None
    m = P.past[a] & P.past[b]
    while m:
        lsb = m & (-m)
        c = lsb.bit_length() - 1
        IA, IB = P.interval_mask(c, a), P.interval_mask(c, b)
        NAu, NBu = bin(IA).count("1"), bin(IB).count("1")
        NCm = bin(IA & IB).count("1")
        if NAu == 0 or NBu == 0:
            m ^= lsb
            continue  # c is a common direct cause: degenerate for the overlap ratio
        key = (abs(NAu - NBu), -NCm)
        if best is None or key < best[0]:
            best = (key, NCm, NAu)
        m ^= lsb
    if best is None:
        return None
    _, NCm, NAu = best
    return Fraction(NCm, NAu + 1)  # +1 counts the endpoint a itself (closed-interval convention)


def bk_score(P, a, b):
    # BK 1+1: d = tau_c (1-O)/sqrt(O); tau_c via longest-chain link count. [float] for the sqrt only.
    best = None
    m = P.past[a] & P.past[b]
    while m:
        lsb = m & (-m)
        c = lsb.bit_length() - 1
        IA, IB = P.interval_mask(c, a), P.interval_mask(c, b)
        NAu, NBu = bin(IA).count("1"), bin(IB).count("1")
        if NAu == 0 or NBu == 0:
            m ^= lsb
            continue
        key = (abs(NAu - NBu), -bin(IA & IB).count("1"))
        if best is None or key < best[0]:
            best = (key, c)
        m ^= lsb
    if best is None:
        return None, None
    tau = P.longest_chain_links(best[1], a)
    O = causal_overlap_distance(P, a, b)
    return O, tau


def bk_transfer_test_sprinkle():
    P, pts = sprinkle_11(GLOBAL_SEED + 7, 60, 60)
    by_t = {}
    for i, p in enumerate(pts):
        by_t.setdefault(p[0], []).append((i, p))
    results = []
    for t in sorted(by_t):
        lst = sorted(by_t[t], key=lambda z: z[1][1])
        if len(lst) >= 3:
            (ia, pa), (ib, pb) = lst[0], lst[-1]
            O, tau = bk_score(P, ia, ib)
            if O is not None and O < 1:
                d_true = abs(pb[1] - pa[1])
                d_est = tau * (1 - float(O)) / (float(O) ** 0.5)  # [float]
                results.append((t, d_true, tau, str(O), d_est))
    viol = ncmp = 0
    for i in range(len(results)):
        for j in range(i + 1, len(results)):
            ncmp += 1
            if (results[i][1] - results[j][1]) * (results[i][4] - results[j][4]) < 0:
                viol += 1
    return results, viol, ncmp


def bk_transfer_test_strip():
    P, pts = ca_strip(8, 9)
    pos = {p: i for i, p in enumerate(pts)}
    t = 6
    rows = []
    for (i1, i2) in [(2, 4), (2, 6), (4, 6), (1, 7), (3, 7), (1, 4)]:
        a, b = pos[(t, i1)], pos[(t, i2)]
        O, tau = bk_score(P, a, b)
        d_true = abs(i2 - i1)
        d_est = tau * (1 - float(O)) / (float(O) ** 0.5)  # [float]
        rows.append((d_true, tau, str(O), d_est))
    viol = 0
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if (rows[i][0] - rows[j][0]) * (rows[i][3] - rows[j][3]) < 0:
                viol += 1
    return rows, viol


# ----------------------------------------------------------------------------------
# Realizers / Dushnik-Miller dimension (certificates; bounded search otherwise).
# ----------------------------------------------------------------------------------
def realizer_certified(P, Ls):
    ranks = []
    for L in Ls:
        if sorted(L) != list(range(P.n)):
            return False
        rk = [0] * P.n
        for r, x in enumerate(L):
            rk[x] = r
        ranks.append(rk)
        for a in range(P.n):
            m = P.fut[a]
            while m:
                lsb = m & (-m)
                b = lsb.bit_length() - 1
                if rk[a] > rk[b]:
                    return False
                m ^= lsb
    for a in range(P.n):
        for b in range(a + 1, P.n):
            if not ((P.fut[a] >> b) & 1) and not ((P.fut[b] >> a) & 1):
                fwd = any(rk[b] < rk[a] for rk in ranks)
                bwd = any(rk[a] < rk[b] for rk in ranks)
                if not (fwd and bwd):
                    return False
    return True


def null_realizer_11(P, pts):
    L1 = sorted(range(P.n), key=lambda i: (pts[i][0] + pts[i][1], i))
    L2 = sorted(range(P.n), key=lambda i: (pts[i][0] - pts[i][1], i))
    return realizer_certified(P, [L1, L2])


def random_linear_extension(P, rng):
    remaining = (1 << P.n) - 1
    order = []
    while remaining:
        cand, m = [], remaining
        while m:
            lsb = m & (-m)
            x = lsb.bit_length() - 1
            if (P.past[x] & remaining) == 0:
                cand.append(x)
            m ^= lsb
        x = cand[rng.randrange(len(cand))]
        order.append(x)
        remaining &= ~(1 << x)
    return order


def dm_dimension_bounded_search(P, kmax=3, tries=300, restarts=40, seed=9):
    # Need to COVER, for every incomparable unordered pair {a,b}, BOTH orientations.
    # Each linear extension covers exactly one orientation per pair. Greedy set cover over
    # sampled extensions; certificates verified by realizer_certified. Bounded absence is
    # NOT a proof (search cap; repo discipline).
    rng = random.Random(seed)
    incomparable = []
    for a in range(P.n):
        for b in range(a + 1, P.n):
            if not ((P.fut[a] >> b) & 1) and not ((P.fut[b] >> a) & 1):
                incomparable.append((a, b))
    if not incomparable:
        return {"cert": 1, "note": "chain (dim 1)"}
    required = set()
    for (a, b) in incomparable:
        required.add((a, b))
        required.add((b, a))
    exts, covers = [], []
    for _ in range(tries):
        L = random_linear_extension(P, rng)
        rk = [0] * P.n
        for r, x in enumerate(L):
            rk[x] = r
        s = set()
        for (a, b) in incomparable:
            s.add((a, b) if rk[a] < rk[b] else (b, a))
        exts.append(L)
        covers.append(s)
    for k in range(1, kmax + 1):
        for _ in range(restarts):
            need = set(required)
            chosen = []
            ok = True
            for _ in range(k):
                if not need:
                    break
                best_i = max(range(len(covers)), key=lambda i: len(covers[i] & need))
                if not (covers[best_i] & need):
                    ok = False
                    break
                chosen.append(best_i)
                need -= covers[best_i]
            if ok and not need and len(chosen) <= k:
                if realizer_certified(P, [exts[i] for i in chosen]):
                    return {"cert": len(chosen), "certified": True}
    return {"cert": None, "certified": False,
            "note": f"no realizer of size <= {kmax} found within caps (tries={tries}, restarts={restarts})"}


# ----------------------------------------------------------------------------------
# Exact polynomial-interpolation certificates.
# ----------------------------------------------------------------------------------
def exact_poly_fit(xs, ys, degree):
    m = degree + 1
    A = [[Fraction(0)] * (m + 1) for _ in range(m)]
    for r in range(m):
        x = Fraction(xs[r])
        for c in range(m):
            A[r][c] = x ** c
        A[r][m] = Fraction(ys[r])
    for c in range(m):
        piv = next(r for r in range(c, m) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(m):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [A[r][i] - f * A[c][i] for i in range(m + 1)]
    coeffs = [A[r][m] for r in range(m)]
    def p(x):
        return sum(coeffs[i] * Fraction(x) ** i for i in range(m))
    return coeffs, p


# ----------------------------------------------------------------------------------
# Blinded corpus + calibrated classifier.
# ----------------------------------------------------------------------------------
def corpus_features(P):
    dhat, q = mm_dimension_estimate(P)
    return {
        "class_marker": P.name,
        "n": P.n,
        "comparable_fraction": str(q),
        "mm_dhat": dhat,
        "height": P.height(),
        "width": P.width_dilworth(),
        "max_interval": P.max_interval_size(),
        "max_future_link_degree": P.max_future_link_degree(),
        "n_distinct_future_link_degrees": len(set(len(P.links_from(i)) for i in range(P.n))),
    }


def run_corpus():
    rows = []
    for i in range(12):
        P, _ = sprinkle_11(GLOBAL_SEED + 100 + i, 60, 60)
        P.name = "M2_sprinkle"
        rows.append(corpus_features(P))
    for i in range(12):
        P, _ = sprinkle_21(GLOBAL_SEED + 200 + i, 60, 60)
        P.name = "M3_sprinkle"
        rows.append(corpus_features(P))
    for i in range(6):
        P, _ = ca_strip(7, 8 + i % 3)
        P.name = "CA1D_strip"
        rows.append(corpus_features(P))
    for i in range(12):
        P, _ = random_graph_order(GLOBAL_SEED + 300 + i, 60, 0.03)
        P.name = "RGO_p0.03"
        rows.append(corpus_features(P))
    for i in range(6):
        P, _ = kr_layered(GLOBAL_SEED + 400 + i, 60, 0.5)
        P.name = "KR_layered"
        rows.append(corpus_features(P))
    return rows


TRUTH = {
    "M2_sprinkle": "geometric-2D",
    "M3_sprinkle": "geometric-3D",
    "CA1D_strip": "geometric-2D",
    "RGO_p0.03": "non-geometric",
    "KR_layered": "non-geometric",
}


def classify(row, thr):
    if row["mm_dhat"] == 2 and row["height"] >= thr["h_min_d2"] and row["width"] >= thr["w_min_d2"]:
        return "geometric-2D"
    if row["mm_dhat"] == 3 and row["height"] >= thr["h_min_d3"] and row["width"] >= thr["w_min_d3"]:
        return "geometric-3D"
    return "non-geometric"


# ----------------------------------------------------------------------------------
def main():
    print("=== emergent_geometry_lab: exact intrinsic-geometry experiments on finite causets ===")
    print("global seed:", GLOBAL_SEED)

    print("\n--- MM order-fraction table (exact rationals; f0(d)=Gamma(d+1)Gamma(d/2)/(4Gamma(3d/2))) ---")
    for d in range(1, 9):
        print(f"  f0({d}) = {F0_TABLE[d]}  (~{float(F0_TABLE[d]):.6f})  [float for display only]")

    print("\n--- E2: cut-lattice geometry (T1 instance verification) ---")
    Pm, _ = message_system()
    print("  MSG system:", check_cut_lattice_geometry(Pm))
    Ps, _ = sprinkle_11(GLOBAL_SEED + 11, 10, 30)
    print("  M2 sprinkle n=10:", check_cut_lattice_geometry(Ps))
    print("  state-space volume law rows (k, V(chain_k), V(P1 du P2), V1*V1, V(P1 os P2), 2*V1-1):")
    for row in state_space_volume_law():
        print("   ", row)

    print("\n--- E2b: observer chains (chain-relative clocks), CA strip T=7,W=9 ---")
    print(" ", observer_experiment_strip(7, 9))

    print("\n--- E3: single-event defect localization from interval-count anomalies ---")
    print(" ", defect_localization(8, 9, (4, 4)))
    print(" ", defect_localization(8, 9, (3, 6)))

    print("\n--- E4: interval-volume growth certificates (exact Fraction interpolation) ---")
    v1 = []
    for T in range(1, 11):
        P, pts = cone_11(T)
        apex = next(i for i, p in enumerate(pts) if p == (0, 0))
        far = next(i for i, p in enumerate(pts) if p == (T, 0))
        v1.append(bin(P.interval_mask(apex, far)).count("1") + 2)
    print("  1+1 cone |I(T)| (closed), T=1..10:", v1)
    ev = [v1[i] for i in range(1, 10, 2)]  # values at T = 2,4,6,8,10
    ce, pe = exact_poly_fit([2, 4, 6], ev[:3], 2)
    print("  even-T quadratic fit through (T=2,4,6):", [str(c) for c in ce],
          "| predictions at T=8,10 exact?", [pe(8) == Fraction(ev[3]), pe(10) == Fraction(ev[4])])
    od = [v1[i] for i in range(0, 9, 2)]  # values at T = 1,3,5,7,9
    co, po = exact_poly_fit([1, 3, 5], od[:3], 2)
    print("  odd-T quadratic fit through (T=1,3,5):", [str(c) for c in co],
          "| predictions at T=7,9 exact?", [po(7) == Fraction(od[3]), po(9) == Fraction(od[4])])
    print("  leading coefficients (even-T, odd-T):", str(ce[2]), str(co[2]),
          "=> exact d=2 certificate: V(T) = (1/2)T^2 + T + {1 if T even, 1/2 if T odd}")
    v2 = []
    for T in range(1, 8):
        P, pts = cone_21(T)
        apex = next(i for i, p in enumerate(pts) if p == (0, 0, 0))
        far = next(i for i, p in enumerate(pts) if p == (T, 0, 0))
        v2.append(bin(P.interval_mask(apex, far)).count("1") + 2)
    print("  2+1 cone |I(T)| (closed), T=1..7:", v2)
    c3, p3 = exact_poly_fit([1, 2, 3, 4], v2[:4], 3)
    print("  cubic fit through T=1..4 (exact):", [str(c) for c in c3])
    print("  cubic residuals T=5..7 (T, actual, cubic_pred, match):",
          [(T, v2[T - 1], str(p3(T)), p3(T) == Fraction(v2[T - 1])) for T in (5, 6, 7)])

    print("\n--- E5: blinded generator/inference corpus (n=60, caps declared) ---")
    rows = run_corpus()
    m2h = [r["height"] for r in rows if r["class_marker"] == "M2_sprinkle"][:6]
    m3h = [r["height"] for r in rows if r["class_marker"] == "M3_sprinkle"][:6]
    m2w = [r["width"] for r in rows if r["class_marker"] == "M2_sprinkle"][:6]
    m3w = [r["width"] for r in rows if r["class_marker"] == "M3_sprinkle"][:6]
    thr = {"h_min_d2": min(m2h) - 1, "h_min_d3": min(m3h) - 1,
           "w_min_d2": min(m2w) - 2, "w_min_d3": min(m3w) - 2}
    print("  calibrated thresholds (from first 6 M2/M3 only):", thr)
    train_idx = set(range(0, 6)) | set(range(12, 18))
    test_rows = [r for i, r in enumerate(rows) if i not in train_idx]
    for r in rows:
        print("  ", r)
    from collections import Counter
    cm = Counter()
    cm_mm_only = Counter()
    for r in test_rows:
        cm[(TRUTH[r["class_marker"]], classify(r, thr))] += 1
        mm_pred = "geometric-2D" if r["mm_dhat"] == 2 else ("geometric-3D" if r["mm_dhat"] == 3 else "non-geometric")
        cm_mm_only[(TRUTH[r["class_marker"]], mm_pred)] += 1
    print("  confusion on held-out instances, full rule (truth -> pred: count):")
    for k in sorted(cm):
        print("   ", k, cm[k])
    print("  confusion on held-out instances, MM order-fraction ALONE:")
    for k in sorted(cm_mm_only):
        print("   ", k, cm_mm_only[k])
    acc = sum(v for (t, p), v in cm.items() if t == p) / max(1, sum(cm.values()))
    acc_mm = sum(v for (t, p), v in cm_mm_only.items() if t == p) / max(1, sum(cm_mm_only.values()))
    print(f"  held-out accuracy: full rule {acc:.3f}, MM-only {acc_mm:.3f} [float for display]")

    print("\n--- E6: DM order-dimension certificates ---")
    ok2 = 0
    tot2 = 0
    for i in range(12):
        P2, pts2 = sprinkle_11(GLOBAL_SEED + 100 + i, 60, 60)
        tot2 += 1
        ok2 += 1 if null_realizer_11(P2, pts2) else 0
    for i in range(3):
        P2, pts2 = ca_strip(7, 8 + i)
        tot2 += 1
        ok2 += 1 if null_realizer_11(P2, [(t, i2) for (t, i2) in pts2]) else 0
    print(f"  1+1 causets (12 M2 sprinkles n=60 + 3 CA strips): null-coordinate 2-realizer certified on {ok2}/{tot2}")
    for (nm, gen) in [
        ("M3 sprinkle n=10", lambda: sprinkle_21(GLOBAL_SEED + 63, 10, 30)),
        ("M3 sprinkle n=12", lambda: sprinkle_21(GLOBAL_SEED + 64, 12, 30)),
        ("M3 sprinkle n=14", lambda: sprinkle_21(GLOBAL_SEED + 67, 14, 30)),
        ("RGO n=10 p=0.10", lambda: random_graph_order(GLOBAL_SEED + 65, 10, 0.10)),
        ("RGO n=12 p=0.10", lambda: random_graph_order(GLOBAL_SEED + 68, 12, 0.10)),
        ("KR n=12", lambda: kr_layered(GLOBAL_SEED + 66, 12, 0.5)),
        ("KR n=14", lambda: kr_layered(GLOBAL_SEED + 69, 14, 0.5)),
    ]:
        P, pts = gen()
        print(f"  {nm}: {dm_dimension_bounded_search(P)}")

    print("\n--- E7: causal-overlap (BK) spacelike distance: sprinkle vs deterministic transfer ---")
    res, viol, ncmp = bk_transfer_test_sprinkle()
    print("  M2 sprinkle same-t pairs (t, true_d, tau_c, O_exact, d_est [float]):")
    for r in res[:8]:
        print("   ", (r[0], r[1], r[2], r[3], round(r[4], 2)))
    print(f"  rank violations of BK score vs true distance: {viol}/{ncmp} pair comparisons")
    rows2, viol2 = bk_transfer_test_strip()
    print("  CA strip same-depth pairs (true_d, tau_c, O_exact, d_est [float]):")
    for r in rows2:
        print("   ", (r[0], r[1], r[2], round(r[3], 3)))
    print(f"  monotonicity violations on strip: {viol2} over {len(rows2)} choose 2 pairs")

    print("\nDONE")


if __name__ == "__main__":
    main()
```

## Appendix B — Verbatim run output (SHA-256 `c62ef6738e80f455b60df4ec9378f064c3239a5febd00e00da1073a53d77e5d8`; Python 3.12.3, exit 0, 127 lines)

```
=== emergent_geometry_lab: exact intrinsic-geometry experiments on finite causets ===
global seed: 20260704

--- MM order-fraction table (exact rationals; f0(d)=Gamma(d+1)Gamma(d/2)/(4Gamma(3d/2))) ---
  f0(1) = 1/2  (~0.500000)  [float for display only]
  f0(2) = 1/4  (~0.250000)  [float for display only]
  f0(3) = 4/35  (~0.114286)  [float for display only]
  f0(4) = 1/20  (~0.050000)  [float for display only]
  f0(5) = 64/3003  (~0.021312)  [float for display only]
  f0(6) = 1/112  (~0.008929)  [float for display only]
  f0(7) = 512/138567  (~0.003695)  [float for display only]
  f0(8) = 1/660  (~0.001515)  [float for display only]

--- E2: cut-lattice geometry (T1 instance verification) ---
  MSG system: {'n_events': 8, 'n_ideals(state-space volume)': 27, 'l1_allpairs_violations': 0, 'median_checks': 2925, 'median_violations': 0, 'join_irreducible_ideals(=events if Birkhoff)': 8}
  M2 sprinkle n=10: {'n_events': 10, 'n_ideals(state-space volume)': 108, 'l1_allpairs_violations': 0, 'median_checks': 4000, 'median_violations': 0, 'join_irreducible_ideals(=events if Birkhoff)': 10}
  state-space volume law rows (k, V(chain_k), V(P1 du P2), V1*V1, V(P1 os P2), 2*V1-1):
    (3, 4, 16, 16, 7, 7)
    (4, 5, 25, 25, 9, 9)

--- E2b: observer chains (chain-relative clocks), CA strip T=7,W=9 ---
  {'O1,O2_are_chains': (True, True), 'monotonicity_violations(O1,O2)': (0, 0), 'events_with_disagreeing_coords': '52/72', 'sample_coords(O1,O2)': {'(t=0,i=0)': (1, 0), '(t=0,i=1)': (0, 0), '(t=0,i=2)': (0, 0), '(t=0,i=3)': (0, 0), '(t=0,i=4)': (0, 0), '(t=0,i=5)': (0, 0), '(t=0,i=6)': (0, 0), '(t=0,i=7)': (0, 0), '(t=0,i=8)': (0, 1), '(t=1,i=0)': (2, 0)}}

--- E3: single-event defect localization from interval-count anomalies ---
  {'hole': (4, 4), 'pairs_checked': 1776, 'affected_pairs': 576, 'localization_region': [(4, 4)], 'region_size': 1, 'hole_in_region': True, 'min_affected_open_interval_size': 1}
  {'hole': (3, 6), 'pairs_checked': 1781, 'affected_pairs': 406, 'localization_region': [(3, 6)], 'region_size': 1, 'hole_in_region': True, 'min_affected_open_interval_size': 1}

--- E4: interval-volume growth certificates (exact Fraction interpolation) ---
  1+1 cone |I(T)| (closed), T=1..10: [2, 5, 8, 13, 18, 25, 32, 41, 50, 61]
  even-T quadratic fit through (T=2,4,6): ['1', '1', '1/2'] | predictions at T=8,10 exact? [True, True]
  odd-T quadratic fit through (T=1,3,5): ['1/2', '1', '1/2'] | predictions at T=7,9 exact? [True, True]
  leading coefficients (even-T, odd-T): 1/2 1/2 => exact d=2 certificate: V(T) = (1/2)T^2 + T + {1 if T even, 1/2 if T odd}
  2+1 cone |I(T)| (closed), T=1..7: [2, 7, 12, 25, 38, 67, 96]
  cubic fit through T=1..4 (exact): ['-11', '59/3', '-8', '4/3']
  cubic residuals T=5..7 (T, actual, cubic_pred, match): [(5, 38, '54', False), (6, 67, '107', False), (7, 96, '192', False)]

--- E5: blinded generator/inference corpus (n=60, caps declared) ---
  calibrated thresholds (from first 6 M2/M3 only): {'h_min_d2': 11, 'h_min_d3': 5, 'w_min_d2': 7, 'w_min_d3': 21}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '923/1770', 'mm_dhat': 2, 'height': 15, 'width': 10, 'max_interval': 36, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '1/2', 'mm_dhat': 2, 'height': 14, 'width': 11, 'max_interval': 56, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '1039/1770', 'mm_dhat': 2, 'height': 16, 'width': 9, 'max_interval': 43, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '442/885', 'mm_dhat': 2, 'height': 15, 'width': 13, 'max_interval': 49, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '979/1770', 'mm_dhat': 2, 'height': 13, 'width': 10, 'max_interval': 50, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '829/1770', 'mm_dhat': 2, 'height': 12, 'width': 12, 'max_interval': 43, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '469/885', 'mm_dhat': 2, 'height': 15, 'width': 12, 'max_interval': 58, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '478/885', 'mm_dhat': 2, 'height': 16, 'width': 10, 'max_interval': 54, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '141/295', 'mm_dhat': 2, 'height': 14, 'width': 13, 'max_interval': 45, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '161/295', 'mm_dhat': 2, 'height': 17, 'width': 11, 'max_interval': 51, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '323/590', 'mm_dhat': 2, 'height': 14, 'width': 11, 'max_interval': 47, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 7}
   {'class_marker': 'M2_sprinkle', 'n': 60, 'comparable_fraction': '943/1770', 'mm_dhat': 2, 'height': 13, 'width': 11, 'max_interval': 46, 'max_future_link_degree': 7, 'n_distinct_future_link_degrees': 8}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '171/590', 'mm_dhat': 3, 'height': 8, 'width': 26, 'max_interval': 28, 'max_future_link_degree': 11, 'n_distinct_future_link_degrees': 12}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '193/885', 'mm_dhat': 3, 'height': 6, 'width': 26, 'max_interval': 17, 'max_future_link_degree': 12, 'n_distinct_future_link_degrees': 11}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '371/1770', 'mm_dhat': 3, 'height': 6, 'width': 27, 'max_interval': 19, 'max_future_link_degree': 12, 'n_distinct_future_link_degrees': 11}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '54/295', 'mm_dhat': 3, 'height': 6, 'width': 29, 'max_interval': 18, 'max_future_link_degree': 13, 'n_distinct_future_link_degrees': 13}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '37/177', 'mm_dhat': 3, 'height': 7, 'width': 28, 'max_interval': 14, 'max_future_link_degree': 12, 'n_distinct_future_link_degrees': 12}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '521/1770', 'mm_dhat': 3, 'height': 8, 'width': 23, 'max_interval': 35, 'max_future_link_degree': 10, 'n_distinct_future_link_degrees': 11}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '391/1770', 'mm_dhat': 3, 'height': 6, 'width': 30, 'max_interval': 23, 'max_future_link_degree': 10, 'n_distinct_future_link_degrees': 11}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '214/885', 'mm_dhat': 3, 'height': 6, 'width': 26, 'max_interval': 22, 'max_future_link_degree': 13, 'n_distinct_future_link_degrees': 13}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '268/885', 'mm_dhat': 3, 'height': 9, 'width': 22, 'max_interval': 26, 'max_future_link_degree': 10, 'n_distinct_future_link_degrees': 11}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '47/354', 'mm_dhat': 4, 'height': 5, 'width': 32, 'max_interval': 8, 'max_future_link_degree': 10, 'n_distinct_future_link_degrees': 10}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '26/177', 'mm_dhat': 4, 'height': 5, 'width': 29, 'max_interval': 14, 'max_future_link_degree': 9, 'n_distinct_future_link_degrees': 9}
   {'class_marker': 'M3_sprinkle', 'n': 60, 'comparable_fraction': '68/295', 'mm_dhat': 3, 'height': 6, 'width': 26, 'max_interval': 18, 'max_future_link_degree': 13, 'n_distinct_future_link_degrees': 12}
   {'class_marker': 'CA1D_strip', 'n': 64, 'comparable_fraction': '41/72', 'mm_dhat': 2, 'height': 8, 'width': 8, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'CA1D_strip', 'n': 72, 'comparable_fraction': '112/213', 'mm_dhat': 2, 'height': 8, 'width': 9, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'CA1D_strip', 'n': 80, 'comparable_fraction': '77/158', 'mm_dhat': 2, 'height': 8, 'width': 10, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'CA1D_strip', 'n': 64, 'comparable_fraction': '41/72', 'mm_dhat': 2, 'height': 8, 'width': 8, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'CA1D_strip', 'n': 72, 'comparable_fraction': '112/213', 'mm_dhat': 2, 'height': 8, 'width': 9, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'CA1D_strip', 'n': 80, 'comparable_fraction': '77/158', 'mm_dhat': 2, 'height': 8, 'width': 10, 'max_interval': 30, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 3}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '47/885', 'mm_dhat': 5, 'height': 5, 'width': 34, 'max_interval': 3, 'max_future_link_degree': 4, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '89/1770', 'mm_dhat': 5, 'height': 4, 'width': 34, 'max_interval': 2, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '29/590', 'mm_dhat': 5, 'height': 4, 'width': 33, 'max_interval': 2, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '28/885', 'mm_dhat': 5, 'height': 4, 'width': 38, 'max_interval': 2, 'max_future_link_degree': 4, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '43/885', 'mm_dhat': 5, 'height': 5, 'width': 35, 'max_interval': 3, 'max_future_link_degree': 4, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '23/590', 'mm_dhat': 5, 'height': 4, 'width': 34, 'max_interval': 3, 'max_future_link_degree': 4, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '7/177', 'mm_dhat': 5, 'height': 4, 'width': 32, 'max_interval': 2, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '37/590', 'mm_dhat': 5, 'height': 6, 'width': 36, 'max_interval': 5, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '12/295', 'mm_dhat': 5, 'height': 4, 'width': 35, 'max_interval': 3, 'max_future_link_degree': 3, 'n_distinct_future_link_degrees': 4}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '19/295', 'mm_dhat': 5, 'height': 5, 'width': 32, 'max_interval': 6, 'max_future_link_degree': 4, 'n_distinct_future_link_degrees': 5}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '119/1770', 'mm_dhat': 5, 'height': 7, 'width': 30, 'max_interval': 5, 'max_future_link_degree': 5, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'RGO_p0.03', 'n': 60, 'comparable_fraction': '23/590', 'mm_dhat': 5, 'height': 5, 'width': 37, 'max_interval': 3, 'max_future_link_degree': 6, 'n_distinct_future_link_degrees': 6}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '233/590', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 15, 'max_future_link_degree': 23, 'n_distinct_future_link_degrees': 18}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '341/885', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 14, 'max_future_link_degree': 21, 'n_distinct_future_link_degrees': 17}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '68/177', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 15, 'max_future_link_degree': 23, 'n_distinct_future_link_degrees': 17}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '343/885', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 15, 'max_future_link_degree': 22, 'n_distinct_future_link_degrees': 16}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '344/885', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 15, 'max_future_link_degree': 21, 'n_distinct_future_link_degrees': 15}
   {'class_marker': 'KR_layered', 'n': 60, 'comparable_fraction': '671/1770', 'mm_dhat': 2, 'height': 3, 'width': 30, 'max_interval': 16, 'max_future_link_degree': 24, 'n_distinct_future_link_degrees': 15}
  confusion on held-out instances, full rule (truth -> pred: count):
    ('geometric-2D', 'geometric-2D') 6
    ('geometric-2D', 'non-geometric') 6
    ('geometric-3D', 'geometric-3D') 4
    ('geometric-3D', 'non-geometric') 2
    ('non-geometric', 'non-geometric') 18
  confusion on held-out instances, MM order-fraction ALONE:
    ('geometric-2D', 'geometric-2D') 12
    ('geometric-3D', 'geometric-3D') 4
    ('geometric-3D', 'non-geometric') 2
    ('non-geometric', 'geometric-2D') 6
    ('non-geometric', 'non-geometric') 12
  held-out accuracy: full rule 0.778, MM-only 0.778 [float for display]

--- E6: DM order-dimension certificates ---
  1+1 causets (12 M2 sprinkles n=60 + 3 CA strips): null-coordinate 2-realizer certified on 15/15
  M3 sprinkle n=10: {'cert': 3, 'certified': True}
  M3 sprinkle n=12: {'cert': None, 'certified': False, 'note': 'no realizer of size <= 3 found within caps (tries=300, restarts=40)'}
  M3 sprinkle n=14: {'cert': None, 'certified': False, 'note': 'no realizer of size <= 3 found within caps (tries=300, restarts=40)'}
  RGO n=10 p=0.10: {'cert': 3, 'certified': True}
  RGO n=12 p=0.10: {'cert': None, 'certified': False, 'note': 'no realizer of size <= 3 found within caps (tries=300, restarts=40)'}
  KR n=12: {'cert': None, 'certified': False, 'note': 'no realizer of size <= 3 found within caps (tries=300, restarts=40)'}
  KR n=14: {'cert': None, 'certified': False, 'note': 'no realizer of size <= 3 found within caps (tries=300, restarts=40)'}

--- E7: causal-overlap (BK) spacelike distance: sprinkle vs deterministic transfer ---
  M2 sprinkle same-t pairs (t, true_d, tau_c, O_exact, d_est [float]):
    (28, 35, 2, '1/4', 3.0)
    (33, 38, 3, '2/5', 2.85)
    (43, 10, 4, '5/8', 1.9)
    (46, 11, 7, '11/17', 3.07)
  rank violations of BK score vs true distance: 3/6 pair comparisons
  CA strip same-depth pairs (true_d, tau_c, O_exact, d_est [float]):
    (2, 5, '17/23', 1.517)
    (4, 5, '6/11', 3.077)
    (2, 5, '17/23', 1.517)
    (6, 5, '7/19', 5.203)
    (4, 4, '7/15', 3.123)
    (3, 5, '2/3', 2.041)
  monotonicity violations on strip: 0 over 6 choose 2 pairs

DONE
```

---

*Provenance note: experiments were executed in an isolated scratch directory (`/tmp/eglab/`) outside the repository; no repository files other than this memo were created or modified. The script above is the exact bytes executed (hash matches). Float usage is confined to the labeled `[float]` display/calibration steps; every certificate (realizers, exact fits, interval counts, localizations, monotonicity checks) is integer/`Fraction`-verified. Bounded-search absences in E6 are cap-relative and are not impossibility claims (L6).*
