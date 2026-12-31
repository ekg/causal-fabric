# Stage 1 Evidence Record — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing reads performed first:
`AGENTS.md`, `DIRECTION.md` (in full), `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, the second-auditor report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`, the Stage-1
orientation and current code/data/Lean/verifier/tests/checker/visualizations/notes.

**Audit source note.** The second disapproval is in `run.json`
(`stages[0].audit`): verdict `disapproved`,
`at=2026-12-31T11:27:30.917Z`, auditId
`5f14297d-f5b4-4f57-a2fe-cde658fa612c`, provider `openai-codex/gpt-6.3-astra`,
on commit `77d76113`. The earlier first-auditor disapproval is at
`2026-12-31T10:47:53.728Z`, auditId `07812db8-fb5e-49a4-92e8-479ecd88be03`,
on commit `6aa4133b`. The documentation worker wrote only the permitted
Stage-1 notes (report, STATUS, ASSUMPTIONS, dispositions, evidence_record,
claims, theorem_map, discoveries; `orientation.md` was already the compliant
pre-work second-rework record and was retained unaltered) and the mandatory
discovery note; it did **not** edit code, data, tests, verifier, checker, Lean,
visualizations, manifest or prior files. The final-gates completion step then
regenerated only `manifest.json` and refreshed stale final-gate status wording
in the permitted Stage-1 notes and discovery note; no code, data, Lean,
visualizations, verifier, tests, checker or prior files were changed. Code,
data, Lean and gate files were inspected as produced by the concurrent
implementation/verifier workers at the timestamps below.

## Artifacts inspected (current hashes at inspection time)

| path | sha256 | size / notes |
|---|---|---|
| `experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py` | `63c19997c6939cdb06fb792dcfb0919b92e0dab93c35a43c63b6b952391327f5` | 41435 bytes; new Family C topology-register world, n=4 default, rules/tests/scale |
| `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean` | `eb039f3c9bb3ec0d1d6c85b3118e5b7cd36d1bbcc9edeb5711b47acbaa1a8948` | 20902 bytes; five theorems + helpers |
| `experiments/autonomous_organization/dialectic/stage1/generational_organization.py` | `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700` | 44025 bytes; corrected star/grid/equal-cost/recovery/scale |
| `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py` | `2dba873c0e1974cecff2d38bd36afa15454ea40d92501f9a4be001eb0bf78922` | 27131 bytes; condensation rules; classified as cost-model boundary in cross study |
| `experiments/autonomous_organization/dialectic/stage1/cross_family.py` | `82f2df5e8fa6d07caaa679434eca3328e650b6ae0c198a8943bad14cb34a4e03` | 42669 bytes; projection evidence, Family C synthesis, recovery boundary, 10 shared principles, 6 tension keys |
| `experiments/autonomous_organization/dialectic/stage1/run_all.py` | `0bd589852651fa0a169b963ac4c2b7a5ae1d1c35f35c40d652d85ebbe06b1f0e` | 19206 bytes; direct builds; five-theorem list; summary matches results |
| `experiments/autonomous_organization/dialectic/stage1/verifier.py` | `39d7ce5a5440fec5d307e07f3acb27f9f3ff315289b1f2f64771188dc6331e67` | 279292 bytes; PASS observed, 19 checks, 768 probes/13 categories (final-gates recheck PASS) |
| `experiments/autonomous_organization/dialectic/stage1/visualize.py` | `93e6ace5560c45b62d21ef174831cc4116732776809fcf080dd6969544839f10` | 94467 bytes; 3 SVGs, check ok=true |
| `experiments/autonomous_organization/dialectic/stage1/check_stage1.py` | `efc8e20ec009c261f4c814e23db6570728442f98399ea1b2287a75c19b90ba4c` | 19823 bytes; five theorem names/statement tokens; final checker PASS root and `/tmp` |
| `experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py` | `9d623bbb3eba26652a26e58b2cebae8557af3bdeddd118f39d330d973cc93ac1` | 61119 bytes; 8 test functions |
| `experiments/autonomous_organization/dialectic/stage1/data/raw.json` | `7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f` | 404983 bytes; schema `autonomous_dialectic_stage1_v1` |
| `experiments/autonomous_organization/dialectic/stage1/data/results.json` | `01478a800306628225164e808dd8bdc42afd613ff616ae4b980782e8d0c39bc7` | 75576 bytes; schema `autonomous_dialectic_stage1_results_v1`; `data_files.raw.json` equals raw; summary records all five Lean theorem names |
| `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json` | `1b55d62018edbf2b33f13a0193d73307377f3232bef92987d8289a5c16df2fe7` | 918429 bytes; 3 SVGs + semantics |
| `notes/autonomous_organization/dialectic/stage1/visualizations/generational_growth.svg` | `fca46b3e8052b7bda7b8df6111ddd3930bff68264f2ca185bb648d6f5809ce99` | 59898 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/family_comparison.svg` | `7ec4b79f771c23191e4d6b1140d64df12c5747e0a69a79202ff43aaff260b580` | 163984 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/rule_scale_boundaries.svg` | `bbe53bb5f35b42f1e71c8ab5276bcf95c30caa6f2a5be0a9d38dadbdd6fb3bc4` | 65713 bytes |

Root docs at inspection: `AGENTS.md`
`8569c5da80b145d7ef3df642f7c988c70d266bf22e8ef51153f4c64d853be5ca`,
`DIRECTION.md`
`7f096e188e5928cf39502dddbe5a4b7951fb5fd8f313486453d14522a1b7be98`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`
`939974648a5482ee44463e7046aa9f56508b9e6759f71cac9b06fe2c08ecb1da`,
`manuscript_necessary_fabric.md`
`c2507d0717df79fe08c30f79b2906f5761fe37707fe51834834f6cb899055816`.
`manifest.json` has been regenerated over all required Stage-1 artifacts
(all nine notes, root governance docs and agenda, code/Lean including
`adaptive_topology_organization.py`, data, visualizations and the mandatory
discovery note) with `claim_count=11`, current `claim_sha256`, the five
theorem names and verifier floor 768 probes/13 categories; final
`check_stage1.py --json` passes from repository root and `/tmp` with
`overall=PASS` and `errors=[]`. `orientation.md` in the working tree is the
compliant pre-work second-rework orientation and was retained.

## Evidence for every second-auditor blocker

### 1. Orientation precedes substantive second rework

`orientation.md` lines 1-13 state: reads `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`; written
at the start of the Stage-1 rework addressing the auditor's second rejection,
before any substantive code, data or documentation edits in this rework; the
earlier first-pass orientation process defect is historical. Numbered points
1-5 are present with the five AGENTS/DIRECTION requirements (14-52). No
statement that orientation preceded only documentation work remains. File
mtime inspection confirms the orientation record (11:28:35 UTC) precedes the
substantive second-rework code/data/Lean changes (`generational_organization.py`
11:34:04, `resource_condensation.py` 11:34:16, `visualize.py` 11:39:52,
`AutonomousDialecticStage1.lean` 11:40:40, `adaptive_topology_organization.py`
11:45:05, `cross_family.py` 11:45:37, `run_all.py`/`raw.json`/`results.json`
11:47:32, with later concurrent metadata refresh at 12:20 UTC).

### 2. Family C distinct mechanism; Family B delayed projection

Family C raw `adaptive_topology_organization`:
- `n=4`, `site_layout` node sites `[0,1,2,3]`, edge sites
  `{"01":4,"02":5,"03":6,"12":7,"13":8,"23":9}`, `total_sites=10`,
  `state_space_bits=10`, `state_space_size=1024`; `causal_accessibility
  .reachable_states_from_initial=1024`.
- Intact `optimal`: `reachable=true`, `min_events=6`, `states_explored=155`,
  witness `["bond_01","activate_01","bond_12","activate_12","bond_23",
  "activate_23"]`; `path_witness_cost=6`,
  `path_witness_all_events_enabled=true`; growth
  `organized_site_counts=[1,2,3,4,5,6,7]`,
  `strictly_cumulative=true`, `final_goal=true`.
- Prevented all-inactive: `reachable=false`, `states_explored=1`.
- Removed prefix `["bond_01","disrupt_edge_01"]` cost 2:
  `post_equals_initial=true`, `remaining_goal.min_events=6`, `total_min=8`.
- Equal-cost control: retained prefix `["bond_01","disrupt_edge_23"]` (idle
  off edge 23 at site 9) vs removed `["bond_01","disrupt_edge_01"]` (cost 2):
  retained post remaining goal min 5, total 7, active edge `["01"]`, active
  node `[0]`; removed post 6, total 8, post equals initial; matched budget 7
  retained success true, removed false; no-op prefix
  `["disrupt_edge_23","disrupt_edge_23"]` (cost 2) total 8 equals removed.
- Rule variants: `bond_disabled` `goal_reachable=false`,
  `states_explored=2`; `activate_disabled` `goal_reachable=false`,
  `states_explored=16`; `initial_only_highest_index_active` (node 3)
  `goal_reachable=false`, `states_explored=2`;
  `disrupt_edge_returns_to_initial.post_equals_initial=true`, `total_min=8`.
- Causal accessibility: `initial_enabled_activate_events=[]`,
  `initial_enabled_bond_events=["bond_01","bond_02","bond_03"]`,
  `states_reachable_without_any_bond_event=2`,
  `max_active_nodes_without_any_bond_event=1`,
  `no_bond_states_enabled_activate_events=[]`,
  `no_activation_before_edge_formation=true`,
  `each_new_persistent_edge_enables_activation=true`,
  `zero_active_edge_reachable_states=16`,
  `zero_edge_states_enabled_activate_events=[]`. Edge steps: `bond_01`
  enables activation of node1, `bond_12` node2, `bond_23` node3; each
  `activate_enabled_before_bond=false`, `after_bond=true`,
  `activation_writes_new_node_active=true`,
  `edge_persists_to_final_goal_state=true`.
- Connectivity counterexample (`adaptive_topology_organization
  .disconnected_edge_count_witness`, embedded in counterexample 4): word
  `["bond_01","activate_01","bond_12","bond_02","activate_02","bond_03",
  "activate_03","disrupt_edge_03"]`; all events enabled; final state
  `[1,1,1,1,1,1,0,1,0,0]`; active nodes `[0,1,2,3]`, active edges
  `["01","02","12"]` (count 3 >= n-1=3), `connected=false`, `goal=false`.
- Scale: rows n=4,5,6,7 with `event_count`/`expected_min_events` 6/8/10/12,
  all `schedule_optimal=true`, `checks_total=4`,
  `all_schedules_optimal=true`; exact n4 BFS min 6 (matches, 155 states,
  state_space 1024, bits 10), exact n5 BFS min 8 (matches, 2048 explored).
  Lower bound `2*(n-1)` from n-1 new node writes + n-1 new edge writes.
- Cross-family invariants: `mechanism_classification=distinct_autonomous_
  topology_register_mechanism`, `independent_organizational_mechanism=true`,
  `isomorphic_to_site_color_baselines=false`.

Family B projection (`cross_family.condensation_cost_model_boundary`):
- `classification=cost_model_boundary_delayed_projection`,
  `independent_organizational_mechanism=false`, `projection_map` as above
  (`numeric_mapping {"0":0,"1":1,"2":0,"3":2,"4":3}`).
- Per graph `projected_states_equal_generational=true`,
  `projected_states_equal_generational_no_catalyze=true`,
  `projected_transition_relation_equals_generational_no_catalyze=true`,
  `projected_transition_relation_equals_generational_full=false` for path,
  cycle, star, grid2x3.
- Reachable states: path 983 gen/nocat/projected (condensation 987); cycle 1217
  (1221); star 1296 (1404); grid2x3 1296 (1728).
- Transition edges: path 6661 no-cat/projected, gen 7284, extra catalyze 623;
  cycle 8866, 9622, 756; star 8788, 9497, 709; grid2x3 9828, 10561, 733.
- Profile rows: 28 total / 27 nonempty on each graph;
  `organization_profile_extra_cost_values=[1]`;
  `all_nonempty_profiles_extra_one_event=true`;
  `min_generational_count_only_goal_events=5`,
  `min_condensation_goal_events=6`, `goal_extra_cost_events=1`;
  `all_graphs_projected_transition_relation_equals_generational_no_catalyze
  =true`, `all_graphs_nonempty_profiles_extra_one_event=true`.
- Cross-family shared principle text explicitly calls Family B
  "cost_model_boundary_delayed_projection, NOT an independent organizational
  mechanism" and records the projection/extra-cost facts.

### 3. Recovery boundary

Fields present in raw `by_graph`: `witness_final_state_recovery` (list),
`witness_all_single_site_recoverable`, `witness_max_repair_cost`,
`all_reachable_goal_damage_recovery`; old aliases `recovery`,
`all_single_site_recoverable` are absent (verifier tamper tests ensure old
aliases do not satisfy validation).
All-reachable table (from raw):

| family | graph | reachable goal states | total cases | cost1 | >1 | cost0* | unrecoverable | max | all_recover_in_1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A gen | path | 25 | 137 | 117 | 0 | 20 | 0 | 1 | true |
| A gen | cycle | 44 | 240 | 204 | 0 | 36 | 0 | 1 | true |
| A gen | grid2x3 | 54 | 294 | 250 | 0 | 44 | 0 | 1 | true |
| A gen | star | 0 | 0 | 0 | 0 | 0 | 0 | null | null |
| B cond | path | 105 | 560 | 387 | 53 | 120 | 0 | 3 | false |
| B cond | cycle | 115 | 610 | 456 | 34 | 120 | 0 | 3 | false |
| B cond | star | 115 | 610 | 376 | 114 | 120 | 0 | 3 | false |
| B cond | grid2x3 | 125 | 660 | 520 | 20 | 120 | 0 | 3 | false |

`*cost0 = total - cost1 - >1 - unrecoverable` (damaged state already satisfies
goal; code increments neither cost1 nor >1 for distance 0). Condensation path
example witness: goal `[3,4,3,3,4,0]`, disrupted site 0, damaged
`[0,4,3,3,4,0]`, min 3, repair `["disrupt_1","grow_catalyst_1","organize_0"]`,
`repair_witness_reaches_goal=true`. Lesson strings in raw state selected-witness
recovery must not generalize and (for condensation) all-reachable boundary has
>1-event cases; for generational all-reachable states all recover within 1
event for those finite graphs/predicates.

### 4. Lean five theorems (read-only axiom probe)

Command (read-only temp copy in `/tmp`, cwd `proofs/lean_mathlib`):
`TMP=$(mktemp /tmp/ad_stage1_ax_XXXXXX.lean); cp .../AutonomousDialecticStage1.lean "$TMP"; append #print axioms ...; cd proofs/lean_mathlib; lake env lean "$TMP"; rm -f "$TMP"`
Result: rc0, output exactly:
- `first_writer_necessity` depends on `[propext, Quot.sound]`
- `autonomous_accumulation_lower_bound` depends on `[propext,
  Classical.choice, Quot.sound]`
- `combined_structure_growth_lower_bound` depends on `[propext,
  Classical.choice, Quot.sound]`
- `condensation_priming_lower_bound` depends on `[propext, Classical.choice,
  Quot.sound]`
- `adaptive_topology_spanning_lower_bound` depends on `[propext,
  Classical.choice, Quot.sound]`

`verifier.lean_source_facts()` reports `declared` all five,
`missing_declared=[]`, `missing_statement_tokens=[]`, `forbidden=[]`,
`namespace=true`. `results.summary.lean_theorems` records all five names
(updated by the concurrent implementation worker at 12:20 UTC along with
`run_all.py` and `results.json`); `verifier.py` reports
`lean_recorded_discrepancies=[]`; `check_stage1.py` checks all five source
theorem names/tokens and requires manifest `theorems` list equal to all five.

### 5. Numerical consistency

All docs (this evidence record, report, STATUS, ASSUMPTIONS, dispositions,
claims, discoveries, discovery note) state: Family A equal-cost outlined
post-prefix remaining 5 (removed) vs 4 (retained), total 7 vs 6 => **one**
event saved; Family B 6 vs 4, 9 vs 7 => **two** events saved; Family C 6 vs 5,
8 vs 7 => **one** event saved. No stale "both families save two events" or
generic "2 events of remaining-goal reduction" text remains. (Separately,
path6 generational `no_catalyze` cost 7 vs intact 5 is a two-event cost of
disabling catalysis; this is a different comparison and is labelled so.)

## Other measured data checked for this rework

- Family A raw `by_graph`: path/cycle/grid intact min 5 (states explored
  98/176/352), star intact unreachable (1296 states); count-only min 5 all four
  (star witness `nucleate_0,grow_1,grow_2,role_3,role_4`); prevented
  unreachable all four; removed total 7 path/cycle/grid (at matched budget 5
  `goal_reached=false`), star null; first scaffold intact 1; first role intact
  2/prevented unreachable/removed total 4 all four; path final state
  `[2,2,3,2,3,0]`, chain `[1,2,3,4]`, organized counts `0..5`; grid witness
  `nucleate_1,grow_0,grow_3,role_2,role_4` chain `[2,1,4,3]`.
- Star adjacency witness: final `[3,2,1,2,0,0]`, role sites `[0]`, scaffold
  sites `[1,3]`, newly catalyzed `[3]`, chain3 `[1,0,3]`, chain4 `None`,
  `star_has_4_vertex_simple_path=false`, `star_max_simple_path_vertices=3`.
- Grid no-catalyze: `goal_reachable=true`, `min_events=5`,
  `catalyze_events_in_witness=0`, witness
  `["nucleate_1","grow_0","grow_3","role_2","role_4"]`, final
  `[2,2,3,2,3,0]`, chain `[2,1,4,3]`, `final_goal=true`.
- Generational scale: 24 rows, `all_schedules_optimal=true`, formula
  `max(L,5)`/`n >= max(L,5)`; exact n6 L4=5 matches, L6=6 matches;
  counterexamples above.
- Condensation raw: all four `intact.optimal.min_events=6`; star witness seed
  0; path final `[3,3,3,4,4,0]`, catalyst counts `0,0,1,2,3,3,3`, role counts
  `0,0,0,0,0,1,2`; prevented unreachable; removed total 9 all four; first
  catalyst 2; first role 3/6; organize allowed `[0,1,2]`; 189 rows all
  optimal, exact n6 matches 2,3,4,5,6; variants threshold1=6, threshold3/no-
  grow/no-organize unreachable.
- `verifier.organize_raw_facts()`: allowed_old_states `[0,1,2]`, witness
  `["gather_1","condense_1","organize_0"]`, old states at organize `[1]`,
  enabled true, final `[4,3,1,0,0,0]`, disabled if raw forbidden, 141/189
  scale rows use organize-on-raw.
- Cross-family: `shared_principles_count=10`, tension keys 6
  (`autonomous_vs_supplied`, `cumulative_not_isolated`,
  `intact_prevented_removed`, `physical_lifts`,
  `rules_topology_representation_scale`, `universal_necessity`), 6
  counterexamples; Family A/B/C invariants as reported in report.md.
- Direct in-memory consistency command (read-only, `PYTHONDONTWRITEBYTECODE=1`):
  `generational_organization.build_study() == raw[...]` true,
  `resource_condensation.build_study()` true, `adaptive_topology_organization
  .build_study()` true, `cross_family.build_study()` true,
  `run_all.build_raw() == raw` true, `run_all.build_summary(...) ==
  results["summary"]` true, `results.data_files.raw.json == raw sha` true.
- Disconnected witness recomputation via
  `adaptive_topology_organization.disconnected_edge_count_witness(4)`:
  all events enabled true, state `[1,1,1,1,1,1,0,1,0,0]`, edges
  `["01","02","12"]`, connected false, goal false.

## Commands run and exact outputs (this worker, read-only)

1. `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/verifier.py --json`
   - rc0; `status=PASS`; `errors=[]`; `tamper_probes=768`;
     `tamper_categories` 13: `adaptive_topology`, `auditor_rework`,
     `auditor_rework2`, `condensation_projection`,
     `condensation_rule_scale`, `condensation_topology`, `cross_family`,
     `generational_rule_scale`, `generational_topology`, `lean_theorems`,
     `recovery_boundary`, `results`, `results_hash`; `tamper_failures=[]`;
     `checks` 19:
     `raw_schema`, `generational_independent_bfs_topology_repair`,
     `generational_rule_representation_scale`,
     `star_role_scaffold_adjacency_witness_recomputed`,
     `grid_no_catalyze_control_recomputed`,
     `equal_cost_controls_recomputed`,
     `all_reachable_recovery_boundaries_recomputed`,
     `condensation_independent_bfs_topology_repair`,
     `condensation_rule_scale`, `condensation_organize_raw_recomputed`,
     `condensation_delayed_projection_recomputed`,
     `adaptive_topology_bfs_controls_recomputed`,
     `adaptive_rule_variants_and_scale_recomputed`,
     `adaptive_cross_family_invariants_recomputed`,
     `shared_principle_qualifications_checked`,
     `cross_family_direct_keys_and_equal_cost`,
     `results_summary_consistency`, `lean_source_five_theorems_checked`,
     `raw_hash_exact_new_raw`; `lean_source_declared_theorems` all five;
     `lean_recorded_theorems` all five; `lean_recorded_discrepancies=[]`;
     `lean_source_forbidden_tokens=[]`.
2. `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider --basetemp=/tmp/stage1_pytest_tmp experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`
   - rc0; `8 passed in 57.36s` (rerun after the concurrent
     `run_all.py`/`results.json` five-theorem update; 8 test functions:
     `test_module_exactness_and_schemas`,
     `test_direct_cross_family_and_corrected_scale_values`,
     `test_adaptive_topology_organization_and_connectivity_boundary`,
     `test_recovery_boundary_and_cost_model_classification`,
     `test_verifier_and_tamper_contract`,
     `test_visualization_accessibility_and_semantics`,
     `test_auditor_rework_new_fields`,
     `test_checker_preservation_allowlist_and_cwd_independence`).
3. `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`
   - rc0; `ok=true`, `checked_svg_count=3`, `errors=[]`,
     `raw_sha256=7302ed6d...`, `semantics_sha256=31304fb0...`,
     `metadata_sha256=1b55d620...`, SVG hashes as table.
4. Lean axiom probe (read-only `/tmp` copy, see section 4): rc0; five theorem
   axiom lines as listed.
5. Read-only Python fact extraction from `data/raw.json`, `data/results.json`
   and direct module builds (no file writes); all values above verified.

### Final-gates manifest refresh and validation (this completion step)

6. Regenerated `manifest.json` only over hashed artifacts, then ran
   `python3 experiments/autonomous_organization/dialectic/stage1/verifier.py --json`: **PASS**, 0 errors, 768 probes, 13 categories, 0 tamper failures.
7. `pytest -q experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`: **8 passed**.
8. `python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`: **ok=true**, 3 SVGs, `errors=[]`.
9. Lean direct compile plus five-theorem `#print axioms`: rc0; standard axioms only (`propext, Quot.sound` for `first_writer_necessity`; `propext, Classical.choice, Quot.sound` for the other four); no forbidden tokens.
10. `python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json` from repository root and from `/tmp`: **overall PASS**, `errors=[]`, verifier PASS/768 probes/13 categories, pytest 8 passed, visualize ok=true/3 SVGs, all five Lean theorems compile rc0 with allowed axioms only, preservation baseline `5277dc49` intact (only allowed dialectic prefixes and the exact discovery note changed).

## Prior-art verification (external; context only, no novelty claim)

Primary sources were fetched and read directly in this rework:

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin of
  Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010; 10 pages;
  full HTML fetched/read). Section 2, "Autocatalytic Sets", defines RA
  (reflexively autocatalytic: every reaction in R catalyzed by at least one
  molecule involved in reactions in R), F-generated (F: every reactant in R
  constructible from food set F by successive reactions from R), and RAF (both);
  states RAF captures catalytic closure and is a necessary but not sufficient
  condition for life (ignores concentration/stoichiometry, containment and
  heredity/selection). Used only as neighboring prior art.
- Gravner, J., Griffeath, D. (1998), "Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems", *Advances in Applied Mathematics*
  21(2):241-304, DOI `10.1006/aama.1998.0599`,
  https://www.math.ucdavis.edu/~gravner/papers/cagrowth.pdf (59-page PDF
  fetched/read). Section 2 eq. (2.1) defines Threshold Growth; Theorem 1
  (PDF p. 6) states the Shape Theorem (linear spread, limiting shape,
  seed independence, convexity, polygon). Synchronous lattice context only;
  Stage 1 uses finite asynchronous one-site-write local-event worlds.
- Alternative-terminology web search (adaptive topology local events; RAF
  scaffold role cumulative organization) returned distributed-IoT/network
  topology and RAF/chemical-organization reviews, no direct prior art matching
  this finite operational construction; no novelty or priority claim made.

## Residual risks and open verification gaps

1. **Final gates completed.** `manifest.json` is regenerated over all
   required Stage-1 artifacts with exact hashes, `claim_count=11`, current
   `claim_sha256`, exact five-theorem list and verifier floor 768 probes/13
   categories. Final `check_stage1.py --json` passes from repository root and
   `/tmp` with `errors=[]`; no manifest/checker gap remains. The exact final
   manifest sha256 is reported in the final completion manifest rather than
   embedded here (avoiding a self-referential hash inside a manifest-covered
   note).
2. **Finite deterministic scope.** Exact BFS/schedules only; stochastic/
   continuous/infinite-state/asymptotic organization theory, family-specific
   transition-rule Lean formalization, universal scaffold/catalyst/topology
   necessity, observer-relative discovery, shared universal fabric-response
   laws and all physical/quantum/gravity lifts remain open/unclaimed.
3. **Concurrent worker updates.** `run_all.py` and `results.json` were updated
   by a concurrent worker at 12:20 UTC to record all five Lean theorem names
   (raw.json hash unchanged; results.json hash now
   `01478a800306628225164e808dd8bdc42afd613ff616ae4b980782e8d0c39bc7`).
   `verifier.py` was finalized at 12:13 UTC (inspected sha256 `39d7ce5a...`).
   Final-gates used these final gate-file/data hashes and counts; the final
   manifest records the updated hashes for all required artifacts.
