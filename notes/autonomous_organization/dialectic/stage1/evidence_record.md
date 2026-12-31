# Stage 1 Evidence Record — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Governing reads performed first:
`AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`. No separate reviewer audit file was present
in the workspace; the reviewer P0/P1/P2 items listed in the task were used
and are recorded below. This is a documentation-only update: no code, data,
manifest or other `.pi` file was edited.

## Artifacts inspected (current hashes)

| path | sha256 | notes |
|---|---|---|
| `experiments/autonomous_organization/dialectic/stage1/generational_organization.py` | `ddc9bdcd23a43fd813ba0c2e872d596db6b78fd784bb8736a546cbb0eaf6acea` | 22717 bytes; revised scale law max(L,5), 24 schedules, explicit counterexamples |
| `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py` | `3852b5995a40b95abd71ac2ea2c13c0dec43109e4c64568916792fda2a483bb5` | 12798 bytes; unchanged rules/BFS/scale/variants |
| `experiments/autonomous_organization/dialectic/stage1/cross_family.py` | `eedb4309fcf6ccd54ffeefcc4bbfdf0695b5a758438f5918e1da5dc38bebcbbc` | 6719 bytes; direct build works, reads `first_role_removed_total`, no `cross_family_module_note` |
| `experiments/autonomous_organization/dialectic/stage1/run_all.py` | `11a9160bbee548c7d45e13b6f136a8ef81d083bea2a591b71ee16fed1eb7e275` | 8586 bytes; calls three studies directly, no monkeypatch/alias |
| `experiments/autonomous_organization/dialectic/stage1/verifier.py` | `f3012de828a8142116852c5423de3df546727a4982f2b6a90a9d424cdf51e5fd` | 62852 bytes; pre-review verifier, currently fails on revised schema |
| `experiments/autonomous_organization/dialectic/stage1/visualize.py` | `fbc29cde74e5732905b384351d0a3de0e6a92ca9f8a5337e04d6a33135a2dfea` | 63601 bytes; SVG/metadata generator |
| `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean` | `dd43204d9cf51669cf415f8dba1b7f7306503b13408a4ee56d54020c9a974e2c` | 9838 bytes; shared local-event necessity (three mapped theorems + helpers) |
| `experiments/autonomous_organization/dialectic/stage1/check_stage1.py` | `03225c8a61cdea5cf28c045fbcb8c8a618f10f1920ef144128d6e356d8e49b24` | 17081 bytes; contract checker |
| `experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py` | `53b947cec8d02cbf1e970a36c7dfc3aded7f0340e9ca455a8d14abd8e9b98599` | 8238 bytes; pre-review contract test |
| `experiments/autonomous_organization/dialectic/stage1/data/raw.json` | `de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2` | 195779 bytes; schema `autonomous_dialectic_stage1_v1` |
| `experiments/autonomous_organization/dialectic/stage1/data/results.json` | `032c21a5740d2c6fc337f5d09ab25fe793251f84ad137f650fcf72a532c41853` | 10436 bytes; schema `autonomous_dialectic_stage1_results_v1` |
| `experiments/autonomous_organization/dialectic/stage1/manifest.json` | `96b7d5b63f378905dfbe15993700260248925a73abc5705751594ae89e955132` | 5304 bytes; stale pre-review manifest pending final gate-worker regeneration |
| `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json` | `c52dddfc76e9e7fac9d614fbe9abcba24b63b7781b8f7071fe6f11477c02d9d2` | 290781 bytes; 3 SVG figures + semantic values |
| `notes/autonomous_organization/dialectic/stage1/visualizations/generational_growth.svg` | `6cfb212d43bc294467215884c539a9edf84cc1dc8b6ed711bab07d916efd332b` | 32756 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/family_comparison.svg` | `5ef0dfcdcc71fe41584faf284781a7466ce12d71412d7f7656c5694cbc0896a9` | 31748 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/rule_scale_boundaries.svg` | `c97dece97eaaa765267a42a82599296a68e860d7b3e486fca68a0346c59296b3` | 24198 bytes |
| `experiments/autonomous_organization/autonomy_core.py` | `381f1a5209908215678095168df296d602a0fc86b5be91cea7fa6f6a95df66b6` | 5133 bytes; exact local-event semantics |
| `experiments/autonomous_organization/autonomy_worlds.py` | (preserved parent; not edited) | contains `direct_raw` boundary at lines 275-282 |
| `experiments/autonomous_organization/AutonomousOrganization.lean` | `e3d5a014cafb8b3b1388c52ea8df541628a8e9675486e46d6353f06b319e85fe` | 4741 bytes; prior refocus Lean artifact |

## Reviewer P0/P1/P2 documentation fixes

- **P0 (scale law).** Old `L+1` events and `n>=L+2` capacity were false.
  Revised data now records `min_events_formula="max(L,5)"`,
  `capacity_formula="n >= max(L,5)"`, `checks_total=24`,
  `all_schedules_optimal=true`, exact n6 path BFS checks `L4=5`
  (`matches=true`) and `L6=6` (`matches=true`), and three explicit
  counterexamples in `scale.counterexamples`:
  `L6_n8_refutes_L_plus_1`, `L8_n9_refutes_L_plus_1_and_capacity`,
  `L4_n5_refutes_n_ge_L_plus_2_capacity`. These are also appended to the
  generational `counterexamples` list (7 total).
- **P1 (cross-family).** `cross_family.build_study()` executes directly and
  returns `family_A...first_role_removed_total=4`,
  `family_B...first_role_removed_total=6`; no `KeyError`, alias or
  monkeypatch; `cross_family_module_note` is absent. Shared-principles
  wording (9 principles) qualifies path/cycle/grid2x3, records the
  generational star exception, cites direct_raw from the preserved parent
  (`notes/autonomous_organization/claims.tsv` AA-06, not re-run), and states
  no universal scaffold necessity.
- **P2 (documentation/manifest).** Stale old hashes, old `18/18`/`L+1`
  claims, old KeyError/alias workaround, and `cross_family_module_note`
  wording were removed from the stage1 notes/claims. `manifest.json` is
  explicitly recorded as stale pending final gate-worker regeneration; no
  checker PASS is claimed until actual refresh. Current gate-tool mismatch
  (`verifier.py`/`test_stage1_contract.py` still pre-review) is recorded as
  a residual risk below.

## Commands run and exact results

### Current hash inventory

Command:

```
sha256sum experiments/autonomous_organization/dialectic/stage1/data/raw.json \
  experiments/autonomous_organization/dialectic/stage1/data/results.json \
  experiments/autonomous_organization/dialectic/stage1/*.py \
  experiments/autonomous_organization/dialectic/stage1/*.lean \
  notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json
```

Result: hashes and byte sizes match the table above; raw.json is 195779 bytes
(sha256 `de53f795...`), results.json 10436 bytes (sha256 `032c21a...`), and
the stored results `data_files.raw.json` equals
`de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2`.

### In-memory consistency and direct cross-family check

Command (from repo root with `PYTHONDONTWRITEBYTECODE=1`, no file writes):
import `generational_organization`, `resource_condensation`, `cross_family`,
`run_all`, load stored raw/results, compare.

Results:

- `raw_sha` = `de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2`
- `results_sha` = `032c21a5740d2c6fc337f5d09ab25fe793251f84ad137f650fcf72a532c41853`
- `fresh == raw` = `True` (`run_all.build_raw()` equals stored raw)
- `fresh cross == direct cross` = `True`
- `gen fresh == raw` = `True`; `con fresh == raw` = `True`
- `results raw hash field` = `de53f795...`; `summary matches build_summary` = `True`
- cross keys: `family_A_role_catalyzed_generations`,
  `family_B_resource_condensation`, `scope`, `shared_principles`, `study`,
  `tensions_resolved_scoped`
- `first_role_removed_total` path: generational 4, condensation 6
- generational `scale.checks_total = 24`; `exact_n6_L4_check.min_events = 5`,
  `matches = True`; `exact_n6_L6_check.min_events = 6`, `matches = True`
- generational counterexamples (7): `star_topology_blocks_alternating_chain`,
  `no_catalyze_costs_extra_disrupt`, `no_grow_substitutable_by_catalyze`,
  `role_scaffold_only_still_reaches_goal`, `L6_n8_refutes_L_plus_1`,
  `L8_n9_refutes_L_plus_1_and_capacity`,
  `L4_n5_refutes_n_ge_L_plus_2_capacity`
- `run_all` has `cross_family_study` = `False` (test helper absent).

Direct `cross_family.build_study()` (no alias/monkeypatch) result: success;
`family_A...first_role_removed_total=4`, `family_B...first_role_removed_total=6`,
`shared_principles` length 9, `'cross_family_module_note' in study` = `False`.

### Generational study details (generational_organization.build_study())

- `by_graph.path`: intact reachable true min_events 5, states_explored 98,
  witness `['nucleate_1','grow_0','role_2','catalyze_3','role_4']`; final
  chain `[1,2,3,4]`; growth trace organized counts `[0,1,2,3,4,5]`,
  strictly_cumulative true. Count-only goal min 5. Prevented unreachable
  (2 states). Removed prefix `['nucleate_1','disrupt_1']` (cost 2),
  `post_equals_initial=true`, total_min 7; matched-budget-5 goal false,
  states 28, max scaffold 3, max role 2 separately. Causal: first scaffold
  intact 1; first role intact 2, prevented unreachable, removed post 2,
  removed total 4. Recovery: 5 goal sites each recoverable in 1 event
  (witnesses `catalyze_5`, `catalyze_1`, `role_2`, `catalyze_3`, `role_4`);
  all_single_site_recoverable true; max_repair_cost 1.
- `by_graph.cycle`: identical cost profile; intact min 5 (states 176),
  witness same as path; removed total 7 (matched-budget states 32, max
  scaffold 3/max role 2); first role 2/4; recovery 5 sites in 1 event.
- `by_graph.grid2x3`: intact min 5 (states 352), witness
  `['nucleate_1','grow_0','grow_3','role_2','role_4']`; removed total 7
  (matched-budget states 56); first role 2/4; recovery 5 sites in 1 event.
- `by_graph.star`: intact alternating goal unreachable (1296 states);
  count-only min 5 (453 states), witness
  `['nucleate_0','grow_1','grow_2','role_3','role_4']`; prevented
  unreachable; removed total_min null (matched-budget states 84); first
  role intact 2/removed total 4; recovery empty;
  all_single_site_recoverable false, max_repair_cost null.
- `rule_variants_path6`: `intact_no_catalyze` reachable true min 7 witness
  `['nucleate_1','grow_0','grow_2','grow_3','disrupt_2','role_2','role_4']`;
  `intact_no_catalyze_count_only` true min 5;
  `intact_no_grow` true min 5 witness
  `['nucleate_1','role_2','catalyze_3','role_4','catalyze_5']`;
  `intact_role_scaffold_only` true min 5 witness
  `['nucleate_1','grow_2','role_3','catalyze_4','role_5']`.
- `representation_variant`: canonical_min_events 5, symbolic_min_events 5,
  witnesses_equal true, representation_invariant true.
- `scale`: `checks_total=24`, `all_schedules_optimal=true`,
  `min_events_formula='max(L,5)'`, `capacity_formula='n >= max(L,5)'`.
  24 rows = path and cycle (12 each) over n in {5,6,8,10,12}, L in {4,6,8}
  with n>=max(L,5); every row has event_count==expected_min_events, achieved
  true, schedule_optimal true. Explicit schedules: L=4
  `['nucleate_1','role_2','catalyze_3','role_4','grow_0']` (5 events,
  n>=5, achieved counts scaffold 3 / role 2); L=6
  `['nucleate_1','role_0','role_2','catalyze_3','role_4','catalyze_5']`
  (6 events, n>=6, scaffold 3 / role 3); L=8 adds `role_6,catalyze_7`
  (8 events, n>=8, scaffold 4 / role 4).
- `exact_n6_L4_check`: graph path, n 6, chain_length 4, reachable true,
  min_events 5, expected_min_events 5, matches true, witness
  `['nucleate_1','grow_0','role_2','catalyze_3','role_4']`.
- `exact_n6_L6_check`: graph path, n 6, chain_length 6, reachable true,
  min_events 6, expected_min_events 6, matches true, witness
  `['nucleate_1','role_0','role_2','catalyze_3','role_4','catalyze_5']`.
- `scale.counterexamples`: `L6_n8_refutes_L_plus_1` (n8 L6, event_count 6,
  old_formula_min_events 7, old capacity n>=8 true, path/cycle achieved
  counts scaffold 3/role 3, chain [0..5]); `L8_n9_refutes_L_plus_1_and_capacity`
  (n9 L8, event_count 8, old formula 9, old capacity n>=10 false,
  achieved scaffold 4/role 4, chain [0..7]);
  `L4_n5_refutes_n_ge_L_plus_2_capacity` (n5 L4, event_count 5, old formula
  5, old capacity n>=6 false, achieved scaffold 3/role 2; path chain
  [1,2,3,4], cycle chain [0,4,3,2]).

### Condensation study details (resource_condensation.build_study())

- All four topologies (path, cycle, star, grid2x3): intact reachable true
  min_events 6; prevented unreachable; removed prefix
  `['gather_seed','condense_seed','disrupt_seed']` constant 3, post initial
  and total_min 9; matched budget 7 goal false (states path 31, cycle 34,
  star 88, grid2x3 56; each max catalyst 3, max role 2 separately).
  Path/cycle/grid witness
  `['gather_1','condense_1','grow_catalyst_0','grow_catalyst_2','organize_3','organize_4']`;
  star witness
  `['gather_0','condense_0','grow_catalyst_1','grow_catalyst_2','organize_3','organize_4']`.
  First catalyst intact 2; first role intact 3, prevented unreachable,
  removed post 3, removed total 6. Recovery: 5 goal sites each in 1 event
  (`grow_catalyst_0/1/2`, `organize_3/4`); all_single_site_recoverable true;
  max_repair_cost 1.
- Path growth trace catalyst counts `[0,0,1,2,3,3,3]`, role counts
  `[0,0,0,0,0,1,2]`, catalyst+role `[0,0,1,2,3,4,5]`.
- `rule_variants_path6`: `path_threshold1_prevented` reachable true min 6;
  `path_threshold3_intact`, `path_no_grow_intact`, `path_no_organize_intact`
  all reachable false.
- `scale`: `checks_total=189`, `all_schedules_optimal=true`,
  `exact_n6_all_match=true`; exact n6 checks `(1,0)->2`, `(2,0)->3`,
  `(2,1)->4`, `(3,1)->5`, `(3,2)->6`.
- Condensation counterexamples (4): `threshold_exceeds_local_degree`,
  `single_raw_seeds_under_threshold1`, `no_catalyst_growth_stops_goal`,
  `no_role_rule_blocks_product`.

### Visualization and Lean checks

- `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`:
  rc0; `ok=true`, `errors=[]`, `checked_svg_count=3`, `raw_sha256` =
  `de53f795...`, `semantics_sha256` =
  `79fdd8c181048fd22c514efdde54782f1ae72f08d983825ded5d3efd022c9993`,
  `metadata_sha256` =
  `c52dddfc76e9e7fac9d614fbe9abcba24b63b7781b8f7071fe6f11477c02d9d2`;
  SVG hashes as in the table.
- `check_stage1.py --json` details (Lean gate): `compile_rc=0`,
  `axioms_rc=0`, `forbidden_tokens=[]`, axioms:
  `first_writer_necessity` = [Quot.sound, propext];
  `autonomous_accumulation_lower_bound` = [Classical.choice, Quot.sound,
  propext]; `combined_structure_growth_lower_bound` =
  [Classical.choice, Quot.sound, propext].

### Gate mismatch commands and results (honest snapshot)

- `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/verifier.py`:
  rc1. Traceback ends at `verifier.py:1191` in `tamper_test`
  (`KeyError: 'exact_n6_bfs_check'`). Calling `verifier.validate(raw, results,
  DATA)` returns 11 errors:
  `raw.generational_organization.scale.rows: expected list length 18 got 24`;
  `raw.generational_organization.scale.checks_total: expected 18 got 24`;
  `raw.generational_organization.scale.exact_n6_bfs_check: missing`;
  `raw.cross_family.family_A_role_catalyzed_generations.scale_checks:
  expected 18 got 24`;
  `raw.gen.counterexamples: expected names [4 old] got [7 including three
  scale refutations]`;
  `results.summary.generational_organization.scale.checks_total: expected 18
  got 24`;
  `results.summary.generational_organization.scale.exact_n6_min_events:
  missing`;
  `results.summary.generational_organization.scale.exact_n6_matches:
  missing`;
  `results.summary.generational_organization.counterexample_names: expected
  list length 4 got 7`;
  `results.summary.cross_family.family_A_invariants.scale_checks: expected
  18 got 24`;
  `results.summary.cross_family_module_note: expected non-empty string`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q
  experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`:
  rc1, `2 failed, 1 passed`. Failures:
  `test_module_exactness_and_schemas` -> `AttributeError: module 'run_all'
  has no attribute 'cross_family_study'` at `test_stage1_contract.py:51`;
  `test_verifier_and_tamper_contract` -> `verifier.validate(raw, results,
  DATA) == []` fails with the 11 old-schema errors above (first extra:
  `raw.generational_organization.scale.rows: expected list length 18 got
  24`).
- `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json`:
  rc1, `overall=FAIL`, 18 errors: 16 `manifest_hash_mismatch` entries covering
  `data_files`, `file_hashes` and `visualization_hashes` for raw/results,
  cross_family/generational/run_all/visualize, and the 4 visualization files,
  plus `verifier_failed` and `pytest_failed`. Details show Lean
  `compile_rc=0`/`axioms_rc=0` and viz `ok=true`, 3 SVGs, errors [].
- Manifest state: `manifest.json` sha256 `96b7d5b6...` still contains the
  pre-review hashes and `claim_count=9`; it predates the revised code, data,
  visualizations and notes. The final manifest will be regenerated by the
  final gate worker; **no checker PASS is claimed until that actual refresh**.
  `verifier.py` and `test_stage1_contract.py` must also be refreshed from the
  pre-review 18-check/`L+1`/`cross_family_module_note` schema, and the test's
  `run_all.cross_family_study()` helper (or test expectation) reconciled.

### Prior-art checks (external; no novelty claim)

- Hordijk, W., Hein, J., Steel, M. (2010), “Autocatalytic Sets and the Origin
  of Life”, *Entropy* 12(7):1733–1742, DOI `10.3390/e12071733`;
  https://www.mdpi.com/1099-4300/12/7/1733 (full HTML fetched and read).
  Section 2, “Autocatalytic Sets”, formally defines a reaction subset R as
  RA (every reaction in R catalyzed by at least one molecule involved in R),
  F-generated (every reactant in R constructible from food set F by
  successive reactions in R), and RAF if both; it notes RAF formalizes
  catalytic closure and is necessary but not sufficient for life/heredity.
  Used only as neighboring prior art; stage 1 makes no novelty claim over
  RAF/autocatalytic closure.
- Gravner, J., Griffeath, D. (1998), “Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems”, *Advances in Applied Mathematics*
  21(2):241–304, DOI `10.1006/aama.1998.0599`;
  https://math.ucdavis.edu/~gravner/papers/cagrowth.pdf (PDF fetched and
  read). Section 2 eq. (2.1) defines Threshold Growth on Z²; Theorem 1
  (PDF p. 6) states the Shape Theorem: linear spread, limiting shape,
  seed independence, convexity, polygon from finite initial seeds. These are
  synchronous lattice growth results; stage 1 uses finite asynchronous
  one-site-write local-event worlds with event-count budgets and makes no
  theorem-number/priority claim over Gravner–Griffeath.
- No theorem number is attributed to sources not fetched. (The Canterbury
  Hordijk–Steel PDF was not needed because the MDPI review full text was
  fetched.)

## Discovery note

The required discovery note was written to
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` with
`## Findings`, `## Surprises` and `## Open questions` sections containing the
concrete facts/measurements above and the gate-refresh open item. This is the
only `.pi` file edited; no code, data or manifest was edited.

## Residual risks / open verification gaps

1. **Gate refresh pending (main risk).** `verifier.py`,
   `test_stage1_contract.py` and `manifest.json` still reflect the
   pre-review 18-check/`L+1`/`cross_family_module_note` schema; verifier and
   pytest currently fail and `check_stage1.py` returns FAIL. The final gate
   worker must update them and regenerate the manifest from the current
   code/data/notes before any PASS claim.
2. Stored data were regenerated by the code-worker side; they match all
   in-memory `build_study()`/`run_all.build_raw()` outputs now, but recheck
   hashes if regenerated. `raw.json`/`results.json` are untracked in this
   notes-only change.
3. `AutonomousDialecticStage1.lean` formalizes the shared one-site-write
   first-writer/accumulation and combined two-predicate structure-growth
   bounds, not the two rule families' transition rules; exact BFS and
   counterexamples carry rule-specific necessity.
4. General stochastic/continuous/infinite-state/asymptotic organization,
   adaptive topology/observer discovery, universal shared-fabric principles
   and all physical/quantum/gravity/agency/selection lifts remain open and
   unclaimed.
5. Prior-art review is concept-level (threshold growth, RAF closure); no
   novelty or priority claim is made.
