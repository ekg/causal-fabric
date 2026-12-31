# Stage 1 Dispositions — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Independent auditor rejected commit
`6aa4133b` (verdict `disapproved`, audit `07812db8-fb5e-49a4-92e8-479ecd88be03`;
report in `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). Each auditor finding, prior-reviewer correction and
agenda/seeds item is disposed below with the final measured evidence. All
Stage-1 gates pass in the final state; gate/probe counts are validation
scaffolding, not conceptual progress.

## Auditor rejection findings

- **Checker rejected mandatory discovery note — RESOLVED.** The committed
  `check_stage1.py:43-46,291-305` omitted the permitted discovery-note path from
  preservation checks. Revised `check_stage1.py` defines
  `ALLOWED_EXACT_PATHS=(DISCOVERY_REL,)` for
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` only;
  every other `.pi` path remains disallowed. Contract test
  `test_checker_preservation_allows_discovery_note` passes, and
  `check_stage1.py --json` returns `overall=PASS` with `errors=[]` from both
  repository root and `/tmp` after final manifest regeneration.
- **False star recursion/adjacency conclusion — RESOLVED.** The claim that star
  roles cannot neighbor scaffolds was false. The actual obstruction is that
  star6 has no 4-vertex simple path (max simple path 3 vertices, leaf-hub-leaf),
  making the length-4 alternating goal impossible regardless of states. Legal
  star witness `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` is independently
  recomputed: all events enabled, final state `[3,2,1,2,0,0]`, final counts raw
  1 / scaffold 2 / role 1 / vacant 2, role0 adjacent to newly catalyzed
  scaffold3, chain length 3 `[1,0,3]`, chain length 4 `None`. Star count-only
  goal still reaches 5 (`nucleate_0,grow_1,grow_2,role_3,role_4`). Code
  comments, raw/results, verifier checks, visualizations and notes now state
  this correction.
- **Final adjacency versus causal generation — RESOLVED.** Grid2x3 with
  `catalyze` disabled reaches the alternating-chain goal in 5 events via
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final state `[2,2,3,2,3,0]`, final
  chain `[2,1,4,3]`, zero catalyze events. Thus final adjacency does not
  establish causal generation by catalysis; catalysis remains a cost-saving
  route on path6 (7 vs 5 events), not a universal necessity for final
  adjacency. Verifier has a dedicated `grid_no_catalyze_control_recomputed`
  check.
- **Resource-effect interpretation needed equal-cost controls — RESOLVED.**
  Both removed histories return to initial, so their reported overhead could
  also arise from equally long no-op prefixes. Revised code/data include
  equal-prefix-cost retained/removed controls plus no-op initial controls using
  idle vacant site 5:
  - Generational path/cycle/grid2x3: retained prefix
    `nucleate_1,disrupt_5` (cost 2, idle no-op) leaves the formed structure
    with post-prefix goal min 4 and total min 6; removed prefix
    `nucleate_1,disrupt_1` (cost 2, returns to initial) has post min 5 and
    total 7; at matched budget 6 retained succeeds and removed fails. No-op
    initial control `disrupt_5,disrupt_5` (cost 2, returns initial) has total 7,
    equal to removed total. Star6 alternating-chain values remain null, with
    retained idle no-op and removed return-to-initial still verified.
  - Condensation all four topologies including star: retained prefix
    `gather_1,condense_1,disrupt_5` (cost 3) leaves the formed structure with
    post min 4 and total 7; removed prefix `gather_1,condense_1,disrupt_1`
    (cost 3, returns initial) has post min 6 and total 9; at matched budget 7
    retained succeeds and removed fails; no-op initial control total 9 equals
    removed total (star uses seed 0 for gather/condense/disrupt).
  Because prefix cost and event types are matched and the no-op initial control
  equals the removed total, the retained-versus-removed difference is
  attributable to the causal intervention on the formed structure rather than
  elapsed prefix cost. Verifier check `equal_cost_controls_recomputed` and
  contract assertions verify every field.
- **Condensation organize rule conflict — RESOLVED.** The old docstring
  excluded organizing raw sites while the implementation allowed it. The rule
  is now documented and stored explicitly as `organize 0/1/2 -> 4` if adjacent
  catalyst or role, **raw 1 permitted**, with
  `organize_allowed_old_states=[0,1,2]`. Raw-using witness
  `gather_1,condense_1,organize_0` is enabled, acts on old state 1 and yields
  `[4,3,1,0,0,0]`; it is disabled under a raw-forbidden variant. 141 of 189
  explicit scale schedules use the raw-site organize transition; verifier
  check `condensation_organize_raw_recomputed` and
  `verifier.organize_raw_facts()` confirm allowed states, witness, final state,
  enabled/forbidden behavior and 141/189 count.
- **Documentation and orientation correction — RESOLVED.** `STATUS.md`,
  `report.md`, `evidence_record.md`, `dispositions.md`, `claims.tsv`,
  `ASSUMPTIONS.md`, `discoveries.md` and the mandatory discovery note now
  report actual final gate results (verifier 12 checks/0 errors/298 probes/8
  categories; pytest 6 passed; visualize ok=true/3 SVGs; Lean rc0 standard
  axioms; checker PASS root and `/tmp`; manifest regenerated last with exact
  hashes, claim_count 9 and claim_sha256). The initial pass lacked a pre-work
  orientation record; `orientation.md` is now a compliant rework orientation
  stating the five AGENTS/DIRECTION points and transparently recording that
  process defect without retrospective claims.

## Prior reviewer P0/P1/P2 corrections retained

- **P0 scale law — RESOLVED.** Old `L+1` events / `n>=L+2` capacity is refuted.
  Corrected law: minimum events `max(L,5)`, capacity `n>=max(L,5)` on
  path/cycle for even `L>=4`. `checks_total=24` schedules over path/cycle
  n in {5,6,8,10,12}, L in {4,6,8} with `n>=max(L,5)`, all optimal; exact n6
  path BFS checks L4=5 and L6=6; explicit counterexamples
  `L6_n8_refutes_L_plus_1` (6 events, scaffold3/role3, old predicted 7),
  `L8_n9_refutes_L_plus_1_and_capacity` (8 events, scaffold4/role4, old
  predicted 9 and capacity n>=10 false), and
  `L4_n5_refutes_n_ge_L_plus_2_capacity` (5 events, scaffold3/role2, old
  capacity n>=6 false).
- **P1 cross-family — RESOLVED.** Direct `cross_family.build_study()` works
  with no compatibility wrapper; `first_role_removed_total` is 4 generational /
  6 condensation; `cross_family_module_note` is absent; 9 shared principles
  and 6 tension keys; `run_all.build_raw()` equals stored raw. Shared
  principles qualify path/cycle/grid2x3, record the star simple-path exception,
  grid no-catalyze boundary and equal-cost controls, and cite the preserved
  parent direct-role boundary rather than overgeneralizing.
- **P2 documentation/manifest — RESOLVED.** Stage-1 notes and claims now state
  consistent hashes, schedule counts, direct cross-family build results and
  actual final gate results. Final manifest regenerated last with exact hashes
  for required Stage-1 code/data/docs/visualizations, agenda, root docs and
  discovery note; `claim_count=9`; `claim_sha256` matches `claims.tsv`;
  `verifier_tamper_floor` records actual 298 probes / 8 categories.

## Agenda and seed dispositions

- **Autonomous formation (no supplied/installed structure) — RESOLVED in the
  declared worlds.** Generational and condensation families start from raw
  monomers only under uniform local one-site-write events; no installation
  action or initial scaffold/catalyst/role exists. Path/cycle/grid2x3
  generational nucleate/grow/role in 5 events (`nucleate_1,grow_0,role_2,
  catalyze_3,role_4` on path; counts `0,1,2,3,4,5`; chain `[1,2,3,4]`); all
  four condensation topologies form catalyst+role in 6 events
  (`gather_1,condense_1,grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`
  path/cycle/grid; star seed 0). Growth traces show ordered first-writer
  sequences, not a supplied structure.
- **Intact/prevented/removed with equal-cost controls — RESOLVED with
  boundaries.** Generational budget 5 intact succeeds in 5; prevented single
  raw unreachable; removed (`nucleate_seed,disrupt_seed`, cost 2, returns
  initial) total min 7 and matched budget 5 fails. Condensation budget 7
  intact succeeds in 6; prevented unreachable; removed
  (`gather_seed,condense_seed,disrupt_seed`, cost 3, returns initial) total min
  9 and matched budget 7 fails. Equal-cost controls isolate structural
  contribution: generational retained post 4/total 6 vs removed 5/7, matched
  budget 6 true/false, no-op 7; condensation retained 4/7 vs removed 6/9,
  matched 7 true/false, no-op 9. First role intact 2/removed 4 (generational)
  and 3/6 (condensation), prevented unreachable. Generational star6 is a
  recorded boundary: alternating-chain goal unreachable because star6 has no
  4-vertex simple path (max 3 vertices), not because roles cannot neighbor
  scaffolds (legal witness role0 adjacent newly catalyzed scaffold3, chain3
  `[1,0,3]`, chain4 `None`), while count-only goal reaches 5.
- **Cumulative organization (not static/noisy/isolated repair) — RESOLVED with
  scope boundary.** Generational path growth trace organized counts
  `0,1,2,3,4,5` strictly cumulative and ends in alternating chain `[1,2,3,4]`;
  condensation path catalyst+role counts `0,0,1,2,3,4,5` across 6 events. Every
  goal site recovers from single-site disruption in 1 local event on
  generational path/cycle/grid2x3 and condensation all four topologies; star
  generational has no goal state so recovery is empty. Grid2x3 no-catalyze
  control reaches alternating goal in 5 events without catalysis, showing final
  adjacency is not causal generation by catalysis.
- **Rule/topology/representation/scale — RESOLVED/PARTIALLY SCOPED.**
  Generational path6 variants: `no_catalyze` min 7 (count-only 5; uses
  `disrupt_2`), `no_grow` 5, `role_scaffold_only` 5; grid2x3
  `allow_catalyze=False` reaches alternating goal in 5 events. Condensation
  path6 variants: threshold1 prevented reaches 6; threshold3, no-grow and
  no-organize intact unreachable. Topology: condensation cost profile invariant
  across path/cycle/star/grid; generational path/cycle/grid2x3 share cost-5
  alternating goal, star blocks through simple-path capacity while count-only
  remains 5. Representation relabeling preserves generational min 5 and witness.
  Corrected generational scale `max(L,5)`/`n>=max(L,5)` verified by 24/24
  optimal schedules and explicit L4/L6/L8 refutation counterexamples; exact n6
  path BFS matches L4=5/L6=6. Condensation 189/189 schedules achieve k+r+1
  optimally and exact n6 BFS matches 2,3,4,5,6; organize rule accepts old
  states 0/1/2 with raw permitted (141/189 scale schedules use raw-site
  organize). General all-rule/infinite/asymptotic claims remain open.
- **Cross-family synthesis — RESOLVED for the two declared families.** Direct
  `cross_family.build_study()` reads `first_role_removed_total` 4/6 without
  alias/KeyError; `run_all.build_raw()` equals stored `data/raw.json`; 9 shared
  principles and 6 tension keys; equal-cost controls, star path-obstruction
  correction, grid no-catalyze boundary and condensation organize rule are
  included. General cross-family/universal claims remain scoped/open.
- **Lean necessity — RESOLVED for shared local-write bounds, SCOPED.**
  `AutonomousDialecticStage1.lean` compiles rc0; theorem_map declarations
  `first_writer_necessity` `[propext, Quot.sound]`,
  `autonomous_accumulation_lower_bound` `[propext, Classical.choice,
  Quot.sound]` and `combined_structure_growth_lower_bound` `[propext,
  Classical.choice, Quot.sound]` verified via `#print axioms`; helpers
  `new_active_mem_writes`, `newly_active_sites_lower_bound` and
  `applyEvent_eq_of_ne` verified; no `sorry`/`admit`/`native_decide`/`unsafe`/
  custom `axiom` tokens. Proves one-site-write first-writer/accumulation and
  combined two-predicate structure-growth lower bounds over arbitrary finite
  n/Q local-event worlds. Family-specific transition rules are not additionally
  formalized; their necessity is finite exact BFS plus counterexamples.
- **Counterexamples — RECORDED.** Generational: star simple-path obstruction
  (max path 3 vertices; legal role-scaffold adjacency witness), grid2x3
  no-catalyze alternating goal in 5 (final adjacency != causal generation),
  no_catalyze path6 cost 7 with disrupt, no_grow/role_scaffold_only cost 5,
  scale refutations L6 n8 / L8 n9 / L4 n5. Condensation: threshold1 single raw
  reaches 6, threshold3 degree-2 path unreachable, no catalyst growth/no
  organize unreachable, organize raw transition documented (141/189 schedules).
  Preserved parent `direct_raw` role boundary cited from
  `notes/autonomous_organization/claims.tsv` AA-06 and
  `autonomy_worlds.py:275-282`, not re-run here. These establish that
  scaffold/catalyst/growth/threshold necessity is rule- and
  topology-conditioned, not universal.
- **Fan-out — EXECUTED across two rule families/variants and shared Lean;
  STILL LIMITED.** Explored generational scaffold/role vs resource condensation
  token/catalyst; four topologies (path/cycle/star/grid2x3); rule variants;
  representation relabeling; scale schedules; matched intact/prevented/removed
  with equal-cost structural controls; single-site recovery; shared Lean
  bounds; direct cross-family synthesis; targeted prior-art verification
  (Gravner–Griffeath 1998; Hordijk–Hein–Steel 2010; no novelty claim). Not
  covered by Stage-1 code: stochastic/continuous/infinite-state/adaptive-
  topology worlds, blinded discovery labs, family-specific Lean rule
  formalization. Agenda immediate deliverables are finite exact evidence with
  explicit scope limits, not a completed general theory.
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, physical curvature, quantum, gravity, agency or
  evolutionary-selection claim; finite deterministic local-event worlds only;
  low-diameter star/grid not equated with dimension. Any lift requires explicit
  additional axioms and remains unclaimed. Prior results and prior files were
  not edited.
- **No single scalar / success criteria — RESOLVED in scope.** Static/noisy/
  isolated proxies are excluded by cumulative growth + alternating chain +
  single-site repair; counts alone fail on star (count-only 5 vs alternating
  goal unreachable) and final adjacency without catalysis appears on grid2x3.
  Equal-cost controls separate structural contribution from elapsed prefix
  cost. Validation counts (BFS checks, 24/189 schedules, 298 tamper probes,
  6 tests, Lean rows) are scaffolding, not progress measures.
- **Final gate state — COMPLETE, all gates pass.** Verifier PASS (12 checks,
  0 errors, 298 tamper probes, 8 categories); pytest 6 passed; visualize
  ok=true with 3 SVGs; Lean compile/axioms rc0; manifest regenerated last with
  exact hashes, claim_count 9 and claim_sha256; checker PASS from repo root and
  `/tmp`.
