# Stage 1 Dispositions — Autonomous Organization Dialectic (fourth auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. The independent auditor disapproved
commit `0fbde4e6` (verdict `disapproved`,
`at=2026-12-31T13:58:23.165Z`, auditId
`bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). The auditor confirmed the four prior third-auditor
blockers were substantively addressed and identified three remaining blockers;
each fourth-auditor blocker, prior third/second/first auditor item,
carried-question item and agenda/seed item is disposed below with measured
evidence. Validation counts are scaffolding, not conceptual progress.

## Fourth-auditor rejection findings (all addressed)

1. **Adaptive recovery interpretation false — CORRECTED / REFUTED.** The prior
   `discoveries.md:149-153` and mandatory discovery note claimed selected-
   witness adaptive recovery was one-step and exhaustive recovery harsher than
   the selected witness. Those claims are removed/refuted. Current
   `adaptive_topology_organization.py`:
   - `selected_witness_damage_recovery(4)`: selected optimal endpoint
     `[1,1,1,1,1,0,0,1,0,1]`, **7 active structure sites** (nodes 0-3; edges
     01,12,23 at sites 4,7,9); `cost_histogram={'1':3,'3':3,'unrecoverable':1}`;
     3 cost-1 repairs (`disrupt_node_1` -> `activate_01`; `disrupt_node_2` ->
     `activate_12`; `disrupt_node_3` -> `activate_23`); 3 cost-3 repairs
     (`disrupt_edge_01` -> `disrupt_node_1,bond_01,activate_01`;
     `disrupt_edge_12` -> `disrupt_node_2,bond_02,activate_02`;
     `disrupt_edge_23` -> `disrupt_node_3,bond_03,activate_03`); 1
     irrecoverable `disrupt_node_0` -> `[0,1,1,1,1,0,0,1,0,1]`; profile
     `cost1=3,cost3=3,unrecoverable=1`; selected-witness recovery is not
     one-step. Node 0 has no lower-index source; only `disrupt_node_0` writes
     node 0; every goal requires node 0 active; exhaustive check over all 512
     node-0-inactive states finds no activation event.
   - `all_optimal_goal_endpoints_recovery(4)`: **6 distinct optimal endpoint
     states**, **142 optimal words** (counts 1,6,15,15,15,90); every endpoint
     has the same 3/3/1 profile, `profile_deviations=0`,
     `selected_witness_endpoint_index=0`.
   - Exhaustive `all_reachable_goal_damage_recovery(4)`: **1024 reachable
     states** (full 1024), **38 reachable goal states** (edge-count
     distribution `{3:16,4:15,5:6,6:1}`), **296 damage cases**, histogram
     `{0:84,1:96,2:18,3:60,unrecoverable:38}`; all 38 unrecoverable are
     `disrupt_node_0`; max recoverable 3; `all_recover_in_1=false`.
   - Explicit A/B/C distinction: A selected witness 5 active sites all cost 1
     and all-reachable path 137/25 (20 cost0,117 cost1), cycle 240/44
     (36,204), grid2x3 294/54 (44,250), star 0/vacuous, 0 >1, 0 unrecoverable,
     `all_recover_in_1=true` nonvacuous. B selected witness 5 active sites all
     cost 1; path6 all-reachable 560/105 (120 cost0, 387 cost1, 53 >1 max 3, 0
     unrecoverable), cycle 610/34 >1, star 610/114, grid2x3 660/20, all max 3,
     `all_recover_in_1=false`. C differs from both: cost-3 bridge-edge repairs
     and irrecoverable sole-initial-node disruption; no harsher-than-selected
     claim. Recovery is to any goal-predicate state, not exact restoration.
   - Report, STATUS, ASSUMPTIONS, evidence_record, claims, discoveries and the
     mandatory discovery note are updated; `prior_interpretation_refuted` in
     raw data records both false claims as false.
2. **Scheduling dependence undisposed — DISPOSED AS BOUNDARY / REFUTED.**
   `generational_organization.scheduling_dependence_study()` and
   `cross_family.scheduling_dependence`/`carried_question_dispositions`:
   - path6 enabled disruption-free length-5 words: 80 total, 10 goal, 70 fail;
     cycle 26/256; star 0/1920; grid2x3 172/1040. Goal example
     `nucleate_1,grow_0,role_2,catalyze_3,role_4` -> `[2,2,3,2,3,0]`; failing
     same-budget word `nucleate_1,grow_0,grow_2,grow_3,grow_4` ->
     `[2,2,2,2,2,0]`.
   - Legal six-event dead-end growth history
     `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`;
     `enabled_non_disruption_actions=[]`; `enabled_all_actions =
     [disrupt_0..disrupt_5]`; `dead_end_history_count_same_length=5`
     (permutations of `grow_0,grow_2,grow_3,grow_4,grow_5` after
     `nucleate_1`).
   - `existence_vs_schedule_independence`:
     `existential_local_formation=true`, `schedule_independent_organization=
     false`, `schedule_independence_claim_refuted=true`.
   - Carried question at `notes/autonomous_organization/discoveries.md:34-36`
     is explicitly dispositioned in `carried_question_dispositions` with
     status `dispositioned_boundary_schedule_dependence`: Stage-1 results
     establish existential local formation under some legal schedules, not
     schedule-independent organization; schedule independence is refuted by
     path6 10/80 and the legal all-scaffold dead-end history; future work is
     redirected to schedule-dependence quantification and adaptive/constrained
     settings. The frozen prior file was not edited.
   - Cross-family counts updated to **12 shared principles**, **11
     counterexamples**, **7 tension entries** (`tensions_resolved_scoped`:
     `autonomous_vs_supplied`, `cumulative_not_isolated`,
     `intact_prevented_removed`, `physical_lifts`,
     `rules_topology_representation_scale`, `scheduling_dependence_boundary`,
     `universal_necessity`); two new counterexamples record the path6 10/80
     boundary and the all-scaffold dead end.
3. **Verification descriptions overstated implementation — CORRECTED.**
   Report.md prior lines 425-430 and all notes/evidence/discovery text now
   match implementation:
   - Families A/B `all_reachable_goal_damage_recovery`: exact multi-source
     reverse BFS over the full finite product state space from all
     goal-predicate states for every case; forward BFS only on selected
     `example_gt1_witnesses` (d>1 selected examples, up to `example_limit=5`)
     plus separate selected-witness final-state active sites. A
     `selected_example_forward_bfs_count=0` (0 >1 cases); B count 5 on all four
     graphs; `verification_method.exhaustive_forward_bfs_all_cases=false`. No
     exhaustive all-case forward-BFS claim for A/B.
   - Family C `all_reachable_goal_damage_recovery`: reverse BFS exact for all
     296 cases plus exhaustive forward-BFS confirmation for all 296 (258
     recoverable + 38 unrecoverable), `exhaustive_forward_bfs_all_cases=true`,
     `forward_bfs_independent_check.passed=true` with 0 discrepancies. Selected
     endpoint profile (7 cases) and all six optimal endpoints (6 x 7 = 42
     cases) use exact forward BFS per site with repair witnesses verified.
   - `cross_family.recovery_verification_method` has
     `cross_family_statement`: "A/B all-reachable recovery: reverse BFS exact
     all cases plus forward BFS selected examples only; C: reverse BFS all
     cases plus exhaustive forward-BFS all cases. No exhaustive independent
     forward-BFS across all families is claimed." Family A/B
     `exhaustive_forward_bfs_all_cases=false` (selected counts 0 and 5);
     family C true (258 + 38). No claim of exhaustive independent forward-BFS
     across all families remains in any note.

## Prior third-auditor rejection findings (preserved unchanged)

1. **Vacuous condensation proof — RESOLVED (preserved).** Concrete
   `CondRuleTag`/`condRule`/`CondAdmissible` matching
   `resource_condensation.py`; `constantCatEvent_not_admissible`;
   `condRule_structure_write`/`admissible_structure_write_primed_or_neighbor`;
   `condensation_priming_lower_bound` with initial `{VAC,RAW}`, all word
   events admissible, `k>=1` final structure sites -> `k+1<=word.length`;
   nonvacuity/tightness witnesses `cond_rule_examples`, `cond_run_witness`
   (`[RAW,VAC,RAW,VAC,VAC,VAC]` + `[gather_1,condense_1,grow_catalyst_2,
   organize_0]` -> `[ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structures),
   `cond_admissible_witness`, `cond_init_witness`,
   `cond_disrupt_run_witness`, `condensation_witness_lower_bound 3+1<=4`.
2. **Adaptive proof cannot instantiate binary model — RESOLVED (preserved).**
   Site-indexed `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
   `Nnodes`/`Nedges`, initial node-active <=1 and no edge-active, final all
   `Nnodes` and >=`Nnodes.card-1` edge-active in `Nedges` ->
   `2*(Nnodes.card-1)<=length`; binary Bool n=4 10-site witness with `adaInit`
   node0 only, 6-event `adaWord`, decide-proved premises, tight
   `2*(4-1)<=6`, `ada_witness_counts`.
3. **Representation claim contradicted — CORRECTED (preserved).** Site-local
   richer node-colour encoding 4 sites alphabets 2/4/8/16, 22 actions, all
   22,528 state/action pairs match baseline (enabled 12,544/disabled 9,984, 0
   discrepancies, histogram `{0:5888,1:6656}`, max 1, goal discrepancies 0,
   bijection true, encoded intact min 6 same witness). Separate edge-register
   sites not intrinsically necessary; earlier impossibility claim refuted.
   `potential_interaction_structure=all_pairs_complete_supplied` is supplied;
   active links/topology emergent (initial active links `[]`); no claim fixed
   graph topology/rule-index fully absent.
4. **Adaptive recovery boundary — ADDED (preserved; interpretation corrected
   above).** All-reachable C 1024/38/296 histogram `{0:84,1:96,2:18,3:60,
   unrecoverable:38}`, all 38 node-0; A/B cross-family comparison; no universal
   repair claim.

## Prior second-auditor rework items (preserved)

- **Orientation — RETAINED.** `orientation.md` is the rewritten fourth-rework
  pre-work record citing `DIRECTION.md` and retaining the five required points;
  it is unaltered by this notes step.
- **Distinct approaches — RETAINED with representation qualification.** A
  role-catalyzed generational scaffold/role and C adaptive topology-register
  network are distinct candidates from the specific A/B baseline rule families;
  C's substantive structure is causal-accessibility enablement by autonomously
  formed active links, not intrinsic separate-register necessity; B is
  `cost_model_boundary_delayed_projection` (`independent_organizational_
  mechanism=false`), projection evidence 983/1217/1296/1296 states,
  6661/8866/8788/9828 projected edges, extra catalyze 623/756/709/733, 28
  profiles (27 nonempty) each +1, goal 6 vs 5.
- **Recovery overstated — RESOLVED and extended/corrected.** Selected-witness
  fields are witness-relative; all-reachable fields exact reverse BFS; A <=1
  (star vacuous), B path6 560/105 (387 cost1, 53 >1 max3, 120 cost0, 0
  unrecoverable; cycle 610/34, star 610/114, grid660/20, max3,
  `all_recover_in_1=false`), C 296/38 with 96 cost1, 18 cost2, 60 cost3, 38
  irrecoverable node-0, selected/all-optimal 3/3/1; no universal repair claim.
  Verification scopes corrected as above.
- **Formalization gap — RESOLVED for five exact declarations.** Lean file
  unchanged sha256 `9764ee33...`; compile/axioms observed rc0 in this rework;
  `theorem_map.tsv` five exact rows unchanged; results summary records all
  five names.
- **Numerical inconsistency — RESOLVED.** Equal-cost savings A one (4/6 vs
  5/7), B two (4/7 vs 6/9), C one (5/7 vs 6/8); no-op totals 7/9/8 equal
  removed totals.

## Prior first-auditor and reviewer corrections (preserved)

- Checker preservation allowlist retained; only
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
  allowed in preservation checks; final checker run by final-gates worker from
  repository root and `/tmp` (both PASS).
- Star obstruction retained: no 4-vertex simple path; legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3
  `[1,0,3]`, chain4 None; count-only 5.
- Grid no-catalyze boundary retained: grid2x3 5 events without catalysis
  (`nucleate_1,grow_0,grow_3,role_2,role_4`, chain `[2,1,4,3]`); path6
  no-catalyze 7 vs 5 is separate cost saving.
- Equal-cost controls retained: A 4/6 vs 5/7, B 4/7 vs 6/9, C 5/7 vs 6/8;
  matched budgets 6/7/7 true/false; no-op 7/9/8.
- Condensation organize rule retained: old states 0/1/2, raw 1 permitted,
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, disabled if raw
  organize forbidden, 141/189 schedules use it.
- Corrected generational scale law retained: `max(L,5)`/`n>=max(L,5)`, 24/24
  optimal, exact n6 BFS L4=5/L6=6, counterexamples L6n8/L8n9/L4n5.
- Direct cross-family synthesis retained and refreshed: direct
  `cross_family.build_study()==raw.cross_family`; 12 shared, 11
  counterexamples, 7 tensions; `recovery_verification_method` and
  `carried_question_dispositions` present.

## Carried question disposition (explicit)

| source | carried question | disposition | future redirect |
|---|---|---|---|
| `notes/autonomous_organization/discoveries.md:34-36` | Whether local self-assembly + cumulative role/scaffold growth transfers to asynchronous concurrent scheduling, adaptive graph topologies and resource-constrained distributed systems; planned next work under revised agenda. | `dispositioned_boundary_schedule_dependence`: Stage-1 exact results establish existential local formation under some legal schedules, not schedule-independent organization; schedule independence refuted by path6 10/80 goal-word count and legal all-scaffold dead-end history. `schedule_independent_claim_refuted=true`. | Quantify schedule dependence (fractions/conditions of schedules that reach goal; dead-end avoidance; schedule-robust organization), and separately treat adaptive graph topologies and resource-constrained distributed systems as next-stage work. |

The frozen prior `notes/autonomous_organization/discoveries.md` file was not
edited; the disposition is recorded in current Stage-1 code/data/notes.

## Agenda and seed dispositions

- **Autonomous formation without supply/install — QUALIFIED IN DECLARED
  WORLDS.** A starts from raw monomers; C starts with only node 0 active and all
  edge registers off; B data kept as delayed projection boundary. C declares
  all-pairs complete potential interaction index as supplied specialization;
  active links/topology emergent; no claim fixed graph topology/rule-index
  fully absent.
- **Intact/prevented/removed with equal-cost controls — RESOLVED with
  boundaries.** A path/cycle/grid2x3 intact 5, prevented unreachable, removed
  total 7, matched budget 5 fails; C n=4 intact 6, prevented unreachable,
  removed total 8; B intact 6, prevented unreachable, removed 9; equal-cost
  saves 1/2/1, matched-budget true/false, no-op 7/9/8; star generational
  boundary recorded.
- **Cumulative organization (not static/noisy/isolated) — RESOLVED in scope.**
  A path growth 0->5 strictly cumulative ending alternating chain `[1,2,3,4]`;
  C active node+edge counts 1->7 strictly cumulative, final connected spanning
  goal; B data retained as delayed projection. Recovery qualified by exact
  A/B/C all-reachable boundaries (A <=1; B >1; C 38 irrecoverable/60 cost3;
  selected/all-optimal C 3/3/1).
- **Genuinely distinct mechanisms — RESOLVED with qualified representation.**
  A and C independent candidates distinct from specific baseline rule families;
  C node-colour encoding equivalent (22,528 pairs), separate edge registers not
  intrinsically necessary; B not counted as independent mechanism.
- **Rule/topology/representation/scale — PARTIALLY SCOPED.** Generational
  variants/topology/relabeling/max(L,5); condensation variants/topology/189
  k+r+1 schedules/raw-organize; adaptive bond/activate disabled, oriented-bond
  boundary, connectivity counterexample, scale n=4..7 2(n-1), exact n4/n5 BFS,
  node-colour equivalence, supplied potential index vs emergent links; general
  all-rule/infinite/stochastic claims open.
- **Scheduling dependence — NEW FOURTH-REWORK BOUNDARY.** Path6 10/80 goal
  words; cycle 26/256; star 0/1920; grid2x3 172/1040; legal all-scaffold
  dead-end history with 5 same-length words and enabled non-disruption
  actions `[]`; `existential_local_formation=true`,
  `schedule_independent_organization=false`; carried scheduling question
  dispositioned and redirected to quantification.
- **Lean necessity — RESOLVED for five declarations, SCOPED.** All five
  compile/axiom-check; condensation concrete admissible rules + witnesses;
  adaptive site-indexed predicates + binary witness; family-specific transition
  rules beyond concrete admissible rules/site-indexed spanning remain carried
  by exact BFS/counterexamples.
- **Counterexamples — RECORDED (11 in cross-family).** Generational star path
  obstruction, grid no-catalyze adjacency, path6 no-catalyze 7, no-grow/role-
  only 5, L6n8/L8n9/L4n5 scale refutations; condensation threshold1/3,
  no-grow, no-organize, raw-organize boundary, preserved parent direct_raw
  cited AA-06/autonomy_worlds.py:275-282; adaptive bond/activate disabled,
  oriented-bond, connectivity counterexample, disruption-erases-edge, separate
  edge registers not intrinsically necessary, adaptive node-0 irrecoverable,
  adaptive bridge-edge cost-3; scheduling path6 10/80 and all-scaffold dead end.
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, curvature, quantum, gravity, agency or selection claim; finite
  deterministic local-event worlds only; low-diameter topology not equated with
  dimension.
- **No single scalar / success criteria — RESOLVED in scope.** Cumulative
  growth, alternating chain, connected spanning goal, equal-cost structural
  controls, causal accessibility, exact A/B/C recovery boundaries and schedule-
  dependence boundary prevent static/noisy/prefix-cost/count-only/single-
  schedule proxies; counts of probes/schedules/theorems/tests are scaffolding.
- **Final gate state — PASS (fourth-rework final gates complete).**
  Code/data/Leans/visualizations updated by implementation worker;
  verifier/tests/checker refreshed by verifier worker (final hashes
  `verifier.py` `6bfa976e...`, `test_stage1_contract.py` `71614325...`,
  `check_stage1.py` `c610aff9...`); `manifest.json` regenerated by final-gates
  worker over all 30 required hashed files with exact sha256, `claim_count=11`,
  current `claim_sha256`
  `2044d50d3a316084bbaa3127109ce381e11f7a8b4f73c4080f8cdd19587e33a8`, five
  theorem names and verifier tamper floor 1080/15. Final gates PASS: verifier
  PASS rc0 27 checks/0 errors/1080 probes/15 categories/0 failures; pytest 10
  passed (272.22s); visualize ok=true/3 SVGs; checker PASS from repository root
  and `/tmp` with Lean compile rc0 and all five theorems axiom-clean;
  preservation baseline `5277dc49` only allowed dialectic prefixes plus exact
  discovery note changed, frozen prior trees and root `claims.tsv`
  byte-identical. All final gates 100% PASS (0 errors/0 failures). Prior
  third-rework gate results retained as historical.

## Files written by notes/final-gates steps

`notes/autonomous_organization/dialectic/stage1/{dispositions.md,report.md,
STATUS.md,ASSUMPTIONS.md,evidence_record.md,claims.tsv,discoveries.md}` and
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
`orientation.md` and `theorem_map.tsv` retained unchanged; no code, data, Lean,
visualizations, verifier, tests, checker or prior files edited by the
notes/final-gates workers. `manifest.json` regenerated by the final-gates
worker over the final required artifacts.
