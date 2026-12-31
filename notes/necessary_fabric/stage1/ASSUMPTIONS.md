# Necessary Fabric Stage 1 Assumptions

Governing vision: `DIRECTION.md`; orientation `orientation.md`. All results are
finite exact computational statements or scoped formal statements; no physical,
quantum, gravitational, agency, selection, or empirical claim is made.

## A. Operational model and scope

- **A1 Finite local-event worlds.** A world has `n` sites over finite state
  values, named `LocalEvent` objects each reading listed sites and writing
  exactly one site; disabled event returns `None`. Histories are finite words of
  events/protocols; no primitive global clock/foliation/lattice/metric/dimension
  is assumed. Sites may include topology registers (adaptive causal network).
- **A2 Adaptive networks.** `AdaptiveNetworkSpec` maps directed pairs of signal
  sites to local register sites; register value `1` enables the directed causal
  link. Topology changes are local events writing registers; propagation events
  read registers. The active causal graph is therefore a function of evolving
  state. This is an exact structural model, not a fixed supplied graph.
- **A3 Observer/intervention interface.** Observer access is a read-site list
  and action alphabet; traces record initial projection, observations after
  successful actions, and terminal disabled-event marker while retaining prior
  observations. Interface bisimulation checks all finite words by finite product
  BFS; equivalently all adaptive/action-word strategies over that interface.
- **A4 Cost model.** Events have exact nonnegative rational/integer costs;
  protocol realization cost sums event costs + declared overhead. Lane B's
  weighted resource theorem allows any additive integer cost model with minimum
  event cost `cmin`; uniform event count is the specialization all costs 1.
  Costs are not global time. Direct/relay/cost comparisons are relative to the
  declared interfaces/models, not universal physical claims.
- **A5 Realization/representation layers.** Observable behavior/interventions,
  causal realization (events/dependencies/topology registers/realization cost)
  and geometric/other representation (operational-distance matrices, fixed
  supplied graph model, internal organization-relative geometry) are kept
  distinct. Lane D demonstrates a fixed model vs internal layer disagreement and
  full-interface observer witness; no claim that all observers are blind.

## B. Organization definitions and lanes

- **B1 Closure/recovery/repair.** `closed_internal`: all internal-reachable
  states satisfy the declared organization predicate.
  `recoverable_from_each_single_damage`: every applicable declared single damage
  from an organization state has a repair word within budget returning to an
  organization state. `max_repair_cost` is maximum exact repair cost over those
  records; damage-vacuous static control has `"0"`.
- **B2 Generativity.** `generative` requires a reachable state with a strictly
  larger active-role set than initial AND every applicable single damage from
  that expanded state has a repair word returning to a state containing the
  expanded role set. This separates static/noisy controls from expanded-role
  repair/growth.
- **B3 Periodic persistence.** `periodic_persistence_profile` finds a reachable
  cycle among organization states under internal actions; nontrivial periodicity
  means cycle length > 1. Lane A oscillator: marker site 1 held, site 0 toggled,
  cycle length 2.
- **B4 Functional replacement.** `functional_replacement_profile` finds a
  different state reachable by replacement actions that still satisfies the
  organization predicate and has the same declared functional role readout as
  initial. Lane A replacement witness `["set1"]` to `[1,1]`; this is functional
  persistence under a declared readout, not universal encoding equivalence.
- **B5 Accumulation.** `accumulation_profile` finds a longest path of internal
  actions with strictly expanding active-role sets; Lane A reproductive world
  yields `[0] -> [0,1] -> [0,1,2]` in two growth events.
- **B6 Lane B retention hypotheses.** The retention theorem is conditional on a
  finite deterministic local-event world, deterministic damage, a single common
  repair action word, a declared subset `S`, behavioral distinguishability over
  all finite observation-trace words, and behavioral or exact-state restoration
  on `S`. `Restores` is `∃ mid, runLocal (damage s) repair = some mid ∧ BehEq mid s`;
  `RestoresState` is exact-state restoration matching Python witness search.
  Hidden-label/state-dependent repair evades common-policy necessity (F3).
- **B7 Lane B resource hypotheses.** The generative resource lower bound holds
  for one-site-write local events: any history accumulating `k` new active roles
  has length >= `k`; under additive cost model with minimum event cost `cmin`
  cost >= `k*cmin`; per-site weighted bound sums minimum write costs of new
  active sites. Nonlocal multi-write broadcast violates it (boundary witness:
  1 event activates 2 new sites). Exact tight witnesses listed in raw/report.
- **B8 Lane C/C2 labs.** C1 is a 7/7 finite feature lab with generic query
  descriptions and separate `lab_observer.py`. C2 uses 25 public training worlds
  (5 fabrics × 5 train rule families) and 10 query worlds from held-out `xor` and
  `majority` rule families; public data contain transition tables only with
  generic ids (no rule/fabric/label words); separate stdlib-only
  `lab_observer_discovery.py` computes exact terminal-SCC core/max-support
  discoveries, commits before reveal; evaluator 10/10 persistent/generative/core/
  max exact, 0 mismatches. Finite-lab evidence only; not universal emergence.
- **B9 Lane D geometry.** Matched 8-signal-site fabrics, each nine local sites
  including one persistent flag site at index 8. Ring source-0 base
  `[0,1,2,3,4,5,6,7]`, shortcut `[0,1,2,3,1,2,3,4]`; sums 28->16 delta12,
  all-pairs 224->194 delta30, pair 0->4 4->1. Star hub 7->7 delta0; leaf1
  13->12 delta1, pair 1->2 2->1, all-pairs 98->97, diameter 2->2. Full-interface
  signal observer separates baseline/shortcut with witness `["short_forward"]`
  relation size 4; flag reading separates at empty word; restricted interface
  excluding `short_forward` is bisimilar relation size 24. Fixed supplied model
  0->4=4 vs internal organization-relative 1. Adaptive topology world edges
  `0->1,1->2,2->3` (+`0->2`) changes 0->3 distance `3->2->3` and removal restores
  initial state. No metric/curvature/dimension/universal geometry claim.
- **B10 Lane E lifts.** Five interfaces record explicit extra axioms A1–A4,
  B1–B3, C1–C3, D1–D4, E1–E2; all `claimed_this_stage=false`; source review
  abstract/metadata-level only, full-text theorem-label debt explicit.
- **B11 Adversarial lane F.** Six attacks F1–F6 preserved; F6 updated for full
  interface witness and fixed-model vs internal geometry. Refuted/scoped claims
  and disagreements retained; no universe-resemblance selection.

## C. Lean formalization assumptions

- **C1 Definitions.** Lean `LocalEvent`, `applyEvent`, `runLocal`, `outputTrace`
  (initial obs, per-successful-event obs, terminal disabled marker KEEPING prior
  observations; no duplicate final obs), `BehEq`, `Distinguishable`, `Restores`,
  `RestoresState`, `activeSites`, `activeCount`, `wordCost` match the declared
  Python semantics in structure. Python exact-state witness is an exact finite
  check over the two-state set `S`, not a literal instantiation of behavioral
  `Restores` over all possible local events.
- **C2 Axioms/imports.** Lean imports `Mathlib.Data.Fintype.Basic` and
  `Mathlib.Data.Finset.Card` for active-role cardinality. No `sorry`, `admit`,
  `native_decide`, `unsafe`, or custom `axiom`. `#print axioms`: three
  retention/correspondence declarations have no axioms; two resource bound
  theorems use standard Mathlib axioms `propext, Classical.choice, Quot.sound`.
- **C3 Imports/verification.** `verifier.py` is stdlib-only and imports no
  project module; `check_stage1.py` passes from repo root and `/tmp`; current
  verifier checks 9 categories / 61 tamper probes (10 tamper categories);
  pytest 13 passed; three accessible SVGs + metadata match raw semantics.

## D. Residual risks/open

Finite/asymptotic gap; conditional retention policy; local lower-bound
assumption; terminal-SCC discovery definition is one operational choice among
possible organization narratives; no universal geometry or physical lift claim.
Full-text prior-art theorem reading remains explicit debt.
