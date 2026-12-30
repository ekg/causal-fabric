# Stage 1 Assumptions and Scope — Necessary Fabric

Read in full before this record: `AGENTS.md`, `DIRECTION.md`. Orientation:
`notes/necessary_fabric/stage1/orientation.md`. Baseline commit before Stage-1
untracked work: `b99d1800`; prior necessary-causal-geometry artifacts preserved
byte-identically and not rewritten. Stage-1 claims/statuses follow
`notes/necessary_fabric/stage1/claims.tsv` exactly.

## A. Model and cost assumptions (finite operational specialization)

- **A1 Finiteness.** Worlds have finitely many sites, finite alphabets/states,
  and finite declared local events/protocols. Infinite/asymptotic organization
  is not assumed or proved; finite searches never become all-parameter
  impossibility claims.
- **A2 Local-event semantics.** A local event declares an ordered list of sites
  it reads and one write site; its rule receives the read values plus the old
  write-site value and returns a new value or is disabled (`None`). An event
  changes at most one site. A protocol is a declared finite sequence of events.
  Actions are protocol labels plus declared raw events (protocol labels shadow raw
  event labels in the observer action set).
- **A3 No primitive time/geometry.** Histories are finite action words; event
  count (with protocol expansion and any declared rational overhead) is an
  explicit cost, not a time coordinate. No global clock, foliation, spatial
  lattice, metric, dimension, or fixed graph topology is assumed. Site indices
  are labels, not coordinates.
- **A4 Observation/intervention interface.** An observer interface is declared
  by read sites and allowed actions. An observation projection reads a tuple of
  sites; an observation trace records the initial projection and the projection
  after every successful action, with a terminal `disabled` marker if an action
  is disabled. Interface equivalence is the exact reachable product
  bisimulation: observations and enabledness agree for every finite action word.
  It is not a bounded trace test.
- **A5 Exactness/tie-breaking.** States, costs, distances, and profiles use
  exact tuples/ints/Fractions; Dijkstra/BFS tie-breaks are deterministic
  (cost, then length/lexicographic order). Finite-state-space searches have
  declared caps; crossing a cap raises an error rather than silently truncating.
- **A6 Cost model.** The declared cost model is event count with protocol
  expansion and optional per-action overhead. Realization cost `1` vs `2` for
  direct vs relay is a fact of this declared cost model; it is not generalized to
  physical energy, proper time, runtime, or other resource models without an
  explicit new model.

## B. Definition assumptions

- **B1 Organization predicate/sites.** `closed_internal`,
  `recoverable_from_each_single_damage`, and `generative` are relative to
  explicitly declared active sites, organization predicate, internal actions,
  damage events, repair actions, and exact rational repair budget. Profiles are
  finite exact enumerations, not intrinsic classifications of all organization.
- **B2 Closure.** `closed_internal` quantifies over states reachable from the
  initial state using only declared internal actions.
- **B3 Recoverability/repair cost.** `recoverable_from_each_single_damage`
  quantifies over reachable organization states and applicable declared damage
  events; a repair word within budget must reach a state satisfying the
  organization predicate. `max_repair_cost` is the maximum recorded repair cost
  for those records. In `reproductive_repair`, the profile-level
  `max_repair_cost` is `"0"` (recovery to predicate `s[0] == 1`) while the
  expanded-role witness records cost `"1"` (`["repair1"]`) for `damage1` and
  `"0"` (`[]`) for `damage2` to restore the expanded role set. These are
  different target predicates and must not be conflated.
- **B4 Generativity.** `generative` requires a reachable state with a strictly
  larger active-site role set than initially AND every applicable single damage
  from that expanded state has a repair word within budget returning to a state
  whose role set contains the expanded role set. This is expanded-role
  generativity, not static persistence, periodic activity, or an all-world
  definition. `static` has no damage events, so recoverability is vacuous;
  `noisy_non_generative` has two reachable states but no new active role.
- **B5 Lane B theorem hypotheses.** The retention theorem assumes a finite
  deterministic local-event world, a deterministic damage transformation `d`, a
  single common repair action word `r`, a declared subset `S`, restoration of
  behavior for every state in `S` (or exact-state restoration in the
  witness-correspondence theorem), and behavioral distinguishability by some
  finite observation-trace word. The Lean theorem
  `recovery_preserves_distinct_damaged_states` is the subset-`S` behavioral
  theorem; `state_repair_preserves_distinct_damaged_states` is the subset-`S`
  exact-state theorem matching the Python `_find_universal_repair` condition.
  `Restores` means there exists a reached state behaviorally equivalent to the
  original after the common repair word; `output` is the full observation trace
  (initial/intermediate observations and disabled marker), not only a final
  state. Both theorems and `repair_restores_empty_continuation` have no axioms.
- **B6 Policy conditionality.** The theorem is an open-loop common-policy
  statement. It does not apply when a hidden original-class label channel allows
  state-dependent repair: F3 repairs collapsed `(0, 0)` with `[]` for class `0`
  and `[set0]` for class `1`. Collapse impossibility without the common policy
  is not claimed.
- **B7 Finite enumeration scope.** The 64 combinations are all unary-bit damage
  maps and length-2 repair maps: 4 damage maps x 4 first repair maps x 4 second
  repair maps. This is a concrete finite replication, not a proof for all state
  spaces or arbitrary repair words.
- **B8 Observer pair scope.** Lane B direct vs relay: read sites `{0, 2}`, actions
  `pulse`, `reset1`, `toggle`; three-site direct realization with inert hidden
  `h = 0` vs three-site relay through `h`; exact bisimulation relation size `6`;
  realization costs `1` vs `2`; hidden state after pulse `0` vs `1`. Other
  observer interfaces or cost measurements distinguish the worlds; the claim is
  non-identifiability for this declared interface, not universal
  non-identifiability.
- **B9 Lane C lab.** Five world families (`grid`, `ring`, `path`, `star`,
  `complete`) plus dying/noisy controls; train 7 rows, query 7 rows; exact
  public feature table (role fraction, source max distance, diameter, distinct
  distance count, event density, finite pair fraction); deterministic depth-2
  threshold tree fit only on public training data; generic query descriptions
  (`query world N`) with no family/class words; commitment and predictions
  written before evaluator reveal; observer is a separate stdlib-only
  `lab_observer.py` module audited for imports and absence of hidden/private
  references (role separation is procedural plus source-audited, not an OS
  sandbox). Result 7/7 (accuracy `"1"`, no confident wrong) is finite-lab
  family-class evidence for this feature set and training/query split, not an
  ontology or general-emergence theorem.
- **B10 Lane D geometry.** Matched 8-signal-site local-event fabrics (nine local sites: eight signal sites plus one persistent flag site): geometric
  directed ring n=8 with persistent shortcut `0 -> 4` and flag site 8;
  low-diameter star n=8 (hub 0, leaves 1..7) with persistent link `1 -> 2` and
  flag site 8. Operational distance is exact minimum local-event propagation
  count under declared propagation actions. External fixed geometry is baseline
  supplied propagation with `short_forward` excluded from the observer interface;
  internal organization-relative geometry includes the persistent flag and
  `short_forward`. Exact values: ring source-0 `[0,1,2,3,4,5,6,7]` ->
  `[0,1,2,3,1,2,3,4]`, source sum `28 -> 16` delta `12`, all-pairs sum
  `224 -> 194` (delta `30`), pair `0->4` `4 -> 1`; star hub
  `[0,1,1,1,1,1,1,1]` unchanged (sum `7 -> 7`, delta `0`), leaf-1
  `[1,0,2,2,2,2,2,2]` -> `[1,0,1,2,2,2,2,2]` (sum `13 -> 12`, delta `1`, pair
  `1->2` `2 -> 1`), star all-pairs `98 -> 97`, diameter `2 -> 2`; external
  observer bisimulation relation size `24`, external fixed `0->4 = 4` vs
  internal `1`, star external `1->2 = 2` vs internal `1`. This is a finite
  operational-distance experiment; it is not physical curvature, Lorentzian
  dimension, or a universal shared-geometry theorem.
- **B11 Lane E lifts.** Five lift interfaces record operational premises and
  explicit extra axioms: A1–A4 (relativity), B1–B3 (shared geometry), C1–C3
  (quantum), D1–D4 (gravity), E1–E2 (biological/engineered). Every lift has
  `claimed_this_stage = false`; `all_physical_claims_unclaimed = true`. No
  physical, quantum, gravitational, curvature, dimension, agency,
  evolutionary-selection, or empirical biological claim is made. Source review
  is targeted abstract/metadata-level only; full-text theorem/label reading is
  deferred debt.

## C. Adversarial/synthesis assumptions

- **C1 Preserve disagreements.** Lane F attacks and preserved disagreements are
  part of the record: F1–F6 verdicts, three preserved disagreements, four
  refuted/scoped claims; none hidden or rewritten into positive claims.
- **C2 Anti-resemblance.** No world was selected for resemblance to our
  universe; geometric grids/rings and non-geometric low-diameter star/complete
  fabrics are both explicit controls. Logical viability/generativity is not
  evolutionary selection; no variation/retention/differential-persistence
  mechanism or probability distribution over worlds is assumed.
- **C3 Layer separation.** Observable behavior/interventions, causal
  realization, and geometric/mathematical representation remain separate in
  claims. Geometry claims name the layer and observer interface. Learned tree
  splits are representation artifacts; supplied external geometry is a
  presentation convention, not an intrinsic metric.
- **C4 Verification is not progress.** Theorem rows, Lean declarations,
  verifier/tamper counts, and numerical certificates are validation scaffolding.
  Stage success is judged by whether the operational definitions and selected
  results address the `DIRECTION.md` question and state necessary, contingent,
  and representation-artifact content honestly.

## D. Verification assumptions

- **D1 Independent verifier.** `verifier.py` is stdlib-only and does not import
  `core.py` or any lane module; it reconstructs the finite profiles, witnesses,
  enumeration, bisimulations, geometry matrices, committed lab tree/predictions,
  lift scope, and attack presence, and checks `results.json` consistency and
  data hashes. Validation output: `status: PASS`, 9 checks, 0 errors, 45 tamper
  probes across 8 categories, 0 tamper failures (minima 30/8).
- **D2 Lean correspondence.** `NecessaryFabricStage1.lean` compiles rc0 under
  `proofs/lean_mathlib`; it imports nothing and contains no `axiom`, `sorry`,
  `admit`, `native_decide`, or `unsafe`. `#print axioms` confirms no axioms for
  `recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`, and
  `repair_restores_empty_continuation`. The Lean statements cover the finite
  local-event semantics (`BehEq`, `Distinguishable`, `Restores`,
  `RestoresState`, `output` observation trace); the Python positive/collapse
  witnesses are exact finite checks of the exact-state restoration condition
  over the two-state set `S`, not literal instantiations of the behavioral
  `Restores` quantifier over all possible local events.
- **D3 Prior-art discipline.** No priority or theorem-label claim is made.
  Retention injection is an elementary injectivity consequence under its
  common-repair hypothesis. Primary arXiv pages verified at abstract/metadata
  level: 1011.6451, 1206.0630, gr-qc/0608043, 1903.11544; neighboring
  preservation literature 1006.1358 and 0705.4282 checked as context at
  abstract/metadata level only. Full-text reading debt remains explicit.

## E. Exact claim-status snapshot (must match `claims.tsv`)

9 rows: 5 `theorem` (NF1-01, NF1-02, NF1-05, NF1-06, NF1-07), 3
`counterexample` (NF1-03, NF1-04, NF1-08), 1 `open` (NF1-09).
