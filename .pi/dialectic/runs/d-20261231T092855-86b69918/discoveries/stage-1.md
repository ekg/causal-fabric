# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic.
Notes: `notes/autonomous_organization/dialectic/stage1/`. Reworked after
independent auditor disapproval of commit `6aa4133b`; all auditor findings and
prior-reviewer corrections are addressed in the revised code/data/docs and
manifest. No code/data/tests/verifier/checker/Lean/prior files were edited by
this documentation rework; only the permitted Stage-1 notes, this discovery
note and the regenerated manifest were written.

## Findings

- **Auditor rejection fixes verified.**
  - Checker preservation now permits exactly this discovery note
    (`ALLOWED_EXACT_PATHS=(DISCOVERY_REL,)` in `check_stage1.py`); contract test
    `test_checker_preservation_allows_discovery_note` passes and
    `check_stage1.py --json` returns PASS from repo root and `/tmp`.
  - Star6 obstruction is absence of a 4-vertex simple path (max simple path
    3 vertices: leaf-hub-leaf), **not** inability of a role to neighbor a
    scaffold. Legal star witness
    `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]` with
    role0 adjacent to newly catalyzed scaffold3, chain3 `[1,0,3]`, chain4
    `None`; count-only goal on star reaches 5 while alternating goal is
    unreachable (1296 states).
  - Grid2x3 with `catalyze` disabled reaches the alternating-chain goal in 5
    events (`nucleate_1,grow_0,grow_3,role_2,role_4`; final chain
    `[2,1,4,3]`; 0 catalyze events), so final adjacency does not establish
    causal generation by catalysis.
  - Equal-cost intervention controls (idle vacant site 5, same prefix cost):
    generational retained `nucleate_1,disrupt_5` vs removed
    `nucleate_1,disrupt_1` (both prefix cost 2) gives retained post 4/total 6
    vs removed post 5/total 7; matched budget 6 retained true/removed false;
    no-op initial total 7 equals removed. Condensation retained
    `gather_1,condense_1,disrupt_5` vs removed
    `gather_1,condense_1,disrupt_1` (cost 3) gives retained post 4/total 7 vs
    removed post 6/total 9; matched budget 7 true/false; no-op total 9 equals
    removed (star uses seed 0). This isolates structural contribution from
    elapsed prefix cost; star generational values are null due to unreachable
    alternating goal.
  - Condensation organize rule is explicitly `organize 0/1/2 -> 4` if adjacent
    catalyst or role, **raw 1 permitted**; `organize_allowed_old_states
    [0,1,2]`; raw-using witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`;
    141/189 explicit scale schedules use the raw-site organize transition.
- **Generational family** (`generational_organization.py`, sha256
  `65bc11ef...`; exact finite BFS n=6 from raw monomers only): path6/cycle6/
  grid2x3 intact alternating goal in 5 events (path witness
  `nucleate_1,grow_0,role_2,catalyze_3,role_4`; organized counts
  `0,1,2,3,4,5`; chain `[1,2,3,4]`); removed total 7 (matched budget 5 fails);
  prevented unreachable; first role 2 intact/4 removed; recovery 1 on all 5
  goal sites path/cycle/grid2x3; star recovery empty.
- **Generational variants/scale**: path6 no_catalyze 7 (count-only 5; uses
  `disrupt_2`), no_grow 5, role_scaffold_only 5; symbolic relabeling preserves
  min 5 and witness; corrected law minimum events `max(L,5)` and capacity
  `n>=max(L,5)` on path/cycle for even L>=4, 24/24 schedules optimal, exact n6
  path BFS L4=5/L6=6; refutation counterexamples L6 n8 6 events (old predicted
  7), L8 n9 8 events (old predicted 9 and capacity n>=10 false), L4 n5 5 events
  (old capacity n>=6 false).
- **Resource condensation** (`resource_condensation.py`, sha256 `e0cd5a10...`):
  path/cycle/star/grid2x3 intact 6 events (path/cycle/grid witness
  `gather_1,condense_1,grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`;
  star seed 0); prevented unreachable; removed total 9 (matched budget 7
  fails); first catalyst 2; first role 3 intact/6 removed; recovery 1 on all 5
  goal sites all four graphs; threshold1 prevented 6; threshold3/no-grow/
  no-organize unreachable; 189/189 schedules optimal k+r+1; exact n6 BFS
  matches 2,3,4,5,6.
- **Cross-family direct synthesis**: `cross_family.build_study()` works
  directly with no compatibility wrapper, `first_role_removed_total` 4/6,
  `cross_family_module_note` absent, 9 shared principles, 6 tension keys;
  `run_all.build_raw()==raw.json`; `run_all.build_summary()==results.summary`.
- **Lean** (`AutonomousDialecticStage1.lean`, sha256 `dd43204d...`): compiles
  rc0; axioms `first_writer_necessity` `[propext, Quot.sound]`,
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` `[propext, Classical.choice,
  Quot.sound]`; no forbidden tokens; arbitrary finite n/Q one-site-write
  worlds and combined two-predicate structure sites.
- **Prior art (no novelty claim)**: Gravner & Griffeath 1998 (*Adv. Appl.
  Math.* 21(2):241-304, DOI 10.1006/aama.1998.0599) Section 2 eq. (2.1)
  threshold growth, Theorem 1 Shape Theorem (PDF p. 6); Hordijk, Hein & Steel
  2010 (*Entropy* 12(7):1733-1742, DOI 10.3390/e12071733) Section 2
  RA/F-generated/RAF definitions (necessary not sufficient for life). Both
  primary sources fetched and read.
- **Final gates (actual)**: verifier PASS (12 checks, 0 errors, 298 tamper
  probes, 8 categories); pytest 6 passed; `visualize.py --check --json` ok=true
  for 3 SVGs (`raw_sha256=6fcff0f7...`, `metadata_sha256=f1914c80...`); Lean
  compile/axioms rc0; `check_stage1.py --json` PASS with `errors=[]` from repo
  root and `/tmp`; manifest regenerated last with exact hashes, claim_count 9
  and matching claim_sha256. All final gates pass against the refreshed
  manifest.

## Surprises

- Star6 has a legal history where a role neighbors a newly catalyzed scaffold
  (role0 adjacent scaffold3, chain3 `[1,0,3]`) yet no length-4 alternating
  chain exists because star6 has no 4-vertex simple path.
- Grid2x3 reaches the alternating goal without catalysis, so final adjacency
  is not causal generation; path6 no-catalysis costs 7 vs 5.
- Removed histories return exactly to initial, so total-min differences could
  be mistaken for prefix cost; equal-cost retained-vs-removed/no-op controls
  show the formed structure reduces remaining cost (generational 4 vs 5;
  condensation 4 vs 6) at matched prefix cost.
- The condensation raw-organize transition is pervasive (141/189 schedules)
  and the old docstring excluding raw sites conflicted with code.
- Old `L+1` scale formula fails at L>=6 because the chain itself supplies
  enough scaffolds/roles; L=4 needs a third scaffold site, giving `max(L,5)`.
- Condensation count goal is topology-invariant across path/cycle/star/grid,
  while the generational alternating goal distinguishes star via simple-path
  capacity; no-grow/role-scaffold-only path6 still reaches 5, and threshold1
  removes the condensation prevention boundary while threshold3 on degree-2
  path is impossible.

## Open questions

- Which structural necessities hold across arbitrary local rule classes beyond
  the shared one-site-write first-writer/accumulation and two-predicate bounds?
  Family-specific rules remain carried by exact BFS/counterexamples, not Lean.
- Stochastic/continuous/infinite-state/asymptotic organization without a
  global clock or metric; Stage 1 is finite deterministic exact only.
- Is adjacency/generation (not merely counts) needed for cumulative
  organization generally, and how to compare organization profiles across rule
  families without a single scalar?
- Adaptive-topology and observer-relative discovery tests; universal
  shared-fabric laws; all physical/quantum/gravity/agency/evolutionary-selection
  lifts remain unclaimed and require explicit additional axioms.
