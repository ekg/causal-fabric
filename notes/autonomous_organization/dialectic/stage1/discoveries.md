# Stage 1 Discoveries — Autonomous Organization Dialectic (fourth auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Concrete corrected facts,
measurements, files and open questions for the fourth-auditor rework.
Governing vision: `DIRECTION.md`. The mandatory discovery note is
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
Read in full before this rework: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, the
fourth-auditor rejection in run.json, the rewritten fourth-rework
`orientation.md`, and current code/data/Lean/notes.

## Findings

- **Fourth-auditor blockers addressed.** Commit `0fbde4e6` was disapproved at
  `2026-12-31T13:58:23.165Z` (auditId
  `bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`). The auditor confirmed the four
  previous blockers were substantively addressed and raised three remaining
  blockers; all three are addressed in current code/data/Lean and notes.
  - **Adaptive recovery false interpretation corrected/refuted.** The previous
    statements that selected-witness adaptive recovery is one-step or that
    exhaustive recovery is harsher than the selected witness are false and
    removed/refuted. `selected_witness_damage_recovery(4)` for the selected
    optimal endpoint `[1,1,1,1,1,0,0,1,0,1]`: **7 active structure sites**
    (nodes 0-3; edges 01,12,23 at sites 4,7,9); **3 cost-1** repairs
    (`disrupt_node_1` -> `activate_01`, `disrupt_node_2` -> `activate_12`,
    `disrupt_node_3` -> `activate_23`); **3 cost-3** repairs
    (`disrupt_edge_01` -> `disrupt_node_1,bond_01,activate_01`;
    `disrupt_edge_12` -> `disrupt_node_2,bond_02,activate_02`;
    `disrupt_edge_23` -> `disrupt_node_3,bond_03,activate_03`); **1
    irrecoverable** `disrupt_node_0` -> `[0,1,1,1,1,0,0,1,0,1]`; profile
    `cost1=3,cost3=3,unrecoverable=1`, not one-step. Node 0 has no lower-index
    source; only `disrupt_node_0` writes node 0; every goal requires node 0
    active; exhaustive check over all 512 node-0-inactive states finds no
    activation event.
    `all_optimal_goal_endpoints_recovery(4)`: **6 distinct optimal endpoint
    states**, **142 optimal words** (1,6,15,15,15,90), every endpoint same
    3/3/1 profile, `profile_deviations=0`, `selected_witness_endpoint_index=0`.
    Exhaustive `all_reachable_goal_damage_recovery(4)`: **1024 reachable
    states** (full 1024), **38 reachable goal states** (edge-count distribution
    `{3:16,4:15,5:6,6:1}`), **296 damage cases**, histogram `{0:84,1:96,2:18,
    3:60,unrecoverable:38}`; all 38 unrecoverable are `disrupt_node_0`; max
    recoverable 3; `all_recover_in_1=false`. Cost3 example goal
    `[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` -> `[1,1,1,1,0,0,0,0,1,1]`,
    repair `[disrupt_node_1,bond_01,activate_01]`; cost2 example
    `disrupt_node_1` -> `[1,0,1,1,0,0,1,0,1,1]`, repair
    `[bond_01,activate_01]`; irrecoverable `disrupt_node_0` ->
    `[0,1,1,1,0,0,1,0,1,1]`. **A/B/C distinction:** A selected witness 5 active
    sites all cost 1, all-reachable path 137/25 (20 cost0,117 cost1), cycle
    240/44 (36,204), grid2x3 294/54 (44,250), star 0/vacuous, 0 >1/0
    unrecoverable, `all_recover_in_1=true` nonvacuous; B selected witness 5
    active sites all cost 1, path6 all-reachable 560/105 (120 cost0,387 cost1,
    53 >1 max3, 0 unrecoverable), cycle 610/34 >1, star 610/114, grid2x3
    660/20, all max3, `all_recover_in_1=false`; C differs from both with
    cost-3 bridge-edge repairs and irrecoverable sole-initial-node disruption,
    unlike A (no >1/unrecoverable) and B (selected all cost1, no
    irrecoverable). No harsher-than-selected claim; exhaustive per-goal
    recovery contains the same 3/3/1 profile at those endpoints. Recovery is
    to any goal-predicate state, not exact restoration.
  - **Scheduling dependence boundary added and carried question dispositioned.**
    `generational_organization.scheduling_dependence_study()`: path6 80
    enabled disruption-free length-5 words / 10 goal / 70 fail; cycle 256/26;
    star 0/1920; grid2x3 172/1040. Goal example
    `nucleate_1,grow_0,role_2,catalyze_3,role_4` -> `[2,2,3,2,3,0]`; failing
    same-budget word `nucleate_1,grow_0,grow_2,grow_3,grow_4` ->
    `[2,2,2,2,2,0]`. Legal six-event dead-end growth history
    `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`;
    `enabled_non_disruption_actions=[]`; `enabled_all_actions =
    [disrupt_0..disrupt_5]`; 5 same-length dead-end words (late permutations
    after `nucleate_1`). `existence_vs_schedule_independence`:
    `existential_local_formation=true`,
    `schedule_independent_organization=false`,
    `schedule_independence_claim_refuted=true`. `carried_question_disposition`
    for `notes/autonomous_organization/discoveries.md:34-36` has status
    `dispositioned_boundary_schedule_dependence`: results establish existential
    local formation under some legal schedules, not schedule-independent
    organization; future work redirects to schedule-dependence quantification.
    Frozen prior file untouched. Cross-family counts updated to **12 shared
    principles, 11 counterexamples, 7 tensions** (`tensions_resolved_scoped`;
    new counterexamples `schedule_dependence_path6_only_10_of_80_words_reach_goal`
    and `schedule_dead_end_all_scaffold_no_non_disruption_action`).
  - **Verification descriptions match implementation.** A/B all-reachable
    recovery: exact multi-source reverse BFS for every case; forward BFS only
    on selected `example_gt1_witnesses` (A 0 because 0 >1 cases; B up to 5
    selected examples), plus separate selected-witness final-state BFS;
    `exhaustive_forward_bfs_all_cases=false`; `selected_example_forward_bfs_
    count` 0 for A, 5 for B. C: reverse BFS all 296 cases plus exhaustive
    forward BFS all 296 (258 recoverable + 38 unrecoverable), 0 discrepancies,
    `exhaustive_forward_bfs_all_cases=true`,
    `forward_bfs_independent_check.passed=true`; selected endpoint (7 cases)
    and all 6 optimal endpoints (42 site cases) use exact forward BFS per site.
    `cross_family.recovery_verification_method` states A/B reverse BFS all
    cases + selected forward-BFS only, C reverse BFS all + exhaustive
    forward-BFS all, and no exhaustive independent forward-BFS across all
    families claimed. Prior report text claiming exhaustive independent
    forward-BFS across families is corrected.
- **Prior third-rework corrections preserved.** Admissible concrete
  condensation Lean semantics: `CondRuleTag` (`gather (threshold)`,
  `condense (threshold)`, `growCatalyst`, `organize`, `disrupt`), exact
  `condRule` matching `resource_condensation.py`, `CondAdmissible e := exists
  tag, e.rule = condRule tag`, `constantCatEvent_not_admissible` excluding the
  constant no-read `CAT` writer, `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`,
  `condensation_priming_lower_bound` (initial `{VAC,RAW}`, every word event
  admissible, `k>=1` final structure sites -> `k+1<=word.length`), witnesses
  `cond_rule_examples`, `cond_run_witness` path6
  `[RAW,VAC,RAW,VAC,VAC,VAC]` + `[gather_1,condense_1,grow_catalyst_2,
  organize_0]` -> `[ROLE,CAT,CAT,VAC,VAC,VAC]` (3 structures),
  `cond_admissible_witness`, `cond_init_witness`,
  `cond_disrupt_run_witness`, tight `condensation_witness_lower_bound
  (3+1<=4)`. Site-indexed adaptive theorem/binary witness:
  `adaptive_topology_spanning_lower_bound` with `nodeActive edgeActive : Fin
  nsites -> Q -> Bool`, disjoint `Nnodes`/`Nedges`, initial node-active<=1 and
  no edge-active, final all `Nnodes` and >=`Nnodes.card-1` edge-active ->
  `2*(Nnodes.card-1)<=word.length`; binary n=4 10-site witness `adaInit` node0
  only, `adaWord` `bond_01,activate_01,bond_12,activate_12,bond_23,
  activate_23`, decide premises, tight `2*(4-1)<=6`, `ada_witness_counts` 4
  nodes/3 edges/6 events. Richer node-colour encoding equivalence: 4
  node-colour sites alphabets 2/4/8/16, 22 actions, all
  `1024*22=22,528` state/action pairs match (enabled 12,544/disabled 9,984, 0
  discrepancies, changed histogram `{0:5888,1:6656}`, max1, goal discrepancies
  0, bijection true, encoded intact min6 same witness); separate edge-register
  sites not intrinsically necessary; earlier impossibility claim refuted.
  Supplied all-pairs potential interaction (`all_pairs_complete_supplied`)
  vs emergent active links (initial active links `[]`); no claim fixed graph
  topology/rule-index fully absent. Condensation cost boundary: classified
  `cost_model_boundary_delayed_projection` (independent false), projection
  VAC0->0, RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3; projected reachable states
  983/1217/1296/1296 path/cycle/star/grid, projected edges equal generational
  no-catalyze exactly 6661/8866/8788/9828, full generational extra catalyze
  edges 623/756/709/733, 28 profiles (27 nonempty) each +1, goal6 vs count-only
  5. Equal-cost savings A one (4/6 vs 5/7, matched6, no-op7), B two (4/7 vs
  6/9, matched7, no-op9), C one (5/7 vs 6/8, matched7, no-op8). Star6 no
  4-vertex simple path (count-only5; legal role-scaffold adjacency witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3
  `[1,0,3]`, chain4 None); grid2x3 no-catalyze 5 (`nucleate_1,grow_0,grow_3,
  role_2,role_4`, chain `[2,1,4,3]`); path6 no_catalyze7/no_grow5/
  role_scaffold_only5; symbolic relabeling invariant; scale `max(L,5)`/
  `n>=max(L,5)` 24/24 optimal, exact n6 BFS L4=5/L6=6, refutations
  L6n8/L8n9/L4n5; condensation organize old `[0,1,2]` raw permitted witness
  `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189 schedules use
  it, 189/189 optimal `k+r+1`, exact n6 BFS 2,3,4,5,6. Family C core: n=4
  1024 reachable states, intact6 witness, growth counts 1..7, prevented
  unreachable states1, removed8, bond_disabled2, activate_disabled16, initial
  node3 states2, causal accessibility initial activates [], bonds 01,02,03,
  no-bond states2 max1 node, zero-edge states16 no activate, connectivity
  counterexample `[1,1,1,1,1,1,0,1,0,0]`, scale n4..7 6/8/10/12, exact BFS n4
  min6 (155 explored)/n5 min8 (2048 explored), lower bound 2(n-1). Recovery
  A/B/C boundaries as above (A <=1, B >1 max3, C 38 irrecoverable/60 cost3;
  selected/all-optimal C 3/3/1).
- **Data/verification observed in this fourth rework.** raw sha256
  `274dcc821e2c36ac040138e764fd9f98f270fde3af0f4a798a7dcc05da08ef44`
  (695450 bytes), results sha256
  `da988fe45a791b62c90705c451af630dda48c71837c71b1b72cc70e20cd1a653`
  (312787 bytes); `results.data_files.raw.json` matches raw; summary records
  five Lean names, 12 shared/11 counterexamples/7 tensions keys, scheduling
  and recovery verification method. Direct recomputations all equal raw:
  scheduling (0.05s), selected recovery (0.0s), all optimal endpoints (8.11s),
  all reachable (0.26s), cross_family build (12.04s). `visualize.py --check
  --json` rc0 `ok=true`, 3 SVGs, `errors=[]`, raw sha `274dcc82...`,
  semantics `5a30e0bd...`, metadata `48e072aa...`. Read-only Lean compile +
  `#print axioms` rc0 (Lean sha unchanged `9764ee33...`):
  `first_writer_necessity` on `[propext, Quot.sound]`; other four on
  `[propext, Classical.choice, Quot.sound]`; forbidden tokens `[]`.
  Final-gates validation: verifier PASS rc0, 27 checks, 0 errors, **1080 tamper
  probes across 15 categories**, 0 tamper failures; pytest **10 passed**
  (272.22s); `check_stage1.py --json` PASS from repository root and `/tmp`
  (`overall=PASS`, `errors=[]`, Lean compile rc0, all five theorems
  axiom-clean, preservation baseline `5277dc49` only allowed dialectic
  prefixes plus the exact mandatory discovery note changed, frozen prior trees
  and root `claims.tsv` byte-identical); `manifest.json` regenerated over all
  30 required hashed files with `claim_count=11`, current `claim_sha256`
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
  (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6). Primary sources
  fetched/read directly in earlier rework; no direct prior art matching this
  finite construction found.

## Surprises

- **The adaptive selected-witness recovery profile itself is not one-step.**
  The earlier interpretation (selected witness one-step; exhaustive recovery
  harsher than selected witness) was false. The selected optimal adaptive
  endpoint and all six distinct optimal endpoints each have 3 cost-1 repairs,
  3 cost-3 bridge-edge repairs and 1 irrecoverable node-0 disruption
  (3/3/1, 0 deviations); exhaustive all-reachable recovery (38 goals/296
  cases) contains that same per-goal profile rather than being harsher. C's
  cost-3 bridge-edge repairs and irrecoverable sole-initial-node disruption
  distinguish it from A (all <=1) and B (selected all cost1, no
  irrecoverable).
- **Existential formation did not give schedule independence.** Only 10 of 80
  fully enabled disruption-free length-5 path6 schedules reach the alternating
  goal (70 fail), and a legal six-event growth history nucleates/grows
  scaffolds on all six sites and dead-ends at `[2,2,2,2,2,2]` with no
  non-disruption action enabled (only `disrupt_0..disrupt_5`; 5 such
  same-length dead-end words). The results establish existential local
  formation under chosen schedules, not schedule-independent organization;
  the carried scheduling question is dispositioned as a boundary and future
  work should quantify schedule dependence.
- **The earlier impossibility representation claim was simply false.** A
  site-local richer node-colour encoding packing own activity plus incoming
  edge bits at target endpoints reproduces all 22,528 state/action pairs with
  0 discrepancies and max 1 node colour changed; separate edge-register sites
  are not intrinsically necessary. Its all-pairs potential interaction index is
  supplied; only active links/topology emerge.
- **Both new Lean theorems needed non-vacuous semantics.** The universal
  every-`LocalEvent` condensation premise admitted a constant no-read
  structure writer and became inconsistent; the value-only adaptive predicates
  could not distinguish binary node vs edge activity in a state containing both
  0 and 1. Concrete admissible rules and site-indexed predicates plus positive
  witnesses (`cond_run_witness`, `ada_witness_counts`) repair both (preserved).
- **Condensation is a delayed projection of the non-catalyze generational core**
  (one extra priming event per non-empty profile, exact transition relation
  after hiding unchanged transitions), not a second independent mechanism; the
  adaptive topology-register world is the distinct second mechanism candidate
  with explicit supplied-potential/emergent-link and representation scope.
- **Equal-cost effects differ across families (A one, B two, C one); star6 has
  role0 adjacent to newly catalyzed scaffold3 yet no 4-vertex alternating chain
  (no 4-vertex simple path); grid2x3 reaches alternating goal in 5 without
  catalysis; condensation raw-organize transition is pervasive (141/189
  schedules); old `L+1` scale law failed at L>=6, corrected to `max(L,5)`.**

## Open questions

- **Schedule-dependence quantification (redirect from carried scheduling
  question):** what fractions/conditions of legal schedules reach organized
  goals, how to avoid all-scaffold dead ends, and what makes organization
  robust to scheduling? Stage 1 establishes only existential local formation
  and refutes schedule-independent organization for these finite worlds.
- Which structural necessities survive arbitrary local rule classes beyond the
  five Lean theorems (one-site-write first-writer/accumulation, two-value-
  predicate union, concrete admissible-rule condensation priming, site-indexed
  adaptive spanning)? General arbitrary-rule characterization remains open.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is there a general representation-invariance theorem for edge-register vs
  node-colour encodings? This encoding refutes intrinsic separate-register
  necessity for the declared adaptive world, but the general characterization
  is open.
- Are there universal repair rates? Explicitly no for studied B/C all-reachable
  cases and A star is vacuous; C's 38 irrecoverable node-0 disruptions and 60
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
