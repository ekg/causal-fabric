# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic,
fourth auditor rework. Notes:
`notes/autonomous_organization/dialectic/stage1/`. The independent auditor
disapproved commit `0fbde4e6` at `2026-12-31T13:58:23.165Z` (auditId
`bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`); the auditor confirmed the four prior
third-auditor blockers were substantively addressed and raised three remaining
blockers, all addressed in the current fourth-rework artifacts. Implementation
worker updated code/data/visualizations; the documentation worker wrote the
permitted Stage-1 notes and this discovery note; the verifier worker refreshed
verifier/tests/checker; and the final-gates worker regenerated `manifest.json`
over the final files and ran final gates from repository root and `/tmp` (all
PASS). No code, data, Lean, visualizations, verifier, tests, checker or prior
files were edited by the notes/final-gates workers.

## Findings

- **Adaptive recovery interpretation corrected/refuted.** The earlier claims
  that selected-witness adaptive recovery is one-step and that exhaustive
  recovery is harsher than the selected witness are false and removed/refuted.
  `selected_witness_damage_recovery(4)` for selected optimal endpoint
  `[1,1,1,1,1,0,0,1,0,1]`: 7 active structure sites (nodes 0-3; edges 01,12,23
  at sites 4,7,9), 3 cost-1 (`disrupt_node_1` -> `activate_01`,
  `disrupt_node_2` -> `activate_12`, `disrupt_node_3` -> `activate_23`), 3
  cost-3 (`disrupt_edge_01` -> `disrupt_node_1,bond_01,activate_01`;
  `disrupt_edge_12` -> `disrupt_node_2,bond_02,activate_02`;
  `disrupt_edge_23` -> `disrupt_node_3,bond_03,activate_03`), 1 irrecoverable
  (`disrupt_node_0` -> `[0,1,1,1,1,0,0,1,0,1]`); profile
  `cost1=3,cost3=3,unrecoverable=1`; not one-step. Node 0 has no lower-index
  source; only `disrupt_node_0` writes node 0; exhaustive check over 512
  node-0-inactive states finds no activation event. `all_optimal_goal_endpoints_
  recovery(4)`: 6 distinct optimal endpoint states, 142 optimal words
  (1,6,15,15,15,90), every endpoint same 3/3/1 profile, profile_deviations=0,
  selected_witness_endpoint_index=0. Exhaustive
  `all_reachable_goal_damage_recovery(4)`: 1024 reachable states (full 1024),
  38 reachable goal states (edge-count distribution `{3:16,4:15,5:6,6:1}`),
  296 cases, histogram `{0:84,1:96,2:18,3:60,unrecoverable:38}`; all 38
  unrecoverable are `disrupt_node_0`; max recoverable 3; all_recover_in_1
  false. Explicit A/B/C distinction: A selected witness 5 active sites all
  cost 1; all-reachable path 137/25 (20 cost0,117 cost1), cycle 240/44
  (36,204), grid2x3 294/54 (44,250), star 0/vacuous, 0 >1, 0 unrecoverable,
  all_recover_in_1 true nonvacuous. B selected witness 5 active sites all cost
  1; path6 all-reachable 560/105 (120 cost0,387 cost1,53 >1 max 3, 0
  unrecoverable), cycle 610/34 >1, star 610/114, grid2x3 660/20, all max 3,
  all_recover_in_1 false. C differs from both with cost-3 bridge-edge repairs
  and irrecoverable sole-initial-node disruption, unlike A (all <=1) and B
  (selected all cost 1, no irrecoverable); no harsher-than-selected claim
  (exhaustive per-goal recovery contains same 3/3/1 profile). Recovery is to
  any goal-predicate state, not exact restoration.
- **Scheduling dependence boundary added and carried question dispositioned.**
  `generational_organization.scheduling_dependence_study()`: path6 80 enabled
  disruption-free length-5 words / 10 goal / 70 fail; cycle 26/256; star
  0/1920; grid2x3 172/1040. Path6 goal example
  `nucleate_1,grow_0,role_2,catalyze_3,role_4` -> `[2,2,3,2,3,0]`; failing
  same-budget word `nucleate_1,grow_0,grow_2,grow_3,grow_4` ->
  `[2,2,2,2,2,0]`. Legal six-event disruption-free dead-end growth history
  `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`;
  enabled_non_disruption_actions `[]`; enabled_all_actions
  `[disrupt_0..disrupt_5]`; 5 same-length dead-end words (late permutations
  after `nucleate_1`). `existence_vs_schedule_independence`:
  `existential_local_formation=true`, `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`. `carried_question_disposition`
  for `notes/autonomous_organization/discoveries.md:34-36` has status
  `dispositioned_boundary_schedule_dependence`: Stage-1 results establish
  existential local formation under some legal schedules, not schedule-
  independent organization; future work redirects to schedule-dependence
  quantification. Frozen prior file untouched. Cross-family counts now 12
  shared principles, 11 counterexamples, 7 tensions entries
  (`tensions_resolved_scoped`; new counterexamples
  `schedule_dependence_path6_only_10_of_80_words_reach_goal`,
  `schedule_dead_end_all_scaffold_no_non_disruption_action`).
- **Verification descriptions match implementation.** A/B all-reachable
  recovery uses exact multi-source reverse BFS for every case plus forward BFS
  only on selected `example_gt1_witnesses` (A 0 because 0 >1 cases; B up to 5
  selected examples), plus separate selected-witness final-state BFS;
  `exhaustive_forward_bfs_all_cases=false`, selected counts 0/5. C uses reverse
  BFS all 296 cases plus exhaustive forward BFS all 296 (258 recoverable + 38
  unrecoverable), 0 discrepancies, `exhaustive_forward_bfs_all_cases=true`,
  `forward_bfs_independent_check.passed=true`; selected endpoint (7 cases) and
  all 6 optimal endpoints (42 site cases) use exact forward BFS per site.
  `cross_family.recovery_verification_method` states A/B reverse BFS all cases
  + selected forward BFS only, C reverse BFS all + exhaustive forward BFS all,
  and no exhaustive independent forward-BFS across all families claimed. Prior
  description claiming exhaustive independent forward-BFS across families is
  corrected everywhere.
- **Prior third-rework corrections preserved.** Concrete admissible
  condensation Lean rules/witnesses (`CondRuleTag` gather/condense/growCatalyst/
  organize/disrupt; exact `condRule`; `CondAdmissible`;
  `constantCatEvent_not_admissible`; `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`;
  `condensation_priming_lower_bound` initial `{VAC,RAW}`, admissible events,
  `k>=1` final structures -> `k+1<=length`; `cond_rule_examples`,
  `cond_run_witness` path6 `[RAW,VAC,RAW,VAC,VAC,VAC]` +
  `[gather_1,condense_1,grow_catalyst_2,organize_0]` ->
  `[ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structures; `cond_admissible_witness`,
  `cond_init_witness`, `cond_disrupt_run_witness`, tight
  `condensation_witness_lower_bound 3+1<=4`); site-indexed adaptive theorem and
  binary witness (`adaptive_topology_spanning_lower_bound`; 10-site n=4 Bool
  `adaInit`/`adaWord`; decide premises; tight `2*(4-1)<=6`;
  `ada_witness_counts`); richer node-colour encoding equivalence (4 sites
  alphabets 2/4/8/16, 22 actions, 22,528 pairs, enabled 12,544/disabled 9,984,
  0 discrepancies, histogram `{0:5888,1:6656}`, max 1, goal discrepancies 0,
  bijection true, encoded intact min 6 same witness; separate edge registers
  not intrinsically necessary; earlier impossibility claim refuted); supplied
  all-pairs potential interaction (`all_pairs_complete_supplied`) vs emergent
  active links (initial `[]`); condensation cost boundary
  (`cost_model_boundary_delayed_projection`, projection 983/1217/1296/1296
  states, projected edges 6661/8866/8788/9828, extra catalyze 623/756/709/733,
  28 profiles/27 nonempty each +1, goal 6 vs 5); equal-cost A 1/B 2/C 1;
  star/grid/scale/organize and recovery A/B/C core boundaries as in
  notes/report.
- **Final-gates validation observed and PASS.** Direct recomputations equal
  current raw: scheduling (0.05s), selected recovery (0.0s), all optimal
  endpoints (8.11s), all reachable (0.26s), cross_family build (12.04s).
  visualizer check rc0 ok=true/3 SVGs/errors=[]; read-only Lean compile +
  axioms rc0 (unchanged Lean sha `9764ee33...`; `first_writer_necessity` on
  `[propext, Quot.sound]`, other four on `[propext, Classical.choice,
  Quot.sound]`, forbidden tokens `[]`). Final-gates validation: verifier PASS
  rc0, 27 checks, 0 errors, **1080 tamper probes across 15 categories**, 0
  tamper failures; pytest **10 passed** (272.22s); `check_stage1.py --json`
  PASS from repository root and `/tmp` (`overall=PASS`, `errors=[]`, Lean
  compile rc0, all five theorems axiom-clean, preservation baseline `5277dc49`
  only allowed dialectic prefixes plus the exact mandatory discovery note
  changed, frozen prior trees and root `claims.tsv` byte-identical);
  `manifest.json` regenerated over all 30 required hashed files with
  `claim_count=11`, current `claim_sha256`
  `2044d50d3a316084bbaa3127109ce381e11f7a8b4f73c4080f8cdd19587e33a8`, five
  Lean theorem names in exact order, and `verifier_tamper_floor`
  `{"total":1080,"categories":15}`. All final gates 100% PASS (0 errors/0
  failures); five Lean theorem names synchronized across
  verifier/checker/manifest/theorem_map/results summary. Prior third-rework gate observations
  (verifier 23 checks/940 probes/14 categories, pytest 9 passed, checker PASS
  at `0fbde4e6`) remain historical only.
- **Prior art (context only; no novelty claim).** Hordijk/Hein/Steel (2010,
  *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F/RAF
  definitions (necessary not sufficient for life); Gravner/Griffeath (1998,
  *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq.
  (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6); primary sources
  read directly; no direct prior art matching this finite construction.

## Surprises

- The adaptive selected-witness endpoint itself is not one-step: selected and
  all six optimal endpoints have 3 cost-1, 3 cost-3 and 1 irrecoverable node-0
  disruption (3/3/1, 0 deviations), and exhaustive all-reachable recovery (38
  goals/296 cases) contains that profile rather than being harsher. The old
  one-step/harsher interpretation was false. C's bridge-edge cost-3 repairs and
  irrecoverable sole-initial-node disruption distinguish it from A and B.
- Existential local formation does not give schedule-independent organization:
  only 10/80 path6 enabled disruption-free length-5 schedules reach the
  alternating goal (70 fail), and a legal six-event growth history dead-ends in
  all scaffolds `[2,2,2,2,2,2]` with no non-disruption action enabled (only
  `disrupt_0..disrupt_5`; 5 such same-length words). The carried scheduling
  question is dispositioned as a boundary and redirected to schedule-dependence
  quantification.
- The earlier node-colour impossibility claim was false: a site-local richer
  node-colour encoding packing activity plus incoming edge bits at target
  endpoints reproduces all 22,528 state/action pairs with 0 discrepancies and
  max 1 node colour changed; separate edge-register sites are not intrinsically
  necessary, and its all-pairs potential interaction index is supplied while
  active links emerge.
- Both Lean theorems required semantic repair before they said anything about
  their models: concrete admissible condensation rules and site-indexed
  adaptive predicates plus positive witnesses (`cond_run_witness`,
  `ada_witness_counts`) avoid vacuous/inconsistent premises (preserved).
- Condensation is a delayed projection of the non-catalyze generational core
  (one extra priming event per non-empty profile; exact transition relation
  after hiding unchanged transitions), not an independent second mechanism;
  the adaptive topology-register world is the distinct second candidate with
  explicit supplied-potential/emergent-link and representation scope.
- Equal-cost effects differ (A one, B two, C one); star6 has role0 adjacent to
  newly catalyzed scaffold3 but no 4-vertex simple path; grid2x3 reaches
  alternating goal in 5 without catalysis; condensation raw-organize is
  pervasive (141/189 schedules); old `L+1` law failed at L>=6, corrected to
  `max(L,5)`.

## Open questions

- Schedule-dependence quantification: what fractions/conditions of legal
  schedules reach organized goals, how to avoid all-scaffold dead ends, and
  what makes organization robust to scheduling? Stage 1 establishes only
  existential local formation and refutes schedule-independent organization
  for these finite worlds; future stage should quantify this.
- Which structural necessities survive arbitrary local rule classes beyond the
  five Lean theorems (one-site-write first-writer/accumulation, two-value-
  predicate union, concrete admissible-rule condensation priming, site-indexed
  adaptive spanning)? General rule-class characterization open.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- General representation-invariance characterization of edge-register vs
  node-colour encodings remains open (this encoding refutes intrinsic
  separate-register necessity for the declared adaptive world).
- Are there universal repair rates? Explicitly no for studied B/C all-reachable
  cases and A star vacuous; C's 38 irrecoverable node-0 disruptions and 60
  cost-3 bridge-edge repairs remain rule-specific; general repair-law
  characterization open.
- Is alternation/generation (not merely counts or final adjacency) required for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar or count target?
- What other topology-register mechanisms and observer-relative discovery
  experiments test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All general/stochastic/infinite/
  physical lifts remain unclaimed.
