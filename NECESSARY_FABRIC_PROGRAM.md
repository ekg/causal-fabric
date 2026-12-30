# The Fabric of Sustained Generative Organization — Necessary Fabric Program

*Program brief and living synthesis. Governing vision: [`DIRECTION.md`](DIRECTION.md).*
*Current snapshot: Necessary Fabric Stage 1 (finite operational preliminaries).*

## Orientation record

`AGENTS.md` requires every substantial stage to begin with a short orientation
record citing `DIRECTION.md`. Stage 1 records its orientation in
`notes/necessary_fabric/stage1/orientation.md`; the headings below are the
program-level orientation that later stages inherit and revise.

1. **Conceptual question from `DIRECTION.md`.** What must a world's causal fabric
   support for **sustained, generative organization** to exist, without assuming
   a primitive global clock, foliation, spatial lattice, metric, dimension, fixed
   graph topology, or privileged physical substrate? Which requirements are
   necessary across an explicitly delimited class of admissible realizations,
   which are contingent on implementation, representation, or observer access,
   and what extra axioms would a geometrical, quantum, or gravitational lift
   require?
2. **Alternative explanations and competing formulations.** Organization may be
   an observer's compression of arbitrary behavior rather than a feature of a
   causal realization; persistence may be static repetition, functional
   persistence under replacement, or sustained generativity; low operational
   diameter or fast global broadcast may mimic spatial geometry; geometry may be
   supplied externally or emerge/be measured relative to an evolving
   organization; viability/exclusion must remain distinct from evolutionary
   selection. Stage 1 keeps these alternatives explicit and includes negative
   and low-diameter controls.
3. **What counts as advance, boundary result, or failure.** An advance is an
   exact operational framework without primitive time plus a non-tautological
   necessary-organization result or tradeoff with exact witnesses and boundary
   counterexamples, and a controlled geometry-response comparison across
   geometric and low-diameter fabrics that separates external from internal
   geometry. A boundary result shows where a tempting necessity claim fails.
   Failure or redirection is recorded honestly when candidate necessities
   collapse to definitions, artifacts, or analogies.
4. **Avoiding count/checklist progress.** Theorem rows, Lean declarations,
   verifier/tamper probes, numerical certificates, and auditor checklists are
   verification scaffolding, not the measure of progress. The measure is whether
   the operational definitions and selected load-bearing results answer the
   `DIRECTION.md` question and state clearly what is necessary, contingent, or a
   representation artifact.
5. **What remains unresolved.** General all-world/asymptotic necessary
   organization, adaptive/observer-dependent repair policies, cost-model
   comparisons, generative accumulation beyond finite controls, shared-fabric
   response laws, and physical/quantum/gravity lifts (which require explicit
   extra axioms) remain open. Stage-1 findings should redirect Stage 2 rather
   than freeze a predetermined ladder.
6. **Standing research constraints.** Start from operational distinctions,
   interventions, and dependency/composition structure; do not assume a
   primitive clock, foliation, spatial lattice, metric, dimension, or graph
   topology except as an explicitly declared finite specialization. Separate
   observable behavior/interventions, causal realization, and geometric or other
   mathematical representation; distinguish supplied, recoverable, intrinsic,
   necessary, emergent, and representation-invariant structure. Preserve
   independent and adversarial lanes, refuted ideas, and counterexamples.
   Relativity/geometry, quantum information, and gravity are possible
   mathematical lifts, not success conditions.

## Current question and working hypothesis

A computation can occur once and disappear; a structure can persist by doing
nothing; noise can generate endless activity without new organization. The
organizing hypothesis is that **sustained, generative organization** places
stronger constraints on admissible fabric than one-shot computational
possibility. This program therefore defines persistence, closure, recovery,
repair, reproduction/generativity, observer/intervention equivalence, and
realization/representation layers operationally, then asks which features are
forced across an explicit class of realizations and which disappear under a
change of policy, access, or representation.

## Working separation of layers

| Layer | Stage-1 operationalization | What it is not |
|---|---|---|
| Observable behavior / interventions | Observation projection onto declared read sites; traces under finite action/protocol words; interface bisimulation (all finite words, including enabledness) | A privileged state description or external ontology |
| Causal realization | Finite asynchronous local-event worlds; local events read declared sites and write at most one site; histories are finite event/protocol words; event count is declared cost | A global clock, foliation, or physical time coordinate |
| Representation / geometry | Matrices of exact minimum local-event propagation costs; fixed external supplied propagation graphs; organization-relative distances with persistent flags included | Physical curvature, Lorentzian dimension, or a universal metric field |

Across these layers the program distinguishes **necessary** structure (forced in
all realizations in an explicitly delimited class), **contingent** structure
(realization/implementation choices), and **representation artifacts** (features
of a chosen presentation, observer interface, cost model, or learned
classifier). It also tracks the different geometry questions named in
`DIRECTION.md`: supplied, recoverable, intrinsic, necessary, emergent, and
representation-invariant geometry.

## Stage 1 snapshot (current)

Stage 1 is a fresh finite operational beginning under `experiments/necessary_fabric/stage1/`
and `notes/necessary_fabric/stage1/`. Prior necessary-causal-geometry artifacts
are preserved byte-identically and are used only as narrow historical/tooling
inputs; they are not the trunk of this program.

Stage 1 has six independent lanes with separate artifacts, an independent
stdlib-only verifier, and Lean core formalization:

- **Lane A — persistence, repair, closure, generativity.** Five exact finite
  profiles (dying, static, noisy non-generative, repair, reproductive repair)
  separate closure, recoverability, and expanded-role generativity. Static is
  closed and vacuous-damage recoverable but generates nothing; noisy has two
  reachable states but no new active role; repair restores single-site damage at
  max repair cost `1`; only reproductive repair is generative (3 reachable
  states, expanded roles reachable and repairable).
- **Lane B — necessary organization and observer/resource tradeoffs.** The
  conditional retention theorem `B_RETENTION_INJECTION`: if one common repair
  action word restores the behavior of every state in `S` after a fixed
  deterministic damage action `d`, then `d` must be injective on behaviorally
  distinguishable states in `S`. Lean:
  `recovery_preserves_distinct_damaged_states` and
  `state_repair_preserves_distinct_damaged_states` (exact-state witness
  counterpart), with operational corollary `repair_restores_empty_continuation`
  (all no axioms). Exact positive witness (`scramble1`/`clear1`), collapse boundary
  (`erase0`; no common repair word up to length 3), and 64-combination unary-bit
  enumeration: 4 universal-restore pairs, 0 with collapsed damage. Direct vs
  hidden-relay observer pair: exactly bisimilar on read sites `{0,2}`, relation
  size 6, while `pulse` realization cost is `1` vs `2` local events.
- **Lane C — emergence in diverse worlds and blinded lab.** Geometric
  grids/rings/paths vs non-geometric low-diameter stars/complete fabrics plus
  dying/noisy controls. Disjoint generator/observer/evaluator roles; observer
  reads only public files and commits a depth-2 threshold tree (`source_max_distance <= 3/2`,
  then `role_fraction <= 2/3`) before reveal. Query result: 7/7 correct
  (accuracy `1`), no confident wrong query; finite-lab family classification
  only.
- **Lane D — common fabric and dynamical geometry response.** Matched
  8-signal-site fabrics (nine local sites including one persistent flag site)
  with one persistent internal shortcut. Ring source-0 distances change
  `[0,1,2,3,4,5,6,7] -> [0,1,2,3,1,2,3,4]` (sum `28 -> 16`, delta `12`; pair
  `0->4` `4 -> 1`; all-pairs sum `224 -> 194`, delta `30`). Low-diameter star
  hub source remains `[0,1,1,1,1,1,1,1]` (sum `7 -> 7`, delta `0`); leaf-1
  source changes `[1,0,2,2,2,2,2,2] -> [1,0,1,2,2,2,2,2]` (sum `13 -> 12`, delta
  `1`; pair `1->2` `2 -> 1`); star diameter stays `2`; all-pairs sum `98 -> 97`.
  A fixed external signal observer is bisimilar between ring baseline and
  shortcut-installed state (relation size `24`) even though internal
  organization-relative distance `0->4` changes `4 -> 1`.
- **Lane E — conditional lifts and source scope.** Five lift interfaces
  (relativity/Lorentzian order, shared geometry, quantum, gravity,
  biological/engineered) each list explicit extra axioms (A1–A4, B1–B3,
  C1–C3, D1–D4, E1–E2) and all record `claimed_this_stage = false`.
  `all_physical_claims_unclaimed = true`; no physical, quantum, gravity,
  curvature, dimension, agency, evolutionary-selection, or completed-theory
  claim is made.
- **Lane F — adversarial/foundational synthesis.** Six attacks (F1–F6) preserved
  with verdicts: single-scalar generativity refuted; low diameter as
  geometry/generativity refuted as identification; Lane B scope boundary
  established; observable behavior does not identify realization distance for
  the declared hidden-relay interface; resemblance/label-leakage attack
  mitigated by disjoint roles and held-out sizes (finite-lab evidence only); and
  external/internal geometry disagreement preserved as a single-layer
  identification refutation.

**Claim ledger.** `notes/necessary_fabric/stage1/claims.tsv` contains exactly 9
claims: 5 `theorem` (NF1-01, NF1-02, NF1-05, NF1-06, NF1-07), 3 `counterexample`
(NF1-03, NF1-04, NF1-08), and 1 `open` (NF1-09). Statuses are exact and caveated:
the Lean retention theorem is conditional on a common repair protocol; the
finite-lab result is family-class evidence, not an ontology theorem; all
physical lifts are open/unclaimed.

**What Stage 1 changes about the central question.** (i) Generativity cannot be
read off a single activity, state-count, or persistence scalar; (ii) a
retention-injectivity necessity for repair is real only relative to a common
observer-accessible repair policy and is evaded by a hidden label channel;
(iii) causal realization distance is not identifiable from behavioral
bisimulation under every interface; (iv) low operational diameter is neither
spatial geometry nor generativity, and persistent-structure response can be
large in a geometric ring while nearly invisible in a low-diameter star;
(v) geometry claims must name their layer and observer interface, because a
fixed external observer can be bisimilar across a change that alters internal
operational distances exactly.

## Scope and non-claims (Stage 1)

- The model class is **finite deterministic local-event worlds**. Infinite,
  asymptotic, stochastic, and genuinely adaptive-network generalizations are
  future work, not hidden assumptions.
- The operational distance is exact event/protocol cost in a declared cost
  model, not proper time, physical distance, energy, or runtime.
- The retention theorem is an elementary injectivity consequence under its
  common-repair hypothesis; no priority claim is made. Neighboring zero-error
  information/quantum error-correction literature is recorded as abstract-level
  context only (`notes/necessary_fabric/stage1/prior_art/source_review.md`).
- No physical curvature, Lorentzian dimension, quantum reconstruction,
  quantum-gravity, agency, biological selection, or empirical evolutionary
  claim is made.

## Stage-1 artifacts

- Program / manuscript: `NECESSARY_FABRIC_PROGRAM.md`, `manuscript_necessary_fabric.md`
- Stage notes: `notes/necessary_fabric/stage1/{orientation.md,claims.tsv,theorem_map.tsv,report.md,STATUS.md,ASSUMPTIONS.md,evidence_record.md,discoveries.md}`
- Lane notes: `notes/necessary_fabric/stage1/lanes/{A_persistence,B_necessary_observer,C_emergence_lab,D_geometry_fabric,E_lifts_review,F_adversarial}.md`
- Source review: `notes/necessary_fabric/stage1/prior_art/source_review.md`
- Code and data: `experiments/necessary_fabric/stage1/{core.py,lane_a.py,lane_b.py,lane_c.py,lane_d.py,lane_e.py,lane_f.py,run_all.py,verifier.py,NecessaryFabricStage1.lean,data/raw.json,data/results.json,data/lab/...}`

## Next directions (open, not a frozen ladder)

1. Extend the operational class beyond finite deterministic local-event controls:
   infinite/asymptotic families, stochastic/partially specified transitions,
   adaptive causal networks, replacement/alternative encodings, and
   accumulation of organization.
2. Characterize observer-adaptive and policy-dependent repair: what resources or
   accessible distinctions are necessary or sufficient for retention injection
   beyond a single common open-loop repair word?
3. Compare cost models and intervention interfaces explicitly (event count vs
   other resource notions) rather than generalizing one model.
4. Test whether any shared-fabric response law (axioms B1–B3) is forced across
   kinds of organization, or whether the ring/star contrast is only a finite
   controlled boundary finding.
5. Continue the full-text prior-art reading debt and independent replication;
   formalize more load-bearing definitions/results in Lean where they bear on
   the conceptual question.
6. Treat Lorentzian, quantum, and gravitational lifts as conditional programs
   only after their listed extra axioms are supplied and independently checked.
