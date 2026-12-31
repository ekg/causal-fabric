# Stage 1 Evidence Record — Autonomous Organization Dialectic (fourth auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing reads performed first:
`AGENTS.md`, `DIRECTION.md` (in full), `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, the fourth-auditor report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`, the rewritten
fourth-rework orientation and current stage1 code/data/Lean/visualizer/notes.

**Audit source note.** The fourth disapproval is in `run.json`
(`stages[0].audit`): verdict `disapproved`,
`at=2026-12-31T13:58:23.165Z`, auditId
`bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`, provider `openai-codex/gpt-6.3-astra`,
on commit `0fbde4e6`. The auditor reproduced the stored studies, checked the
revised Lean proofs/operational witnesses, passed the nine contract-test
functions and confirmed the four prior blockers were substantively addressed,
but reported three remaining blockers (adaptive recovery interpretation,
undisposed scheduling dependence, overstated verification descriptions). Earlier
disapprovals were the third at `2026-12-31T12:47:25.735Z` (auditId
`eb287de8-666e-4886-8feb-4d41c247c53f`, commit `0305b9a0`), second at
`2026-12-31T11:27:30.917Z` (auditId
`5f14297d-f5b4-4f57-a2fe-cde658fa612c`, commit `77d76113`) and first at
`2026-12-31T10:47:53.728Z` (auditId
`07812db8-fb5e-49a4-92e8-479ecd88be03`, commit `6aa4133b`).

Implementation worker updated code/data/visualizations in this fourth rework;
the documentation worker wrote the permitted Stage-1 notes
(`orientation.md` was rewritten fourth-rework pre-work and retained
unchanged; report, STATUS, ASSUMPTIONS, dispositions, evidence_record, claims,
discoveries updated) and the mandatory discovery note; the verifier worker
refreshed verifier/tests/checker; and the final-gates worker regenerated
`manifest.json` over the final files and ran final gates from repository root
and `/tmp` (all PASS).

## Artifacts inspected (current hashes observed in this fourth rework)

| path | sha256 | size / notes |
|---|---|---|
| `experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py` | `1b8b6293515dc6ff7418540010b184567949aed303e3d46cbcef340751a89712` | 100089 bytes; Family C, node-colour encoding, selected/all-optimal/all-reachable recovery, verification_method |
| `experiments/autonomous_organization/dialectic/stage1/cross_family.py` | `071a134d5038fe7bb53abae6a0c23bb0902e63ecf0b62a2a0552eba30b73543f` | 81284 bytes; 12 shared principles, 11 counterexamples, 7 tensions, scheduling, recovery verification method, carried dispositions |
| `experiments/autonomous_organization/dialectic/stage1/generational_organization.py` | `5172ecca16b5f75140e92d95e76a269cf47d2f92ad54b598d4fd4e8d8f3a9c79` | 60062 bytes; Family A plus scheduling_dependence_study |
| `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py` | `142d181bf83f396eef8dbeb520502243cbf3776046445cf49fb67976a3161c3d` | 28492 bytes; Family B delayed-projection boundary, A/B verification_method |
| `experiments/autonomous_organization/dialectic/stage1/run_all.py` | `c21359ba15235a344ab646d214e188c9b2939da03956a88d58dd0452ad490a72` | 27336 bytes; summaries for selected/all-optimal recovery, scheduling, carried dispositions, recovery verification method |
| `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean` | `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0` | 39410 bytes; unchanged; five theorems/witnesses |
| `experiments/autonomous_organization/dialectic/stage1/visualize.py` | `52e2e1f0308cf5dd879af48fe9983a188e3e19acbcef018b9f9863cf27bfb88f` | 114676 bytes; 3 SVGs/metadata semantics |
| `experiments/autonomous_organization/dialectic/stage1/data/raw.json` | `274dcc821e2c36ac040138e764fd9f98f270fde3af0f4a798a7dcc05da08ef44` | 695450 bytes; schema `autonomous_dialectic_stage1_v1` |
| `experiments/autonomous_organization/dialectic/stage1/data/results.json` | `da988fe45a791b62c90705c451af630dda48c71837c71b1b72cc70e20cd1a653` | 312787 bytes; schema `autonomous_dialectic_stage1_results_v1`; data_files.raw.json equals raw; summary records 12/11/7 and five Lean names |
| `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json` | `48e072aa64aa0043464b3651768adceb4c3b87fbc8713fc7cf1dce93deb11a4e` | 2030876 bytes; raw_sha256 equals current raw; 3 SVGs |
| `notes/autonomous_organization/dialectic/stage1/visualizations/generational_growth.svg` | `4b001bdc79b56c3d29b03258364dda84fb152e9b68c4a0c9629f439161453e8d` | 77433 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/family_comparison.svg` | `36c508b505bb98a8f2bb04a109d96629b2bfaf70ec5ac1815e92e466a04f6199` | 438935 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/rule_scale_boundaries.svg` | `114fa5902b82159dd9e775495b355a97b1abe1e418fd5f798e893e3d5a699291` | 126367 bytes |

Gate files and manifest (fourth-rework final state): `verifier.py` sha256
`6bfa976e79d13b538236bff54a5917e17a8ba593f9495a66b9d5a4e252b8f99d`
(493688 bytes), `check_stage1.py`
`c610aff9e67d98a99f72006dc2fbb2226b15e37ac4fb3a3d20e6d74445676eb3`
(25037 bytes), `test_stage1_contract.py`
`716143258db29ad21b7726a3e7b89b6f4bbd40d47e22ec78379261d9a2c7c288`
(101819 bytes). `manifest.json` regenerated by the final-gates worker over all
30 required hashed files (10 code/Lean including
`adaptive_topology_organization.py`, 2 data, 9 notes, 4 visualization files,
4 root governance docs including `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`, plus the mandatory discovery note) with
exact sha256 hashes, `claim_count=11`, current `claim_sha256`
`2044d50d3a316084bbaa3127109ce381e11f7a8b4f73c4080f8cdd19587e33a8`, five
Lean theorem names in exact order, and `verifier_tamper_floor`
`{"total":1080,"categories":15}`. `orientation.md` current sha256
`1d17b4c977c559dfbc27c0660de98303e8642c370ead2e6ec9abde14bb121bf2`
(retained unchanged); `theorem_map.tsv` current sha256
`4cd6c805fbf18d01edb2f235e84aab02ac4e877876665d877241da66310553a4`
(unchanged five rows). Root docs at inspection: `AGENTS.md`
`8569c5da...`, `DIRECTION.md` `7f096e18...`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`
`8569c5da...`, `DIRECTION.md` `7f096e18...`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`
`93997464...`, `manuscript_necessary_fabric.md` `c2507d07...`.

## Evidence for every fourth-auditor blocker

### 1. Adaptive recovery false interpretation corrected

Current code/data fields in `adaptive_topology_organization.py` and
`data/raw.json`:

- `selected_witness_damage_recovery(4)`:
  `active_structure_site_count=7`,
  `active_structure_sites={nodes:[0,1,2,3], edges:["01","12","23"],
  edge_site_indices:[4,7,9]}`, `witness_final_state=[1,1,1,1,1,0,0,1,0,1]`,
  `witness_word=["bond_01","activate_01","bond_12","activate_12","bond_23",
  "activate_23"]`, `witness_final_is_goal=true`,
  `cost_histogram={"1":3,"3":3,"unrecoverable":1}`,
  `profile_signature="cost1=3,cost3=3,unrecoverable=1"`.
  Cost-1: `disrupt_node_1` -> `activate_01`; `disrupt_node_2` ->
  `activate_12`; `disrupt_node_3` -> `activate_23`. Cost-3:
  `disrupt_edge_01` -> `disrupt_node_1,bond_01,activate_01`;
  `disrupt_edge_12` -> `disrupt_node_2,bond_02,activate_02`;
  `disrupt_edge_23` -> `disrupt_node_3,bond_03,activate_03`. Irrecoverable:
  `disrupt_node_0` -> damaged `[0,1,1,1,1,0,0,1,0,1]`.
  `prior_interpretation_refuted = {selected_witness_adaptive_recovery_is_one_step:
  false, exhaustive_recovery_harsher_than_selected_witness: false}`.
  `verification_method`: forward BFS from each of 7 damaged active-structure
  states, repair witnesses verified by `run_word`;
  `exhaustive_forward_bfs_for_selected_profile=true`.
- `all_optimal_goal_endpoints_recovery(4)`:
  `distinct_optimal_endpoint_states=6`, `total_optimal_words=142`,
  endpoint word counts `[1,6,15,15,15,90]`, `profile_deviations=0`,
  `distinct_profile_signatures=["cost1=3,cost3=3,unrecoverable=1"]`,
  `profile_histogram={"cost1=3,cost3=3,unrecoverable=1":6}`,
  `selected_witness_endpoint_index=0`,
  `selected_witness_endpoint_in_optimal_endpoints=true`,
  `all_endpoints_have_3_cost1_3_cost3_1_irrecoverable=true`,
  `verification_method`: 6 endpoints x 7 sites = 42 site cases, exact forward
  BFS per site, `exhaustive_forward_bfs_for_optimal_endpoints=true`.
- `all_reachable_goal_damage_recovery(4)`:
  `reachable_states_from_initial=1024`, `full_state_space_size=1024`,
  `reachable_goal_states=38`, `full_state_space_goal_states=38`,
  `goal_edge_count_distribution={"3":16,"4":15,"5":6,"6":1}`,
  `total_cases=296`, `cost_histogram={"0":84,"1":96,"2":18,"3":60,
  "unrecoverable":38}`, `recoverable_cases=258`, `more_than_1_cases=78`,
  `unrecoverable_cases=38`, `irrecoverable_node_0_disruptions=38`,
  `irrecoverable_by_site={"node_0":38}`,
  `all_unrecoverable_are_node_0_disruptions=true`, `max_repair_cost=3`,
  `all_recover_in_1=false`.
  Node-0 argument: `events_writing_node_0=["disrupt_node_0"]`,
  `activate_events_writing_node_0=[]`, `node0_activation_exhaustive_witnesses=[]`,
  `node0_irrecoverability_exhaustive_check_passed=true` (exhaustive over all
  512 states with node 0 inactive).
  Examples: cost3 goal `[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` ->
  `[1,1,1,1,0,0,0,0,1,1]`, repair
  `[disrupt_node_1,bond_01,activate_01]`; cost2 same goal, `disrupt_node_1` ->
  `[1,0,1,1,0,0,1,0,1,1]`, repair `[bond_01,activate_01]`; irrecoverable same
  goal, `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`.
- A/B distinction fields:
  - Family A `by_graph.*.witness_final_state_recovery`: 5 active sites all
    `recoverable=true`, `min_repair_events=1` (star empty). All-reachable:
    path 137/25 `{cost0:20,cost1:117,>1:0,unrecoverable:0}`; cycle 240/44
    `{36,204,0,0}`; grid2x3 294/54 `{44,250,0,0}`; star 0/vacuous;
    `all_recover_in_1=true` nonvacuous, `max_repair_cost=1`.
  - Family B `by_graph.*.witness_final_state_recovery`: 5 active sites all
    cost 1; all-reachable path6 560/105 `{cost0:120,cost1:387,>1:53,
    unrecoverable:0}`, max 3; cycle 610/34 >1; star 610/114; grid2x3 660/20;
    all `all_recover_in_1=false`.
  - Family C has 60 cost-3 and 38 irrecoverable node-0 cases, selected and
    all 6 optimal endpoints 3/3/1; recovery is to any goal-predicate state
    (e.g. cost-3 repairs reach a different connected spanning goal). No
    harsher-than-selected claim; earlier one-step/harsher claims removed and
    marked false.

### 2. Scheduling dependence boundary and carried-question disposition

Current code/data (`generational_organization.scheduling_dependence_study`,
`raw.generational_organization.scheduling_dependence`,
`raw.cross_family.scheduling_dependence`/`scheduling_dependence_summary`):

- `definition`: from each topology's intact initial state enumerate fully
  enabled length-5 words using only non-disruption actions
  (`nucleate/grow/role/catalyze`); count goal words; also enumerate legal
  six-event disruption-free growth histories on path6 ending all scaffolds
  with no further non-disruption action enabled.
- `per_topology`: path `{total:80, goal:10, fraction:"10/80", fail:70,
  distinct_goal_endpoints:4}`; cycle `{256,26,"26/256",9}`; star
  `{1920,0,"0/1920",0}`; grid2x3 `{1040,172,"172/1040",11}`.
- Path6 goal/fail examples: goal `nucleate_1,grow_0,role_2,catalyze_3,role_4`
  -> `[2,2,3,2,3,0]`; failing `nucleate_1,grow_0,grow_2,grow_3,grow_4` ->
  `[2,2,2,2,2,0]`; both all events enabled/disruption-free from `[1,0,1,0,0,0]`.
- `all_scaffold_dead_end_witness`: word
  `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5`, length 6,
  `legal_all_events_enabled=true`, `final_state=[2,2,2,2,2,2]`,
  `final_all_scaffolds=true`, `enabled_non_disruption_actions=[]`,
  `enabled_all_actions=["disrupt_0","disrupt_1","disrupt_2","disrupt_3",
  "disrupt_4","disrupt_5"]`,
  `no_further_non_disruption_action_enabled=true`,
  `dead_end_history_count_same_length=5`, with the five words as late
  permutations of `grow_0,grow_2,grow_3,grow_4,grow_5` after `nucleate_1`.
- `existence_vs_schedule_independence`: `existential_local_formation=true`,
  `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`.
- `carried_question_disposition`: source
  `notes/autonomous_organization/discoveries.md:34-36`, status
  `dispositioned_boundary_schedule_dependence`, question exact from prior
  file lines 34-36, disposition text as in raw, `schedule_independent_claim_refuted=true`.
  `cross_family.carried_question_dispositions` has the same entry; frozen
  prior file `notes/autonomous_organization/discoveries.md` was not edited
  (git status clean for prior tree).
- Cross-family counts: `len(shared_principles)=12`,
  `len(counterexamples)=11`, `len(tensions_resolved_scoped)=7`; counterexample
  names include `schedule_dependence_path6_only_10_of_80_words_reach_goal`
  and `schedule_dead_end_all_scaffold_no_non_disruption_action`; tension keys
  sorted `['autonomous_vs_supplied','cumulative_not_isolated',
  'intact_prevented_removed','physical_lifts',
  'rules_topology_representation_scale','scheduling_dependence_boundary',
  'universal_necessity']`.

### 3. Verification descriptions match implementation

- `generational_organization.all_reachable_goal_damage_recovery` and
  `resource_condensation.all_reachable_goal_damage_recovery` compute all exact
  minimum repair events by multi-source reverse BFS over the full finite
  product state space from all goal-predicate states; forward BFS
  `shortest_to_goal` is run only on selected `example_gt1_witnesses` (d>1
  selected examples, up to `example_limit=5`) and separately on selected-
  witness final-state active sites. `verification_method` fields:
  `all_reachable_cases`, `forward_bfs_scope` (explicitly not exhaustive),
  `all_reachable_case_count`, `selected_example_forward_bfs_count`,
  `exhaustive_forward_bfs_all_cases=false`,
  `selected_witness_final_state_recovery_forward_bfs=true`, `note`.
  Observed selected counts: Family A all graphs 0 (0 >1 cases); Family B all
  four graphs 5 (up to example_limit). Cross-family `recovery_verification_method`
  summarizes A/B false/selected and C true/exhaustive.
- `adaptive_topology_organization.all_reachable_goal_damage_recovery` performs
  exact reverse BFS for all 296 cases and calls `shortest_to_goal` forward BFS
  for every case (loop over all goal_states/active sites; counts
  `forward_checked_recoverable=258`, `forward_checked_unrecoverable=38`,
  `forward_distance_discrepancies=0`, `forward_reachability_discrepancies=0`,
  `forward_bfs_independent_check.passed=true`). `verification_method` fields:
  `exhaustive_forward_bfs_all_cases=true`,
  `recoverable_cases_forward_bfs_checked=258`,
  `unrecoverable_cases_forward_bfs_checked=38`,
  `forward_bfs_independent_check_passed=true`, `note`.
- `selected_witness_damage_recovery` and
  `all_optimal_goal_endpoints_recovery` use exact forward BFS per damaged site
  (7 cases; 42 site cases) and verify repair witnesses by `run_word`;
  `exhaustive_forward_bfs_for_selected_profile=true` and
  `exhaustive_forward_bfs_for_optimal_endpoints=true`.
- `cross_family.recovery_verification_method.cross_family_statement`:
  "A/B all-reachable recovery: reverse BFS exact all cases plus forward BFS
  selected examples only; C: reverse BFS all cases plus exhaustive forward-BFS
  all cases. No exhaustive independent forward-BFS across all families is
  claimed." Family A/B `exhaustive_forward_bfs_all_cases=false` (selected 0
  and 5); family C true (258 + 38). All notes/evidence/discovery text now
  matches this; report.md prior lines 425-430 overstatement is replaced.

## Preserved third-rework evidence (current files unchanged in substance)

- **Condensation Lean**: concrete `CondRuleTag`/`condRule`/`CondAdmissible`;
  `constantCatEvent_not_admissible`; `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`; theorem
  `condensation_priming_lower_bound` with initial `{VAC,RAW}`, all word
  events admissible, `k>=1` final structure sites -> `k+1<=word.length`;
  witnesses `cond_rule_examples`, `cond_run_witness` path6
  `[RAW,VAC,RAW,VAC,VAC,VAC]` + `[gather_1,condense_1,grow_catalyst_2,
  organize_0]` -> `[ROLE,CAT,CAT,VAC,VAC,VAC]` (3 structures),
  `cond_admissible_witness`, `cond_init_witness`, `cond_disrupt_run_witness`,
  tight `condensation_witness_lower_bound 3+1<=4`.
- **Adaptive Lean**: `adaptive_topology_spanning_lower_bound` site-indexed
  predicates `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
  `Nnodes`/`Nedges`, initial node-active <=1/no edge-active, final all
  `Nnodes` and >=`Nnodes.card-1` edge-active in `Nedges` ->
  `2*(Nnodes.card-1)<=word.length`; binary `Bool` n=4 10-site witness with
  `adaNodeActive`/`adaEdgeActive`, `adaInit` only node0 true, 6-event
  `adaWord`, decide-proved premises, tight `adaptive_witness_lower_bound`
  `2*(4-1)<=6`, `ada_witness_counts`.
- **Encoding**: `site_local_node_colour_encoding(4)` 4 sites alphabets
  2/4/8/16, 22 actions, 22,528 state/action pairs; enabled 12,544, disabled
  9,984, 0 enabled/disabled/transition discrepancies, changed histogram
  `{0:5888,1:6656}`, max 1 changed, goal discrepancies 0, bijection true,
  encoded intact min 6 same witness; separate edge-register sites not
  intrinsically necessary.
- **Supplied vs emergent**: `potential_interaction_structure =
  all_pairs_complete_supplied`; `emergent_active_links.initial_active_links =
  []`, `emergent=true`; no claim fixed graph topology/rule-index fully absent.
- **Families A/B/C core**: A path/cycle/grid intact5, star alternating
  unreachable1296 states (no 4-vertex simple path; legal role-scaffold witness
  `[3,2,1,2,0,0]`, chain3 `[1,0,3]`), count-only5, prevented unreachable,
  removed7, first role2/4, equal-cost 4/6 vs5/7 matched6 true/false no-op7,
  grid no-catalyze5, path6 no-catalyze7/no-grow5/role-only5, relabel invariant,
  scale max(L,5) 24/24 optimal exact n6 L4=5/L6=6 refutations L6n8/L8n9/L4n5;
  B intact6 all four, prevented unreachable, removed9, first catalyst2/role3-6,
  organize old `[0,1,2]` raw witness `[4,3,1,0,0,0]` 141/189 schedules, 189/189
  optimal k+r+1, exact n6 BFS 2,3,4,5,6, projection 983/1217/1296/1296 states,
  edges 6661/8866/8788/9828, extra catalyze 623/756/709/733, 28 profiles
  (27 nonempty) +1, goal6 vs5; C n=4 1024 reachable, intact6 witness, growth
  counts 1..7, prevented states1, removed8, bond_disabled2, activate_disabled16,
  initial node3 states2, causal accessibility initial activates [], bonds
  01,02,03, no-bond states2 max1, zero-edge states16 no activate, connectivity
  counterexample `[1,1,1,1,1,1,0,1,0,0]`, scale n4..7 6/8/10/12, exact BFS n4
  min6 (155 explored)/n5 min8 (2048 explored), lower bound 2(n-1).
- **Recovery A/B/C boundaries** as item 1 above; recovery to any goal-predicate
  state, not exact restoration.

## Commands run and exact outputs (read-only this notes step)

1. `sha256sum` + `stat` on current code/data/Lean/visualizer/notes
   visualizations/gate files: produced artifact table above; confirmed current
   raw `274dcc82...`, results `da988fe4...`, Lean `9764ee33...`, adaptive
   `1b8b6293...`, cross_family `071a134d...`, generational `5172ecca...`,
   resource_condensation `142d181b...`, run_all `c21359ba...`, visualize
   `52e2e1f0...`, metadata `48e072aa...`, SVG hashes `36c508b5...`/
   `4b001bdc...`/`114fa590...`; final gate files observed at their final hashes
   above (`verifier.py` `6bfa976e...`, `test_stage1_contract.py` `71614325...`,
   `check_stage1.py` `c610aff9...`); `manifest.json` subsequently regenerated
   by the final-gates worker over the final files.
2. Read-only Python extraction from `data/raw.json`/`data/results.json`:
   confirmed `results.data_files.raw.json` equals raw, summary records all five
   Lean names and cross counts 12 shared/11 counterexamples/7 tensions keys,
   adaptive selected/all-optimal/exhaustive fields, scheduling fields, and
   recovery verification method fields; confirmed the pre-final manifest
   mismatch counts (13 before notes edits, 22 at notes completion) were
   resolved by final-gates manifest regeneration over all final files.
3. Direct read-only recomputations (`PYTHONDONTWRITEBYTECODE=1`):
   - `generational_organization.scheduling_dependence_study()` elapsed 0.05s,
     equals `raw` True; per topology path 10/80, cycle 26/256, star 0/1920,
     grid2x3 172/1040; dead word `[nucleate_1,grow_0,grow_2,grow_3,grow_4,
     grow_5]` -> `[2,2,2,2,2,2]`, enabled non-disruption `[]`, enabled all
     `[disrupt_0..disrupt_5]`, count 5; existence true/false; carried status
     `dispositioned_boundary_schedule_dependence`.
   - `adaptive_topology_organization.selected_witness_damage_recovery(4)`
     equals `raw` True; 7 sites; histogram `{'1':3,'3':3,'unrecoverable':1}`;
     cost1/cost3/irrecoverable lists and refuted flags as above.
   - `all_optimal_goal_endpoints_recovery(4)` elapsed 8.11s, equals `raw`
     True; 6 endpoints, 142 words, histogram
     `{'cost1=3,cost3=3,unrecoverable=1':6}`, deviations 0, selected index 0.
   - `all_reachable_goal_damage_recovery(4)` elapsed 0.26s, equals `raw` True;
     1024/38/296, histogram `{0:84,1:96,2:18,3:60,unrecoverable:38}`, all 38
     node-0; verification method exhaustive true, 258/38 forward checked,
     forward passed 0 discrepancies.
   - `cross_family.build_study()` elapsed 12.04s, equals `raw` True; 12
     shared/11 counterexamples/7 tensions; recovery_verification_method
     statement and flags (A false/0, B false/5, C true/258+38); carried
     disposition.
4. `PYTHONDONTWRITEBYTECODE=1 python3 visualize.py --check --json`: rc0,
   `ok=true`, `checked_svg_count=3`, `errors=[]`, raw sha `274dcc82...`,
   semantics sha `5a30e0bda2d67cd0023d6b9a34584889fe39393e7cfe98bf590f4241896f259c`,
   metadata sha `48e072aa...`, SVG hashes as table.
5. Read-only Lean compile + `#print axioms` probe (temp copy
   `/tmp/ao_stage1_lean_check.lean` under `proofs/lean_mathlib` with
   `lake env lean`): rc0; output
   `AutonomousOrganization.DialecticStage1.first_writer_necessity` depends on
   `[propext, Quot.sound]`; `autonomous_accumulation_lower_bound`,
   `combined_structure_growth_lower_bound`,
   `condensation_priming_lower_bound` and
   `adaptive_topology_spanning_lower_bound` each depend on `[propext,
   Classical.choice, Quot.sound]`; forbidden-token grep `[]`.
6. Final-gates validation (verifier worker + final-gates worker, final files):
   - `python3 experiments/autonomous_organization/dialectic/stage1/verifier.py --json`:
     rc0, `status=PASS`, 27 checks, 0 errors, **1080 tamper probes across 15
     categories**, 0 tamper failures, five declared Lean theorem names,
     `forbidden_tokens=[]`, `lean_recorded_discrepancies=[]`.
   - `python3 -m pytest -q experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`:
     rc0, **10 passed** (272.22s).
   - `python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`:
     rc0, `ok=true`, `checked_svg_count=3`, `errors=[]`, raw sha `274dcc82...`,
     semantics sha `5a30e0bd...`, metadata sha `48e072aa...`.
   - `python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json`
     from repository root and from `/tmp`: both rc0, `overall=PASS`,
     `errors=[]`; verifier PASS 1080/15; pytest 10 passed; visualize 3 SVGs;
     Lean compile rc0, `axioms_rc=0`, all five theorems axiom-clean (axioms
     above), witness theorems allowed axioms, forbidden tokens `[]`;
     preservation baseline `5277dc49` only allowed dialectic prefixes plus the
     exact mandatory discovery note changed, frozen prior trees and root
     `claims.tsv` byte-identical. All final gates 100% PASS (0 errors/0
     failures); five Lean theorem names synchronized across
     verifier/checker/manifest/theorem_map/results summary.
   - Prior third-rework gate observations (historical only): verifier PASS rc0
     23 checks/0 errors/940 probes/14 categories/0 failures; pytest 9 passed in
     88.72s; checker PASS root and `/tmp` at commit `0fbde4e6`; superseded by
     the fourth-rework final gates above.

## Prior-art verification (external; context only, no novelty claim)

Primary sources were fetched and read directly in the earlier rework and
re-fetched/re-read in this fourth rework (search results used only as leads;
bibliographic details and section/theorem locations matched):

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010; 10 pages;
  full HTML fetched/read). Section 2 defines reflexively autocatalytic (RA),
  F-generated (F), and RAF sets and states RAF is necessary but not sufficient
  for life/heredity. Used only as neighboring prior art for catalytic closure;
  no novelty claim.
- Gravner, J., Griffeath, D. (1998), "Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems", *Advances in Applied Mathematics*
  21(2):241-304, DOI `10.1006/aama.1998.0599`,
  https://www.math.ucdavis.edu/~gravner/papers/cagrowth.pdf (59-page PDF fetched
  and read). Section 2 eq. (2.1) defines Threshold Growth; Theorem 1 (PDF p. 6)
  states the Shape Theorem (linear spread, limiting shape, seed independence,
  convexity, polygon). Synchronous 2D CA lattice context only; Stage 1 uses
  finite asynchronous one-site-write local-event worlds with event-count
  budgets and makes no theorem-number/priority claim.
- Alternative-terminology web search (adaptive topology local events; edge
  registers; node colours; distributed self-assembly) returned
  graph-rewriting, distributed-self-assembly and dynamic-network literature as
  broad neighboring context; no direct prior art matching this finite
  operational construction found; no novelty or priority claim made.

## Residual risks and open verification gaps

1. **Final gates and manifest — PASS (no residual gate gap).** Fourth-rework
   verifier PASS 27 checks/0 errors/1080 probes/15 categories/0 failures;
   pytest 10 passed; visualize ok=true/3 SVGs; checker PASS from repository
   root and `/tmp`; manifest covers all 30 required hashed files with exact
   sha256, `claim_count=11`, current `claim_sha256`, five theorem names and
   floor 1080/15; preservation baseline clean.
2. **Finite deterministic scope.** Exact BFS/schedules only; stochastic/
   continuous/infinite-state/asymptotic organization theory, family-specific
   transition-rule Lean formalization beyond concrete admissible condensation
   rules and site-indexed spanning predicates, universal scaffold/catalyst/
   topology necessity, intrinsic separate-register necessity characterization,
   observer-relative discovery, shared universal fabric-response laws, and all
   physical/quantum/gravity lifts remain open/unclaimed. Schedule dependence is
   explicit, not schedule-independent organization.
3. **Final-gates sync.** Code/data/visualizations were produced by the
   implementation worker; verifier/tests/checker by the verifier worker;
   notes/discovery by the documentation worker; the final-gates worker
   inspected the final files read-only and regenerated `manifest.json` plus
   final-gate status wording in permitted notes/discovery. No code, data,
   Lean, visualizations, verifier, tests, checker or prior files were edited
   by the notes/final-gates workers; hashes above are final.
