# Stage 1 Status — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Rework after independent auditor
disapproval of commit `6aa4133b`; scientific and documentation corrections are
complete and final gates pass. This rework wrote only the permitted Stage-1
notes, the mandatory discovery note and the regenerated manifest; it did not
edit code, data, tests, verifier, checker, Lean or prior files.

## Current measured status

- **Generational family** (`generational_organization.py`, sha256
  `65bc11ef185e803e21757061eea02aac3b662b3b71745911e244627fa0986466`):
  path/cycle/grid2x3 intact alternating-chain goal in 5 events (path witness
  `nucleate_1,grow_0,role_2,catalyze_3,role_4`; organized counts
  `0,1,2,3,4,5`; chain `[1,2,3,4]`); grid2x3 witness
  `nucleate_1,grow_0,grow_3,role_2,role_4` chain `[2,1,4,3]`; star6
  alternating-chain goal unreachable (1296 states) because star6 has no
  4-vertex simple path (max simple path 3 vertices), **not** because roles
  cannot neighbor scaffolds: legal star witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]`,
  role0 adjacent newly catalyzed scaffold3, chain3 `[1,0,3]`, chain4 `None`;
  star count-only goal 5 (`nucleate_0,grow_1,grow_2,role_3,role_4`); removed
  total 7 on path/cycle/grid (matched budget 5 fails); prevented unreachable;
  first role intact 2, removed total 4; no_catalyze 7; no_grow 5;
  role_scaffold_only 5; representation invariant true.
- **Equal-cost controls (generational, idle site 5):** retained prefix
  `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (both cost 2):
  retained post remaining 4 / total 6, removed post 5 / total 7; matched
  budget 6 retained succeeds and removed fails; no-op initial control total 7
  equals removed total. Path/cycle/grid consistent; star values null because
  the alternating-chain goal is unreachable.
- **Grid no-catalyze control:** grid2x3 reaches alternating goal in 5 events
  with `catalyze` disabled (witness `nucleate_1,grow_0,grow_3,role_2,role_4`;
  final chain `[2,1,4,3]`; 0 catalyze events), so final adjacency is not
  causal generation by catalysis.
- **Corrected generational scale law:** minimum events `max(L,5)` and capacity
  `n>=max(L,5)` on path/cycle for even `L>=4`; 24/24 explicit schedules over
  n in {5,6,8,10,12}, L in {4,6,8} with `n>=max(L,5)` are optimal; exact n6
  path BFS matches L4=5 and L6=6. Refutation counterexamples: L6 n8 6 events
  (old predicted 7), L8 n9 8 events (old predicted 9 and capacity n>=10
  false), L4 n5 5 events (old capacity n>=6 false).
- **Resource condensation** (`resource_condensation.py`, sha256
  `e0cd5a10555ef9c61c2ac215f07775f80556dd2e58b0f40b6009d1cdccdf0eff`): all
  four topologies path/cycle/star/grid2x3 intact 6, prevented unreachable,
  removed total 9 (matched budget 7 fails); first catalyst 2; first role 3,
  removed total 6; threshold1 prevented 6; threshold3, no-grow and no-organize
  unreachable; recovery 1 on all 5 goal sites; scale 189/189 schedules optimal
  (k+r+1); exact n6 BFS matches 2,3,4,5,6.
- **Condensation organize rule:** `organize 0/1/2 -> 4` if adjacent catalyst
  or role, raw 1 permitted; `organize_allowed_old_states=[0,1,2]`; raw-using
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`; 141/189 scale
  schedules use the raw-site organize transition.
- **Equal-cost controls (condensation, idle site 5, all four graphs):**
  retained prefix `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3; star uses seed 0): retained post 4 / total 7,
  removed post 6 / total 9; matched budget 7 retained succeeds and removed
  fails; no-op initial control total 9 equals removed total.
- **Cross-family synthesis:** direct `cross_family.build_study()` works with
  no compatibility wrapper; `first_role_removed_total` 4 generational /
  6 condensation; `cross_family_module_note` absent; 9 shared principles and
  6 tension keys; shared principles qualify path/cycle/grid2x3, record the
  generational star simple-path exception, the grid no-catalyze boundary and
  equal-cost controls, and cite `direct_raw` from the preserved parent rather
  than re-running it. `run_all.build_raw()` equals stored `data/raw.json`.
- **Stored data:** `data/raw.json` schema `autonomous_dialectic_stage1_v1`,
  279976 bytes, sha256
  `6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`, 43947
  bytes, sha256
  `eef635d71718de8a3a74997b103d637ac51d2459aba678c6acc9b42196bf0988`.
  `results.data_files.raw.json` equals the raw hash; direct builds and
  `run_all.build_raw()`/`build_summary()` match the stored artifacts.

## Final gate results (actual, verified)

- `verifier.py --json`: **PASS**, rc0, 12 checks, `errors=[]`, 298 tamper
  probes, 8 tamper categories, `tamper_failures=[]`.
- `pytest -q .../test_stage1_contract.py`: **6 passed** (rc0).
- `visualize.py --check --json`: **ok=true**, 3 SVGs, `errors=[]`,
  `raw_sha256=6fcff0f7...`, `semantics_sha256=e921691e...`,
  `metadata_sha256=f1914c80...`.
- Lean `AutonomousDialecticStage1.lean`: compile rc0, axioms rc0, forbidden
  tokens `[]`; three mapped theorems verified with standard axioms only.
- `check_stage1.py --json`: **overall=PASS**, `errors=[]`, from both repository
  root and `/tmp` after manifest regeneration. Manifest covers all required
  Stage-1 code/data/docs/visualizations, agenda, root docs and discovery note
  with exact hashes, `claim_count=9`, exact `claim_sha256`, and actual
  verifier tamper counts (298/8).

## Scope, residual risks and open items

- Finite deterministic exact local-event worlds only; no primitive global
  clock, metric, lattice, physical curvature, quantum, gravity, agency or
  evolutionary-selection claim. Low-diameter topology is not equated with
  spatial dimension.
- `AutonomousDialecticStage1.lean` formalizes shared one-site-write
  first-writer/accumulation and combined two-predicate structure-growth bounds;
  family-specific transition rules are carried by exact BFS and
  counterexamples, not Lean.
- General stochastic/continuous/infinite-state/asymptotic organization,
  adaptive topologies/observer-relative discovery, universal shared-fabric
  laws and all physical/quantum/gravity/agency/selection lifts remain open and
  unclaimed.
- Prior-art context only (Gravner–Griffeath 1998; Hordijk–Hein–Steel 2010);
  no novelty claim. All final gates pass against the refreshed manifest.
- No files are staged in git (`git diff --cached --name-only` is empty).

## Files written by this rework

`notes/autonomous_organization/dialectic/stage1/{orientation.md,report.md,
STATUS.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,
theorem_map.tsv,discoveries.md}`,
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`, and
`experiments/autonomous_organization/dialectic/stage1/manifest.json`.
