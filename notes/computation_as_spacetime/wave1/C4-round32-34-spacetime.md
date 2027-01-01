# C4 — Round-32/34 from the complete-causal-fabric perspective

## 1. Orientation

**Governing question (DIRECTION.md; COMPUTATION_AS_SPACETIME_PROGRAM.md).**
What must a causal fabric possess for coherent, extended, generative
computation; conversely, given local computational relationships, which global
compatibility structures are admissible and which features are mathematically
inevitable? The operator's correction is load-bearing: the primary object is
the *complete causal fabric*, not a succession of instantaneous configurations.
There is no primitive global clock, present, or externally evolving state.
Events remain in the fabric even when no observer can access them. Time is
intrinsic to causal/compatibility relations; computation is an extended
relational structure, "a globally compatible arrangement of local constraints."

**Alternatives being tested.** (i) The Round-32/34 corpus's own reading:
residuals `q ∈ Q` are global machine states and `step_Q(q,a)` is state
succession. (ii) The operator's reading developed here: `q` labels a *global
compatibility class / chart*; local states are local computational roles;
`E_q` is the set of local-role tuples globally compatible in chart `q`; the
step and guard tables express local-to-global coherence, not a clock. (iii) A
representation-only reading in which the "correlation premium" is an artifact
of state accounting. The report tests (ii) against the certified data and
separates invariant content from presentational choices.

**Progress / boundary / failure.** Progress is a sharp identification of a
global compatibility invariant, its resource cost, and a general question that
transfers beyond this finite witness. Boundary is a precise statement of what
changes under re-factorization, recoding, or metric choice. Failure would be
installing the desired spacetime/geometry conclusion into definitions, or
mistaking theorem/witness counts for conceptual progress.

## 2. Certified data inspected (exact)

From `notes/round26_round32_counterexample_errata.md`,
`experiments/round26_round32/counterexample.py`,
`experiments/round26_round32/data/counterexample_certificate.json`,
`notes/round26_round32_round33_report.md`,
`experiments/round26_round32/round33/data/projection_certificate.json`,
`notes/round26_round32_round33_round34_manuscript.md`, and
`experiments/round26_round32/round33/round34/data/synthesis_certificate.json`:

- **Spec (Round 32).** `k=2` components, `R=7` residuals, `A=7` actions, `q0=0`,
  every action shared by `{0,1}`. Masks `[126,62,62,94,94,30,31]`; outputs
  `[(1,1),(0,1),(0,1),(1,0),(1,0),(0,0),(0,0)]`; deterministic `step` and
  realizing `(3,3)` network with `rho = [[0,3,4],[2,5,5],[1,5,6]]`.
  Local supports: component 0 `{0,3,4}, {2,5}, {1,5,6}`; component 1
  `{0,1,2}, {3,5}, {4,5,6}`. All 9 local-state pairs reachable.
- **Counterexample content.** Marginal minima `(3,3)`; 2 options per component
  (4 option pairs); `gc_pairs=0` at marginal minima, yet `joint_feasible=true`
  with the `(3,3)` network; `order_ok=false`, `factorization_ok=false`;
  9 compatible, 9 reachable, 0 unreachable compatible pairs. The reachable
  pair `(2,2)` has marginal support intersection `{5,6}` while its realized
  residual is uniquely `6` (`rho[2][2]=6`). Retracted: minimal-profile
  factorization necessity / "existential marginal-minimum all-pair GC
  equivalent to joint realizability." Retained: Round-31 GC *sufficiency* and
  the Round-30 full-support decision procedure.
- **Fiber semantics (Round 33).** `E_q = {(s,t): rho(s,t)=q}`. Only `q=5` is
  non-box: `E_5={(1,1),(1,2),(2,1)}`; its box closure adds `(2,2)`; `loss=1`,
  minimal star size 2, corner edges `(1,2),(2,1)` with missing corner `(2,2)`.
  `q=5` level-1 closure size 4 (not decomposable), level-2 closure size 3
  (exact). For `k=2`, lossless iff no such corner. Parity family: `loss
  2^{k-1}` at every projection level `r<k`, exact only at `r=k`.
- **Correlation premium (Round 34).** Within finite two-component
  all-shared-action functional realizations: unrestricted feasibility iff
  `b1≥3 and b2≥3` (min peak 3, min total 6); *lossless* feasibility iff
  `(b1≥6 and b2≥3) or (b1≥3 and b2≥6)` (min peak 6, min total 9); witnesses
  at `(6,3)` and `(3,6)`, zero loss; exhaustive zero filtered layouts over
  all profiles in `{3,4,5}²` (including 106,276 layouts at `(5,5)`), hence no
  lossless realization with both budgets ≤5. Premium: +3 peak states, +3 total
  states; +1 state bit (4→5), +21 table entries (42→63), +84 table bits
  (84→168); declared synchronization and internal-channel bits 0 (time remains
  endogenous local action order; no primitive clock).

## 3. Reinterpretation: state succession vs global compatibility

**Charts and roles, not states and clock.** Replace the reading "at time `t` the
global machine is in residual `q`" by: the residual set `Q` is a cover of
*global compatibility classes*; each component's local state set `S_i` is a
family of *local computational roles*; a local support `X_s ⊆ Q` is the set of
classes in which role `s` can participate. The realizing structure is the
incidence relation

`E ⊆ Q × S_1 × … × S_k`, with fiber `E_q = {s : (q,s) ∈ E}`.

`E` is the global compatibility structure. What the corpus calls a
"realization" is an incidence structure plus local tables. The residual labels
`q` are chart labels; the step table is a *coherence datum* saying how local
role changes induced by action `a` transport compatible tuples between charts:
if `(s,t) ∈ E_q` and action `a` is locally enabled at `(s,t)`, then
`(s·a, t·a) ∈ E_{step(q,a)}`. Likewise the readiness equation
`mask_a(q) = ready(X_s,a) ∧ ready(Y_t,a)` is a local-to-global gluing
condition on guards. Nothing here requires a global present: the complete
fabric contains every chart `q`, every compatible tuple in every `E_q`, and
every coherence edge. An embedded observer may see only one chart or one
reachable path; that does not delete the rest of `E` or `Q`.

**What the Round-32 witness says in this language.** Level-1 marginal
compatibility is computed by projecting `E_q` onto each component: role `s` is
locally compatible with `q` iff `s ∈ X_s`. The natural level-1 closure is
`J_1(E_q) = ∏_i π_i(E_q)` (in operational terms, `box(E_q)`), i.e. the set of
tuples whose every component locally occurs in chart `q`. For `q=5`:

`E_5 = {(1,1),(1,2),(2,1)} ⊊ J_1(E_5) = {(1,1),(1,2),(2,1),(2,2)}`.

The defect `J_1(E_5) \ E_5 = {(2,2)}` is a genuine *local-to-global
obstruction*: local marginal compatibility says `(2,2)` could be in chart `5`,
but global compatibility restricts it to chart `6`. At the level of supports,
`(2,2)` sees intersection `{5,6}`; at the level of the actual fabric it has a
unique chart `6`. Thus:

1. **Global compatibility is finer than marginal support intersection.**
   "Projection-then-intersection" over-approximates the real relation. This is
   the precise content of the `order_ok=false, factorization_ok=false` verdict.
2. **The Round-32 "counterexample" is a positive witness for the operator's
   view.** The claimed failure of marginal-minimum all-pair GC is not a defect
   of the fabric; it shows that asking local marginals to be jointly consistent
   (a pairwise/level-1 condition) is the wrong criterion. A globally consistent
   fabric can exist while its level-1 marginal closure would manufacture a
   guard contradiction (action 0 enabled at residual 6, disabled at 5; both
   supports ready via 6). The irreducible correlation `E_5` selects `(2,2)→6`
   and thereby *resolves* the marginal contradiction. In sheaf-theoretic terms,
   the local marginal data do not glue; the actual global sections are a
   strict subset of the would-be glued sections.
3. **The Round-34 premium is the price of trivializing gluing.** Losslessness
   `E_q = J_1(E_q)` for all `q` says every chart's global compatibility set is
   a Cartesian product—global compatibility is completely determined by local
   marginals, i.e. the incidence structure is "separated" across components.
   The Round-34 theorem says this separation cannot be achieved at the
   minimal local resources (3,3): one component must grow to 6 states, at cost
   +3 peak and +3 total states. The premium is thus an operational measure of
   how much local structure must be added to eliminate an irreducible global
   compatibility correlation. It is not a temporal or dynamical cost; the
   action/transition structure is held fixed and the cost is in the static
   incidence relation's separability.

**Sheaf/contextuality reading, with a caveat.** The local sections over charts
and the failure of level-1 gluing are structurally the same local-to-global
pattern as Abramsky–Brandenburger's measurement-cover formalism: sections on
contexts, compatibility on overlaps, and obstruction to gluing. But the
Round-32 obstruction is *not* their strong contextuality (which is emptiness of
the set of global sections in the support). Here `E` is nonempty; a global
section relation exists. What fails is *level-1 reconstructibility* of the
section set: `E_q` is not recoverable as the join of its one-component
marginals. This is exactly Fagin's join-dependency/4NF condition restricted to
a fixed chart. The witness therefore sits between two classical extremes:
global sections exist, but the family of global sections is non-separable
across the declared component factorization.

## 4. Representation-dependent vs invariant

**Representation-dependent (do not elevate to claims about the fabric).**

- *The sequential presentation itself.* Reading `q` as "the state now" and
  `step` as time evolution is a chart/linearization of the incidence structure.
  The complete-fabric object is `E` plus coherence edges; a trajectory is one
  observer-accessible path. The step table's deterministic form is a modeling
  choice; other linearizations/retimings of the same coherence structure are
  admissible.
- *Factorization and arity.* Box-ness and loss are relative to the declared
  decomposition into `k` components and to the projection level `r`. Merging
  components reduces `k` and can make any relation a box; splitting creates
  new possible correlations. The parity family shows level dependence sharply:
  non-decomposable at every `r<k`, decomposable at `r=k`. The "level-1
  lossless" predicate is therefore a property of a relation *together with* a
  factorization, not an intrinsic property of `E`.
- *State/role labels and local bijections.* Renaming roles permutes supports
  and fibers while preserving loss counts, closure sizes, and box-ness
  (Round-33 checked two permutations; bijection gives the general
  set-theoretic statement). The canonical numbering, particular witness tables,
  and the choice of which component is expanded (`(6,3)` vs `(3,6)`) are
  presentation choices.
- *Resource metric.* The magnitude of the premium is metric-dependent: +3
  states, +1 state bit, +21 table entries, +84 table bits, all for the same
  structural change. The *nonzeroness* of the gap for the declared class is
  robust; its scalar size is not a coordinate-free quantity.
- *Scope clauses.* All-shared-action participants, functional refinement
  (`rho` single-valued), deterministic local tables, finite profiles, and
  the "lossless = exact box" criterion are declared realization-class choices.
  Outside them the exact premium theorem is not claimed (private-action specs
  were excluded in Round 34; the `(7,7)` replicated witness is non-minimal).
- *Reachability vs compatibility.* In this witness all 9 local pairs are
  reachable, so the non-boxness is not an artefact of unreachable local pairs.
  In general, reachability is an extra global constraint and must be stated
  separately from support compatibility.

**Invariant within the declared realization class.**

- *Isomorphism type of the incidence relation* `E ⊆ Q × S_1 × S_2` up to local
  relabeling and component permutation. This is the structural object.
- *The corner obstruction at `q=5`:* `E_5` has edges `(1,2)` and `(2,1)` but
  not `(2,2)`; `loss_count=1`, worst-fiber loss 1, minimal star size 2. Under
  local permutations these relations are carried isomorphically; loss counts
  and closure sizes are preserved.
- *Non-separability at minimal resources:* no realization with both local
  budgets ≤5 is lossless (exhaustive filtered zero over `{3,4,5}²`), and every
  `(3,3)` realization has positive loss; the componentwise minimal lossless
  budgets are exactly `{(6,3),(3,6)}`. This is a property of the spec within
  the operational lossless class, not of one selected witness.
- *The strict marginal gap:* existence of a global realization at marginal
  minima does not imply an all-pair-GC minimal-family pair; pairwise support
  intersections can strictly contain the realized conditioned residual relation
  at a reachable local pair. Certified by `complete_separation` (Lean) and
  independent replay.
- *Gluing order (coordinate-relative but relabeling-invariant):* for `E_5`,
  `J_1 ≠ E_5` and `J_2 = E_5`; its level-1 defect is the single corner `(2,2)`.
  For `parity_k`, `J_r ≠ E` for `r<k` and `J_k = E`. The minimal `r` at which
  the relation equals its `r`-wise closure is invariant under local
  relabelings, though not under changing `k` or grouping coordinates.

## 5. General compatibility-geometry question, conjecture, counterexample

**General question (compatibility geometry of local computational
relationships).** Fix a collection of local role systems
`(S_i, out_i, {T_i^a}, ready_i)` and a cover `Q` of global compatibility
classes. Consider incidence relations `E ⊆ Q × ∏_i S_i` together with
coherence maps for actions (local transitions must carry compatible tuples to
compatible tuples) and guard agreement (`mask_a(q)` is locally determined).
Define the `r`-wise marginal closure `J_r(E_q)` as the tuples all of whose
`r`-coordinate projections occur in `E_q`, and the *gluing order*
`ord(E_q) = min{r : J_r(E_q) = E_q}`.

> **Question.** Which incidence relations `E` are realizable by given local
> computational data, and how do they vary under changes of chart cover,
> component factorization, recoding, and resource bounds? When is the global
> compatibility relation determined by its `r`-wise marginals (join/4NF
> recoverability), and when does it carry an irreducible joint correlation?
> What is the minimal local-resource expansion that converts a given `E` into
> one with `J_1(E_q)=E_q` for every `q` (a separated/lossless fabric)? More
> generally, what are the invariants and obstructions of the moduli space of
> globally compatible arrangements over fixed local computational
> relationships?

This is a compatibility-geometry question because `Q` indexes charts, `E_q`
are the local realizations (points/sections) of a global constraint, and the
`J_r` hierarchy measures the arity at which local data determine the global
object. It does not assume a clock, spatial lattice, metric, or fixed
topology; `k` and the component decomposition are part of the question's data.

**Certified counterexample (already established, reinterpreted).** The
Round-32 spec is a concrete `k=2` counterexample to the claim that
marginal-local feasibility plus all-pair GC at the marginal minima is
necessary for joint realizability. Its invariant core is the corner
`E_5={(1,1),(1,2),(2,1)}` with missing `(2,2)` and unique chart assignment
`(2,2)→6`; its operational consequence is `gc_pairs=0` yet a verified `(3,3)`
realization. Read as compatibility geometry: *local compatibility does not
determine global compatibility; the global relation can use a joint
correlation to avoid a contradiction that local marginals alone would
generate.*

**Concrete conjecture.**

> **Separability-premium conjecture (sharp form for the certified spec,
> general form open).** Let a finite all-shared-action operational spec have a
> minimal unrestricted realization at profile `n*`. If every realization at
> `n*` has some non-product fiber `E_q ≠ J_1(E_q)`, then every lossless
> realization has strictly larger local resources than `n*`; for the certified
> Round-32 spec the exact minimum is `(6,3)`/`(3,6)` against `(3,3)`, a
> premium of 3 states in peak and in total. Conjecture: the lossless premium
> is bounded below by the minimal local split needed to remove every displayed
> corner obstruction, and is invariant (in the sense of being nonzero for the
> same spec) under chart relabeling, local role permutations, and component
> permutation, though its scalar value depends on the declared factorization
> and state metric.

**Concrete open sub-conjecture (falsifiable).** The Round-34 exclusion uses
the three necessary lossless filters: initial support intersection `\{q0\}`,
every cross-support intersection size ≤1, and all-pair GC. The verified
premium is 3 on each side. It is open whether the premium can be bounded by a
function of the corner/cover complexity alone, or whether families exist where
the lossless premium grows without bound relative to the minimal unrestricted
peak. The existing unbounded loss families (diagonal `m²−m`, parity `2^{k−1}`)
do **not** establish this: their profiles are non-minimal for the underlying
spec (a lossless realization exists at `(1,1)` for the constant diagonal
spec), so they measure realization loss, not a minimal-resource premium. This
distinction should be preserved.

**Second concrete question (factorization invariance).** Is there a
factorization-independent version of `ord(E_q)` or of the box-cover number
(the minimum number of Cartesian-product boxes whose union is `E_q`, i.e. the
Boolean rank of the indicator tensor in the `k=2` case)? Local relabelings
preserve box-cover number and `ord`; changing the component decomposition
does not. Thus these are invariants of the *incidence structure together with
a declared factorization*, not of `E` alone. Whether a canonical minimum over
all admissible factorizations/topologies is a useful intrinsic invariant is
open (cf. charter §C and §E).

## 6. Primary literature checked

1. **Samson Abramsky and Adam Brandenburger, "The Sheaf-Theoretic Structure
   of Non-Locality and Contextuality," New Journal of Physics 13 (2011)
   113036; arXiv:1102.0264v7.** Read full arXiv PDF (`/pdf/1102.0264`,
   33 pp.). Definitions: sections over measurement contexts, measurement
   cover, presheaf of events, compatible family/no-signalling empirical model
   (§2.2–2.5, pp. 5–8). §3 p. 10, Proposition 3.1: existence of a global
   section implies a local non-contextual deterministic hidden-variable
   model. §6 p. 19: `S_e = {s ∈ E(X) : ∀C∈M, s|C ∈ supp(e_C)}`; model is
   *strongly contextual* if `S_e = ∅`; Proposition 6.1: GHZ models strongly
   contextual; Proposition 6.3 p. 20: strong contextuality iff maximal
   contextuality; Proposition 6.4: equivalently the support CSP has no
   solution. Theorem 8.1 pp. 23–24: for an empirical model `e` on a
   measurement cover `M`, (i) `e` has a realization by a factorizable
   hidden-variable model iff (ii) `e` has a global section.
   *Relation to this note:* supplies the exact local-sections/global-section
   and obstruction vocabulary. The Round-32/34 phenomenon is a different
   obstruction: global sections exist, but the section set `E_q` is not
   recoverable from level-1 projections. Do not label it strong contextuality.
2. **Ronald Fagin, "Multivalued Dependencies and a New Normal Form for
   Relational Databases," ACM Transactions on Database Systems 2(3):262–278,
   September 1977.** Read full PDF (`fagin.pdf`, 17 pp.). §2 p. 265 defines
   `X ↠ Y` in `R(X,Y,Z)`; Theorem 1 p. 266: `X ↠ Y` holds for `R(X,Y,Z)` iff
   `R` is the join of its projections `R_1(X,Y)` and `R_2(X,Z)`; Proposition
   2 (complementation); generalized `X ↠ Y_1 | … | Y_k` and multiway join at
   p. 266–267; Proposition 3 p. 271: `X ↠ Y` holds iff whenever `(x,y,z)` and
   `(x,y',z')` are tuples of `R`, then `(x,y',z)` and `(x,y,z')` are tuples
   (tuple-exchange/corner condition); §3 4NF and Theorem 3 nonloss
   decomposition p. 268.
   *Relation to this note:* for fixed chart `q`, level-1 losslessness of
   `E_q` is exactly the join dependency `[Q S_1, …, Q S_k]` (or MVD with
   fixed `Q`); the Round-33 k=2 corner theorem is the fixed-`q` restriction of
   Fagin's Proposition 3 tuple exchange; 4NF is the classical minimal
   redundancy/separability condition being paid for in the Round-34 premium.
3. **Lead only, not theorem-verified in this pass.** Protocol complexes in
   distributed computing (local views as vertices, compatible global states as
   simplices) were surfaced by search (Herlihy & Shavit 1999, *JACM*
   46(6); Herlihy–Rajsbaum–Tuttle GETCO 2000 overview) and the BRICS overview
   PDF was fetched, but the theorem-level primary treatment was not read
   within the timebox. Treat the protocol-complex analogy as a lead for future
   work, not as a cited result. Likewise the Boolean-rank/rectangle-cover and
   nonnegative-rank correspondences (Boolean rank = minimum separate 1-cover
   by rectangles) remain a search lead here; no primary theorem statement was
   verified in this pass.

## 7. Limits, unresolved questions, and next steps

- The report reinterprets certified finite data; it does not add a new
  exhaustive computation. All quantitative claims are quoted from the Round
  32/33/34 certificates and errata; no new numerical result is claimed.
- The operator's "global compatibility of local computational relationships"
  reading is a *re-description* of the same incidence/data structure, not yet
  an independent mathematical foundation. To make it a foundation, one should
  construct the incidence structure and coherence maps directly from local
  relationships *before* generating any synchronous/state-machine
  presentation (charter §F), and prove that the residual/step presentation is
  recoverable as one charting of it. That is not done here.
- The general compatibility-geometry question is posed, not solved. In
  particular: (a) is there a factorization-independent invariant (minimum over
  factorizations/topologies) refining `ord` and box-cover number? (b) Can the
  lossless premium be unbounded relative to minimal unrestricted peak for an
  infinite family? (c) Does the sheaf-cohomological obstruction (Abramsky–
  Mansfield–Soares Barbosa 2012, arXiv:1111.3620) refine the level-1 defect
  `J_1 \ E` here, or is the relevant object a different (join/4NF) obstruction
  theory? (d) Do the results extend beyond all-shared-action, functional,
  finite scopes (private actions, non-functional refinements, infinite
  fabrics)?
- Terminology guard: "correlation," "contextuality," "entanglement,"
  "geometry," and "dimension" in this note are operational/mathematical until
  additional axioms are supplied. No claim is made that the Round-32/34
  premium is physical curvature, quantum non-locality, or a spacetime
  dimension; the point is the structural pattern local-marginal vs global-
  compatibility, with resource cost, inside the complete-fabric program.
- The Round-32 witness is a refuted-claim artifact in the corpus; retain the
  historical record and do not overwrite the errata. This note is additive.

## 8. Source ledger (exact bibliographic/provenance)

- `DIRECTION.md`, `/home/erikg/causal-fabric/DIRECTION.md` (read in full).
- `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `/home/erikg/causal-fabric/COMPUTATION_AS_SPACETIME_PROGRAM.md` (read in full; §C, §E, §F, §H, §J used).
- Abramsky, S. and Brandenburger, A. (2011). *The Sheaf-Theoretic Structure of
  Non-Locality and Contextuality.* New J. Phys. 13:113036.
  https://arxiv.org/abs/1102.0264 (v7 PDF read; Theorem 8.1 pp. 23–24; §6
  pp. 19–20; Prop. 3.1 p. 10).
- Abramsky, S., Mansfield, S., and Soares Barbosa, R. (2012). *The Cohomology
  of Non-Locality and Contextuality.* EPTCS 95:1–14; arXiv:1111.3620
  (abstract read; cohomological obstruction is sufficient, not necessary).
- Fagin, R. (1977). *Multivalued Dependencies and a New Normal Form for
  Relational Databases.* ACM TODS 2(3):262–278. PDF:
  https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf (Theorem 1 p. 266;
  Prop. 3 p. 271; 4NF Theorem 3 p. 268).
- `notes/round26_round32_counterexample_errata.md` (certified witness,
  retracted claims, retained claims).
- `experiments/round26_round32/counterexample.py`,
  `experiments/round26_round32/data/counterexample_certificate.json` (spec,
  network, `rho`, option masks, audit fields).
- `experiments/round26_round32/round33/data/projection_certificate.json`
  (fibers, corner witness, level closures, parity hierarchy).
- `notes/round26_round32_round33_report.md` (Round-33 loss semantics and
  exhaustive counts).
- `notes/round26_round32_round33_round34_manuscript.md` and
  `experiments/round26_round32/round33/round34/data/synthesis_certificate.json`
  (lossless feasibility criterion, premium, budgets, separated cost reports,
  exclusion certificates, Lean filter summary).
