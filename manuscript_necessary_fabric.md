# The Fabric of Sustained Generative Organization

*Stage 1 working manuscript: finite operational preliminaries on persistence,
retention, and layer-relative geometry*

Repository `causal-fabric`, Necessary Fabric program. Governing vision:
[`DIRECTION.md`](DIRECTION.md). Status: finite/conditional Stage-1 synthesis;
no physical, quantum, or gravitational lift is claimed. Exact numerical values
in this manuscript are taken from `experiments/necessary_fabric/stage1/data/raw.json`;
claim statuses follow `notes/necessary_fabric/stage1/claims.tsv`.

## Abstract

We ask what a world's causal fabric must support for **sustained, generative
organization** to exist, without assuming a primitive global clock, foliation,
spatial lattice, metric, dimension, fixed graph topology, or privileged
substrate. Stage 1 builds a finite asynchronous local-event operational model in
which histories are finite words of local events, event count is an explicit
cost rather than time, observer access is a declared interface, and persistence,
recovery, repair, closure, and expanded-role generativity are defined by exact
finite predicates. Five control profiles separate dying, static, noisy
non-generative, repair, and reproductive-repair worlds. A conditional retention
theorem shows that a single common open-loop repair word restoring behavior
after a deterministic damage action forces damage to be injective on
behaviorally distinguishable states; exact witnesses locate the positive case,
the collapse boundary, and a finite 64-combination check (4 universal-restore
pairs, 0 with collapsed damage), while a hidden-label repair counterexample
delimits the policy hypothesis. Direct and hidden-relay worlds are exactly
bisimilar on read sites `{0,2}` (relation size `6`) yet `pulse` realization cost
is `1` versus `2` local events, so behavior does not identify causal
realization distance. A blinded generator/observer/evaluator lab commits a
depth-2 threshold tree before reveal and predicts 7/7 query families correctly
(accuracy `1`). In matched 8-signal-site fabrics (eight signal sites plus one persistent flag site) with one persistent shortcut, the
geometric directed ring's source-0 operational-distance sum falls by `12`
(`28 -> 16`; pair `0->4` `4 -> 1`; all-pairs sum `224 -> 194`), while the
low-diameter star's hub-source sum is unchanged (`7 -> 7`) and its leaf-1 source
sum changes by only `1` (`13 -> 12`; pair `1->2` `2 -> 1`; diameter stays `2`).
A fixed external observer is bisimilar across ring baseline and
shortcut-installed state (relation size `24`) even though the internal
organization-relative distance `0->4` changes from `4` to `1`. Six adversarial
attacks preserve the boundaries and disagreements: no single scalar suffices
for generativity; low diameter is not spatial geometry or generativity; and
geometry claims must state their layer and observer interface. All five
conditional lifts (relativity, shared geometry, quantum, gravity,
biological/engineered transfer) list extra axioms and remain explicitly
unclaimed.

---

## 1. Question and orientation

`DIRECTION.md` asks whether the properties that make sustained computation and
organization possible also constrain the nature of the world in which they
occur. The question is turned around: rather than start from matter, space,
time, or quantum mechanics and ask how computation can be embedded, we start
from operational distinctions, transformations, and their dependencies, and ask
which forms of organization are necessary to realize particular computations,
which are contingent on implementation, and which allow computation to continue
and develop.

Three layers are kept separate throughout, following `DIRECTION.md`:

1. **Observable behavior and interventions.** What an observer can read and do:
   read sites, action/protocol words, enabledness, and output traces.
2. **Causal realization.** A finite local-event world whose histories are finite
   words of local events and protocols, with no primitive global clock.
3. **Geometric or other mathematical representation.** Operational distance
   matrices, supplied propagation graphs, classifier features, or physical
   geometry language.

Stage 1 addresses five linked questions in this finite setting:

- How can persistence through damage, closure, repair, and generativity be
  defined so that static persistence and endless noise are not confused with
  generative organization?
- What non-tautological necessity or tradeoff holds over an explicit class of
  admissible realizations, with exact witnesses and boundary counterexamples?
- Can geometric low-dimensional fabrics be distinguished from non-geometric
  low-diameter fabrics operationally, without equating fast global communication
  with spatial dimension?
- How do causal accessibility and operational distance respond when persistent
  structure is added to or removed from a fabric, and how should geometry
  measured by a fixed external observer be separated from geometry internal to
  an evolving organization?
- What additional axioms would a relativistic, quantum, or gravitational lift
  require, and which claims must remain unclaimed until those axioms are
  supplied?

Stage 1 is deliberately a finite deterministic specialization. Infinite and
asymptotic organization, stochastic transitions, adaptive causal networks, and
selection mechanisms are not assumed and are recorded as open. Logical
viability or generativity predicates are not evolutionary selection; no world is
selected for resemblance to our universe.

## 2. Operational model: finite asynchronous local-event worlds

The operational core is `experiments/necessary_fabric/stage1/core.py`. A
**world** has finitely many sites `0,...,n-1`, an initial state, named **local
events**, and optional named macro **protocols** (finite sequences of events).
A local event declares the ordered sites it reads and one write site; its rule
receives the read values and the old write-site value and returns a new value
or is disabled (`None`). An event changes at most one site, so locality is
structural rather than an assumption about a pre-existing geometry. Sites are
not assumed to lie on a lattice and no global scheduling order or clock is
used: an **action word** is simply a finite sequence of declared actions, and
**event count** (with protocol expansion and any declared rational overhead) is
an explicit cost, not a time coordinate.

For a declared observer interface, an observation projection reads a chosen
tuple of sites and an **observation trace** records the projection before and
after every successful action, with a disabled marker if an action becomes
disabled. Two world-state pairs are **interface bisimilar** when the reachable
product relation is closed under every allowed action and agrees on observed
projections; this is an exact finite certificate over all finite action words,
not a bounded trace test.

The **organizational profile** of a world relative to declared active sites, an
organization predicate, damage events, repair actions, and an explicit repair
budget is defined as follows:

- **Closed internally:** every state reachable from the initial state using only
  the declared internal actions satisfies the organization predicate.
- **Recoverable from each single damage:** for every reachable organization
  state and every applicable declared damage event, an allowed repair word
  within the declared cost budget reaches a state satisfying the organization
  predicate.
- **Generative (expanded-role):** some reachable state has a strictly larger
  active-site role set than the initial role set, and every applicable single
  damage from that expanded state has a repair word returning to a state whose
  role set contains the expanded role set.

These definitions are exact relative to the declared world, predicate, action
sets, and budget. They are not proposed as the only possible definitions of
persistence or organization; their purpose is to make the distinctions explicit
and testable in finite worlds.

## 3. Persistence, recovery, and generativity: five control profiles

Lane A (`lane_a.py`) instantiates five finite controls. The exact `raw.json`
summary profiles are:

| Profile | `closed_internal` | `recoverable_from_each_single_damage` | `generative` | `max_repair_cost` | `new_structure_reachable` | `reachable_state_count` |
|---|---:|---:|---:|---:|---:|---:|
| `dying` | true | false | false | `"0"` | false | 1 |
| `static` | true | true | false | `"0"` | false | 1 |
| `noisy_non_generative` | true | true | false | `"0"` | false | 2 |
| `repair` | true | true | false | `"1"` | false | 1 |
| `reproductive_repair` | true | true | true | `"0"` | true | 3 |

Details from the exact profiles:

- `dying`: two sites, initial and only reachable state `(1, 1)`, initial roles
  `[0, 1]`; both single damages `die0` and `die1` are unrecoverable.
- `static`: two sites, initial `(1, 1)`, initial roles `[0, 1]`; no damage
  events are declared, so single-damage recoverability holds vacuously while
  nothing is generated.
- `noisy_non_generative`: two sites, initial `(1, 0)`, initial roles `[0]`;
  reachable states `(1, 0)` and `(1, 1)`; site `1` toggles endlessly without
  creating a new active organizational role. Its two reachable states do not
  make it generative.
- `repair`: two sites, initial `(1, 1)`, initial roles `[0, 1]`; `damage0` and
  `damage1` are each repaired at cost `1` by `repair0` and `repair1`
  respectively, restoring `(1, 1)`.
- `reproductive_repair`: three sites, initial `(1, 0, 0)`, initial roles `[0]`,
  reachable states `(1, 0, 0)`, `(1, 1, 0)`, `(1, 1, 1)`; the expanded witness
  reaches `(1, 1, 0)` from `(1, 0, 0)` by `repair1`, adding new role `[1]` to
  expanded roles `[0, 1]`. The profile's `max_repair_cost` is `"0"` for recovery
  to the organization predicate, while the expanded-role witness records a cost
  `1` repair (`repair1`) for `damage1` and cost `0` (`[]`) for `damage2`; the
  distinction between predicate recovery and expanded-role repair is explicit
  in the data.

**Lesson (NF1-03).** Static persistence is closed and vacuously recoverable but
creates nothing; noisy dynamics has two reachable states and is recoverable but
never creates a new active role. A single scalar activity, reachability, or
persistence measure is therefore insufficient for generativity. The
reproductive/repair control is the only profile satisfying the declared
expanded-role generativity predicate. This is a finite counterexample to
single-scalar sufficiency, not a classification of all possible organization
measures.

## 4. A conditional retention necessity and observer-relative realization

### 4.1 Retention injection (NF1-02)

The load-bearing necessary-organization result of Stage 1 is
`B_RETENTION_INJECTION` (Lane B, `lane_b.py`; formalized in
`NecessaryFabricStage1.lean`):

> In a finite deterministic local-event world, if a single common repair action
> word `r` restores the behavior of every state in `S` after a fixed
> deterministic damage action `d`, then `d` must be injective on `S`: for
> distinct behaviorally distinguishable `s, t in S`, `d(s) != d(t)`.

In the Lean formalization, a state is a function `Fin n -> Q`, a local event
reads a declared list of sites and writes one site, `runLocal` executes a finite
word of local events, and `output` is the observable trace. `BehEq` says all
finite words produce equal outputs; `Distinguishable` says some finite word
separates them; `Restores obs damage repair s` says that for every continuation
word `w`, `output obs (damage s) (repair ++ w) = output obs s w`. The theorem
`recovery_preserves_distinct_damaged_states` proves that if one repair word
restores every state after damage, then `damage s != damage t` whenever `s` and
`t` are distinguishable. The proof is an elementary injectivity argument:
collapsing distinguishable `s` and `t` to the same damaged state would make the
common repair followed by a distinguishing continuation produce the same output
for both, contradicting distinguishability. The core Lean file imports nothing
from Mathlib and adds no axioms; `#print axioms` reports no axioms for
`recovery_preserves_distinct_damaged_states` and no axioms for the operational-correspondence corollary
`repair_restores_empty_continuation` either.

Exact finite evidence:

- **Positive witness.** Two-site world with states `(0, 0)` and `(1, 0)`.
  Damage `scramble1` maps `(0, 0) -> (0, 0)` and `(1, 0) -> (1, 1)` (distinct
  damaged states), and the common repair word `[clear1]` restores
  `(0, 0) -> (0, 0)` and `(1, 0) -> (1, 0)`.
- **Collapse boundary.** Damage `erase0` maps both `(0, 0)` and `(1, 0)` to the
  same state `(0, 0)`. Exhaustive search over all action words of length up to 3
  finds no common repair word restoring both states
  (`universal_repair_word_up_to_length_3` is null).
- **Finite enumeration.** Over all unary-bit damage maps and length-2 repair
  maps (64 combinations), 4 pairs restore both distinct states, and 0 universal
  restores occur with collapsed damage; the implication holds across all 64
  combinations (`implication_holds = true`).

**Scope condition and boundary (NF1-04, F3).** The theorem quantifies over a
single common open-loop repair word. If a hidden channel carries the original
class label, the same collapsed state `(0, 0)` can be repaired differently
(`[]` for class `0` and `[set0]` for class `1`), as recorded in Lane F attack
F3. The necessity therefore holds only under a common observer-accessible repair
policy/retained distinction; it is not an unrestricted universal statement.

### 4.2 Behavior does not identify realization distance (NF1-05)

Lane B also gives an exact direct/relay pair. A three-site direct realization
with an inert hidden site `h = 0` and a three-site relay realization through `h`
are exactly bisimilar for read sites `{0, 2}` and actions
`pulse`, `reset1`, `toggle` (product relation size `6`). Nevertheless, `pulse`
costs `1` local event in the direct realization and `2` local events in the
relay realization; after `pulse`, the hidden site differs (`direct_h = 0`,
`relay_h = 1`) while observable outputs agree, so reading `h` distinguishes the
realizations. Thus causal realization distance is a realization-layer property,
not identifiable from this observer interface alone.

## 5. Diverse worlds, low-diameter controls, and a blinded lab

Lane C (`lane_c.py`) constructs finite signal fabrics in several families and
runs a small blinded laboratory. Exact all-pairs operational distances are
computed by BFS over singleton-source configurations and local propagation
events. The 8-site/3x3 family signatures in `raw.json` are:

| Family | Source max distance | Diameter | Distinct positive distances |
|---|---:|---:|---|
| `grid_3x3` | 4 | 4 | `[1, 2, 3, 4]` |
| `ring_8` | 4 | 4 | `[1, 2, 3, 4]` |
| `star_8` | 1 | 2 | `[1, 2]` |
| `complete_8` | 1 | 1 | `[1]` |

The lab separates roles: the generator writes public `train.json` and
`queries.json` (7 training rows and 7 query rows) and private `hidden.json`
labels separately; the observer imports no generator, reads only the public
files, fits a deterministic depth-2 threshold decision tree on the training
features, writes `commitment.json` and `predictions.json` before any reveal; the
evaluator then reveals hidden labels. The committed tree is:

- root: `source_max_distance <= 3/2`
  - left: `role_fraction <= 2/3` -> leaf `negative_control`
  - left-right: leaf `low_diameter_non_geometric`
  - right: leaf `geometric_low_dim`

On the 7 query worlds (a 3x3 grid, ring `n=5`, path `n=5`, star `n=6`,
complete `n=5`, dying control `n=4`, noisy non-generative control `n=4`), the
evaluator records 7 correct predictions, 0 confident wrong, and exact accuracy
`"1"` (`7/7`). The query set includes larger and unseen sizes relative to the
training families.

**Scope (NF1-07).** This is finite-lab family-class evidence with exact
commitment-before-reveal discipline, not a universal emergence, identifiability,
or ontology theorem. The learned thresholds are properties of the chosen public
feature set and training families (a representation artifact), and the negative
controls and low-diameter class deliberately remain in the candidate space
(attack F5).

**Low diameter is not geometry or generativity (NF1-08, F2).** Star/complete
fabrics have diameter at most 2 and source distances at most 1, whereas grid,
ring, and path fabrics show graded distances up to 4; fast global propagation
does not identify geometric order or sustained generativity. Lane D sharpens
this with a matched persistent-structure response contrast.

## 6. Common fabric and dynamical geometry response

Lane D (`lane_d.py`) compares matched 8-signal-site local-event fabrics (nine local sites: eight signal sites plus one persistent flag site) with one
persistent internal shortcut. Operational distances are exact minimum
local-event counts under declared propagation actions. The geometric directed
ring has a persistent shortcut `0 -> 4` controlled by an internal flag site;
the low-diameter star has hub `0`, leaves `1..7`, and a persistent link
`1 -> 2`. The exact response is:

| Quantity | Geometric ring (n=8) | Low-diameter star (n=8) |
|---|---:|---:|
| Baseline source distances | `[0,1,2,3,4,5,6,7]` (source 0) | hub `[0,1,1,1,1,1,1,1]`; leaf 1 `[1,0,2,2,2,2,2,2]` |
| Persistent-shortcut source distances | `[0,1,2,3,1,2,3,4]` (source 0) | hub `[0,1,1,1,1,1,1,1]`; leaf 1 `[1,0,1,2,2,2,2,2]` |
| Source sum change | `28 -> 16` (delta `12`) | hub `7 -> 7` (delta `0`); leaf 1 `13 -> 12` (delta `1`) |
| Highlighted pair | `0->4`: `4 -> 1` (delta `3`) | `1->2`: `2 -> 1` (delta `1`) |
| All-pairs sum | `224 -> 194` (delta `30`) | `98 -> 97` (delta `1`) |
| Diameter | `7 -> 7` | `2 -> 2` |

Installing the persistent shortcut preserves signals and removing it restores
the ring baseline (`persistent_install_preserves_signals = true`,
`remove_restores_base_source0 = true`).

### 6.1 External versus internal geometry (NF1-06, F6)

A fixed external observer that reads only the eight signal sites and may issue
propagation and install/remove actions, but not the internal `short_forward`
event, is exactly bisimilar between the ring baseline and the
shortcut-installed state (relation size `24`). From that supplied external
interface, distance `0->4` is `4` in the baseline supplied graph; from the
internal organization-relative view including the persistent flag and
`short_forward`, distance `0->4` becomes `1`. For the star, the corresponding
fixed external distance `1->2` is `2` and the internal shortcut distance is `1`.

**Scope.** This is a finite network operational-distance experiment. It does
not claim physical curvature, Lorentzian dimension, a universal metric field, or
that low diameter is spatial geometry. It isolates a controlled causal
accessibility response difference across two explicitly declared fabrics and
shows that geometry claims must name the layer (fixed supplied external
geometry vs internal organization-relative geometry) and the observer interface
over which they quantify.

## 7. Conditional lifts and source scope

Lane E (`lane_e.py`) records five possible lift interfaces, the operational
premises each would use, explicit extra axioms each would require, and
`claimed_this_stage = false` for every one. The exact scope flag is
`all_physical_claims_unclaimed = true`.

| Lift | Operational premises | Explicit extra axioms (minimum) | Stage-1 status |
|---|---|---|---|
| Lorentzian temporal order / relativity | Acyclic causal dependency; no primitive global clock or foliation | A1 causal-order primitive; A2 local/interval finiteness; A3 continuity/extension (e.g. manifoldlikeness); A4 faithful representation bridge from operational accessibility to causal order | Conditional interface only; no Lorentzian metric, dimension, or curvature claim |
| Shared geometry / common fabric | Persistent structures modify causal accessibility (Lane D); external observer can be blind to internal changes | B1 same-fabric realization; B2 persistent-structure response law for all observers; B3 observer-independent identifiability | Controlled finite operational response finding only; universal shared geometry remains conditional/open |
| Quantum information / operational reconstruction | Distinctions maintained under replacement/repair (Lanes A/B); observer access is an interface, not privileged state description | C1 compositional information units; C2 reversibility/purification or target reconstruction postulate; C3 local tomography/no-signalling or chosen physical principle | Classical local-event control only; quantum structure neither assumed nor derived |
| Gravity / reciprocal fabric response | Organization can change internal causal accessibility; external observers can miss changes | D1 source/activity coupling to accessibility; D2 universal propagation law; D3 continuum/Newtonian or Einstein limit; D4 equivalence principle/diffeomorphism invariance | Explicitly unclaimed; network connectivity response is not physical curvature |
| Biological / engineered sustained organization | Persistence/repair/closure/generativity profiles (Lane A); low-diameter vs geometric comparison (Lanes C/D) | E1 substrate interpretation; E2 variation/retention/differential persistence if selection is claimed | Operational transfer direction only; no evolutionary selection or empirical biological claim |

**Source review status.** `notes/necessary_fabric/stage1/prior_art/source_review.md`
records targeted arXiv abstract/metadata checks for four interface sources:
Chiribella, D'Ariano and Perinotti, *Informational derivation of Quantum Theory*
(arXiv:1011.6451; Phys. Rev. A 84, 012311 (2011)); Müller and Masanes,
*Three-dimensionality of space and the quantum bit: an information-theoretic
approach* (arXiv:1206.0630; New J. Phys. 15, 053040 (2013)); Hardy, *Towards
Quantum Gravity: A Framework for Probabilistic Theories with Non-Fixed Causal
Structure* (arXiv:gr-qc/0608043; J. Phys. A 40:3081 (2007)); and Surya, *The
causal set approach to quantum gravity* (arXiv:1903.11544;
doi:10.1007/s41114-019-0023-1). Full-text theorem/label reading is deferred and
explicitly recorded as debt; no theorem label, priority claim, or physical
derivation is made. Other references named in `DIRECTION.md` remain future
reading/transfer directions.

## 8. Adversarial synthesis and preserved disagreements

Lane F (`lane_f.py`) records six attacks and preserves their verdicts:

| ID | Target | Verdict |
|---|---|---|
| F1 | Any single scalar activity/state-count/persistence measure is sufficient for generative organization | `refuted` |
| F2 | Low operational diameter identifies geometric organization or sustained generativity | `refuted_as_identification; finite boundary finding` |
| F3 | Universal retention-injectivity necessity without a common observer-accessible repair policy | `scope boundary established` |
| F4 | Operational causal realization distance is identifiable from behavior under every observer interface | `refuted for the declared hidden-relay interface` |
| F5 | Choosing worlds by resemblance to a preferred geometric picture or leaking query labels | `mitigated by disjoint roles and held-out sizes; no selection-for-universe claim` |
| F6 | There is one observer-independent supplied geometry for a causal world | `refuted as a single-layer identification; preserved disagreement` |

Preserved disagreements:

1. Lane B necessity is conditional on a common accessible repair policy;
   hidden-label or adaptive interventions evade it.
2. Lane D external fixed geometry and internal organization-relative geometry
   disagree on distance after a persistent structure change.
3. Lane C low-diameter and geometric classes are distinct; classifier accuracy
   is finite-lab evidence, not an ontology theorem.

Refuted or scoped formulations preserved in the record: single-scalar
persistence/activity metrics for generativity; low diameter as geometric
structure or generativity; universal identifiability of causal distance from a
fixed observer interface; and an unqualified common-repair theorem without an
accessible/common policy condition. No world was selected for resemblance to
our universe; geometric grids/rings and non-geometric low-diameter star/complete
fabrics are both retained as explicit controls.

## 9. Necessary, contingent, and representation-artifact structure

**Necessary within the declared finite class (conditional).**

- Under the finite deterministic local-event definitions, a common repair word
  restoring behavior across behaviorally distinguishable states forces damage
  injectivity on those states (NF1-02). The necessity is genuine relative to
  its hypotheses, but those hypotheses are explicit and conditional: a single
  common policy, deterministic damage, and behavioral distinguishability over
  all finite action words. The hidden-label boundary (NF1-04/F3) shows the
  condition is substantive.
- Direct/relay bisimulation shows that the declared behavioral interface does
  not determine realization cost: any realization-equivalence claim must either
  include cost/hidden access or remain a statement about a restricted
  realization class (NF1-05).
- No theorem in Stage 1 claims that expanded-role generativity, low diameter, or
  persistent-structure response is necessary for all admissible worlds; the
  positive statements are finite exact results and controlled comparisons.

**Contingent on implementation, action set, predicate, or budget.**

- Which of dying, static, noisy, repair, and reproductive profiles holds
  depends on the declared world, predicate, actions, and budget. Reachable state
  count (`1`, `2`, `3`), repair costs (`0` vs `1`), and whether expanded roles
  are reachable are realization-specific.
- The retention theorem's conclusion is evaded when a hidden label channel
  changes the repair policy; the collapse boundary is therefore a policy-relative
  viability boundary, not a universal inability.
- The magnitude and localization of persistent-structure response are
  fabric-specific: ring source sum delta `12`, star hub delta `0`, star leaf
  delta `1`.

**Representation artifacts / layer-relative features.**

- The learned depth-2 tree (`source_max_distance <= 3/2`, `role_fraction <= 2/3`)
  is a feature-and-training-set artifact of the finite lab, not an intrinsic
  law. It demonstrates that the public operational features separate these
  family classes in this lab.
- The fixed external supplied geometry is baseline propagation with
  `short_forward` excluded; the internal organization-relative geometry includes
  the persistent flag and event. Relation size `24` and the distance contrast
  `4 -> 1` show the same causal world can present different operational
  geometries depending on the observer interface and on whether persistent
  internal structure is included.
- Low-diameter star/complete fabrics have diameter at most `2` while geometric
  grids/rings have diameter `4` and paths show graded distances; these are
  operational distance signatures in a declared propagation model, not spatial
  dimension or curvature.
- Event-count cost with protocol expansion is one declared cost model; the
  direct/relay costs `1` vs `2` should not be generalized silently to other
  resource models.

## 10. What Stage 1 changes and what remains open

Stage 1 changes the working picture in five ways:

1. **Generativity is not a scalar.** Static closure and noisy activity both fail
   the expanded-role generativity definition; reachable-state count and simple
   persistence do not suffice.
2. **Necessity needs policy and access conditions.** Retention injection is an
   exact conditional result; a hidden label channel restores collapsed states
   differently, so future necessity claims must specify the available repair
   policy and observer access.
3. **Behavior does not fix realization distance.** Behavioral bisimulation can
   hold across different local-event costs and hidden states; cost and hidden
   access are separate layers.
4. **Low diameter is a control, not an explanation.** Fast global propagation
   can saturate source distances and nearly hide persistent-structure response,
   while a geometric ring shows a delta of `12` in source-sum operational
   distance.
5. **Geometry is layer-relative in this finite model.** A fixed external
   observer can be bisimilar across a persistent-structure installation that
   changes internal operational distance from `4` to `1`.

Unresolved questions and next directions (not a frozen checklist):

- General necessary organization beyond finite deterministic local-event worlds,
  including infinite/asymptotic families, stochastic or partially specified
  transitions, adaptive causal networks, replacement and alternative encodings,
  and accumulation of new organization.
- Characterize observer-adaptive and policy-dependent repair resources; when is
  a retained distinction accessible, and what lower bounds hold across cost
  models?
- Compare distinct cost models explicitly and test whether direct/relay and
  ring/star conclusions survive them.
- Determine whether any universal shared-fabric response law (B1–B3) holds
  across kinds of organization, or whether Stage 1 merely exhibits a finite
  controlled contrast.
- Complete full-text prior-art reading and independent replication; determine
  which load-bearing definitions/results merit further Lean formalization.
- Treat relativity, quantum information, gravity, and biological/engineered
  transfers as conditional programs requiring their listed extra axioms; no
  physical/quantum/gravity/agency claim is currently made.

## 11. Status, claims, and reproducibility

`notes/necessary_fabric/stage1/claims.tsv` contains exactly 9 claims:

| ID | Status (exact) | Short scope |
|---|---|---|
| NF1-01 | `theorem` | Exact finite asynchronous local-event operational formalization without primitive global clock |
| NF1-02 | `theorem` | Conditional retention injection; Lean theorem with no extra axioms; exact positive witness, collapse boundary, 64-combination enumeration |
| NF1-03 | `counterexample` | Static and noisy controls refute single-scalar sufficiency for generativity |
| NF1-04 | `counterexample` | Collapse boundary and hidden-label repair scope condition |
| NF1-05 | `theorem` | Direct/relay bisimilarity (relation size 6) does not identify realization cost (1 vs 2) |
| NF1-06 | `theorem` | Controlled ring/star persistent-structure response and external/internal geometry contrast |
| NF1-07 | `theorem` | Blinded lab 7/7 query accuracy with committed tree before reveal |
| NF1-08 | `counterexample` | Low operational diameter does not identify geometric order or generativity |
| NF1-09 | `open` | All physical/quantum/gravity lifts unclaimed; explicit extra axioms; general all-world organization open |

Claim-status totals: 5 `theorem`, 3 `counterexample`, 1 `open` (`9` total).

**Validation.**
`python3 experiments/necessary_fabric/stage1/verifier.py` runs a stdlib-only
independent recomputation (not importing `core.py` or lane modules) and reports
`status: PASS`, no errors, all 9 checks (`lane_a_independent_profiles`,
`lane_b_theorem_witnesses_collapse_enum`, `lane_b_observer_bisimulation`,
`lane_c_committed_lab_roles`,
`lane_d_independent_geometry_and_bisimulation`, `lane_e_lift_scope`,
`lane_f_adversarial_attacks`, `results_consistency`, `data_hashes`), and all
tamper probes rejected (`45` probes across `8` categories, `0` tamper failures;
minimum coverage `30` probes/`8` categories). The Lean file
`NecessaryFabricStage1.lean` compiles with exit code 0 under
`cd proofs/lean_mathlib && lake env lean ../../experiments/necessary_fabric/stage1/NecessaryFabricStage1.lean`;
`#print axioms` gives no axioms for
`recovery_preserves_distinct_damaged_states`, `state_repair_preserves_distinct_damaged_states`, and `repair_restores_empty_continuation` all with no axioms. The 9 claim rows, 2 theorem-map rows
(`theorem_map.tsv`), and the exact `raw.json` numbers are reconciled in
`notes/necessary_fabric/stage1/evidence_record.md`.

**Prior-art/novelty discipline.** Stage 1 claims no priority for the retention
injectivity observation; it is an elementary functional consequence under the
stated common-repair hypothesis. Neighboring preservation/zero-error
information work (e.g. Blume-Kohout, Ng, Poulin and Viola,
arXiv:1006.1358 and arXiv:0705.4282) was checked only at abstract/metadata
level as contextual literature, not imported as a theorem. Full source review
status and reading debt are in
`notes/necessary_fabric/stage1/prior_art/source_review.md` and
`notes/necessary_fabric/stage1/evidence_record.md`.
