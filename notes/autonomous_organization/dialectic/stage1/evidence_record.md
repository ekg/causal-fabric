# Stage 1 Evidence Record — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1, reworked after independent auditor
disapproval of commit `6aa4133b`. Governing reads performed first:
`AGENTS.md`, `DIRECTION.md` (in full), `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, and the revised Stage-1 code/data/verifier/
tests/checker/Lean/visualizations/notes.

**Audit source note.** The task-referenced
`notes/autonomous_organization/dialectic/stage1/audit/independent_review.md`
is not present in the workspace (`ENOENT`). The independent auditor report was
read from `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`
(`stages[0].audit`): verdict `disapproved`,
`at=2026-12-31T10:47:53.728Z`, `auditId=07812db8-fb5e-49a4-92e8-479ecd88be03`,
provider `openai-codex/gpt-6.3-astra`. Its findings and the task's prior-reviewer
P0/P1/P2 items were the basis for the corrections below. This rework wrote only
the permitted Stage-1 notes, the mandatory discovery note and the regenerated
manifest; no code, data, tests, verifier, checker, Lean or prior files were
edited here.

## Artifacts inspected (current hashes)

| path | sha256 | notes |
|---|---|---|
| `experiments/autonomous_organization/dialectic/stage1/generational_organization.py` | `65bc11ef185e803e21757061eea02aac3b662b3b71745911e244627fa0986466` | 36845 bytes; corrected star simple-path witness, grid no-catalyze control, equal-cost controls, corrected scale law max(L,5), 24 schedules, 7 counterexamples |
| `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py` | `e0cd5a10555ef9c61c2ac215f07775f80556dd2e58b0f40b6009d1cdccdf0eff` | 20061 bytes; organize 0/1/2 -> 4 with raw 1 permitted, organize_allowed_old_states [0,1,2], equal-cost controls, 189 schedules |
| `experiments/autonomous_organization/dialectic/stage1/cross_family.py` | `5cde1e83541138ba09ff5af78d4fcb38f46543ab2fd3fe0ea4d12540860ac78a` | 15053 bytes; direct build, first_role_removed_total read directly (4/6), equal-cost synthesis, star path exception, grid no-catalyze boundary, organize rule |
| `experiments/autonomous_organization/dialectic/stage1/run_all.py` | `4c58f1d190114e143be4cc8d8249894004b4b1c88f04adcdc5c4c1574d92a0e0` | 9996 bytes; calls three studies directly; build_raw/build_summary match stored data |
| `experiments/autonomous_organization/dialectic/stage1/verifier.py` | `c6343c729d045dcaf44923c28691179216118da150b10a569d3ecae89890bc14` | 132974 bytes; stdlib-only independent verifier, 12 checks, 298 tamper probes/8 categories, auditor-rework checks |
| `experiments/autonomous_organization/dialectic/stage1/visualize.py` | `6c839557001d9ff93ff25e308892e363c6c4f2d62a917da9ab144656ae9cec53` | 75669 bytes; 3 accessible SVG figures + metadata; `--check --json` ok |
| `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean` | `dd43204d9cf51669cf415f8dba1b7f7306503b13408a4ee56d54020c9a974e2c` | 9838 bytes; shared local-event necessity (three mapped theorems + helpers), unchanged |
| `experiments/autonomous_organization/dialectic/stage1/check_stage1.py` | `7aba80ae02cdfec41d8fd37b5abdd1ca2e43757d9ea21bc72d62faa9708ef9df` | 18443 bytes; cwd-independent contract checker; allows exact discovery-note path in preservation check |
| `experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py` | `095abc08d1c9354c9074e3e1eed9a3e403441a22b5af252ff4e29ff9432b033d` | 38295 bytes; 6 contract test functions including auditor-rework and checker-preservation tests |
| `experiments/autonomous_organization/dialectic/stage1/data/raw.json` | `6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116` | 279976 bytes; schema `autonomous_dialectic_stage1_v1`; exact new raw hash checked by verifier/tests |
| `experiments/autonomous_organization/dialectic/stage1/data/results.json` | `eef635d71718de8a3a74997b103d637ac51d2459aba678c6acc9b42196bf0988` | 43947 bytes; schema `autonomous_dialectic_stage1_results_v1`; data_files.raw.json matches raw hash |
| `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json` | `f1914c8005868b0fcbe7fa697937ad84a1ddd6d3b307cd60d765d1220faace2a` | 553921 bytes; 3 SVG figures + semantic values |
| `notes/autonomous_organization/dialectic/stage1/visualizations/generational_growth.svg` | `1f42092f5a003304cdbb80889848898c269c86eb7de811b31bc6265012e88887` | 53147 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/family_comparison.svg` | `8ae0f96efd767a61ca90a2a7874933e037fdfe06fb4ac814ffbfae0b9ed01d4a` | 81971 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/rule_scale_boundaries.svg` | `d7619913ca534de86fefdd988b9a675d2ea81c28f8cde2a62305e74c00c4cb30` | 30200 bytes |
| `experiments/autonomous_organization/autonomy_core.py` | `381f1a5209908215678095168df296d602a0fc86b5be91cea7fa6f6a95df66b6` | 5133 bytes; preserved parent exact local-event semantics |
| `experiments/autonomous_organization/autonomy_worlds.py` | preserved parent; not edited | contains `direct_raw` boundary at lines 275-282 |
| `experiments/autonomous_organization/AutonomousOrganization.lean` | `e3d5a014cafb8b3b1388c52ea8df541628a8e9675486e46d6353f06b319e85fe` | 4741 bytes; prior refocus Lean artifact preserved |

Root docs at final check: `AGENTS.md`
`8569c5da80b145d7ef3df642f7c988c70d266bf22e8ef51153f4c64d853be5ca`,
`DIRECTION.md`
`7f096e188e5928cf39502dddbe5a4b7951fb5fd8f313486453d14522a1b7be98`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`
`939974648a5482ee44463e7046aa9f56508b9e6759f71cac9b06fe2c08ecb1da`,
`manuscript_necessary_fabric.md`
`c2507d0717df79fe08c30f79b2906f5761fe37707fe51834834f6cb899055816`.
All Stage-1 note hashes, discovery-note hash, agenda/root-doc hashes and
visualization/data/code hashes are recorded in the regenerated
`experiments/autonomous_organization/dialectic/stage1/manifest.json`.

## Corrections verified in the revised artifacts

- **Star obstruction corrected (not role-scaffold adjacency).** Star6 has no
  4-vertex simple path: `longest_simple_path_vertices` returns 3
  (leaf-hub-leaf), and `star_has_4_vertex_simple_path=false`. Legal history
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` is enabled step by step,
  final state `[3,2,1,2,0,0]`, counts raw 1 / scaffold 2 / role 1 / vacant 2,
  role_sites `[0]`, scaffold_sites `[1,3]`, newly catalyzed `[3]`,
  adjacency `{"0":[1,3]}`, role adjacent newly catalyzed true, chain3
  `[1,0,3]`, chain4 `None`, alternating goal false. Star count-only goal
  reaches 5; alternating-chain goal unreachable after 1296 states.
  Verifier check `star_role_scaffold_adjacency_witness_recomputed` and test
  assertions recompute this independently.
- **Grid2x3 no-catalyze control.** `intact_no_catalyze_grid`: allow_catalyze
  false, goal reachable in 5, witness
  `nucleate_1,grow_0,grow_3,role_2,role_4`, all events enabled, 0 catalyze
  events, final `[2,2,3,2,3,0]`, final chain `[2,1,4,3]`, goal true.
  Verifier check `grid_no_catalyze_control_recomputed`.
- **Equal-cost intervention controls.** Verified for generational
  path/cycle/grid2x3 (retained prefix `nucleate_1,disrupt_5`, removed
  `nucleate_1,disrupt_1`, both cost 2; retained post 4/total 6 vs removed 5/7;
  matched budget 6 true/false; no-op total 7 equals removed; idle no-op,
  return-to-initial and all-events-enabled true) and condensation all four
  graphs (retained `gather_1,condense_1,disrupt_5`, removed
  `gather_1,condense_1,disrupt_1`, both cost 3; retained post 4/total 7 vs
  removed 6/9; matched budget 7 true/false; no-op total 9 equals removed).
  Star generational values are null due to unreachable alternating goal, while
  idle no-op / return-to-initial remain true. Verifier check
  `equal_cost_controls_recomputed`; cross-family equal-cost synthesis matches.
- **Condensation organize rule.** `organize_allowed_old_states=[0,1,2]`;
  `rule_summary` states `organize 0/1/2 -> 4 if adjacent catalyst or role (raw 1
  permitted)`. Raw-using witness `gather_1,condense_1,organize_0` acts on old
  state `[1]`, is enabled, yields `[4,3,1,0,0,0]`, and is disabled under a
  raw-forbidden variant. `verifier.organize_raw_facts()` reports
  `scale_rows_total=189`, `scale_rows_using_organize_on_raw=141`,
  `expected_scale_rows_using_organize_on_raw=141`. Verifier check
  `condensation_organize_raw_recomputed`.
- **Corrected generational scale law.** `min_events_formula="max(L,5)"`,
  `capacity_formula="n >= max(L,5)"`, `checks_total=24`,
  `all_schedules_optimal=true`; exact n6 path checks L4=5 and L6=6 both match;
  refutation counterexamples L6 n8 (6 events, scaffold3/role3, old predicted 7),
  L8 n9 (8 events, scaffold4/role4, old predicted 9 and capacity n>=10 false),
  L4 n5 (5 events, scaffold3/role2, old capacity n>=6 false).
- **Checker preservation fix.** `check_stage1.py` has
  `ALLOWED_EXACT_PATHS=(DISCOVERY_REL,)`; uses
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  Contract test `test_checker_preservation_allows_discovery_note` passes.
- **Documentation aligned to final state.** All Stage-1 notes report the
  actual final gate outputs below, and the manifest was regenerated last from
  the final artifacts. The initial pass's missing pre-work orientation is
  transparently recorded in `orientation.md` as a process defect corrected for
  the rework.

## In-memory consistency check

Command (from repo root, `PYTHONDONTWRITEBYTECODE=1`, no file writes): import
the three study modules and `run_all`, load stored raw/results, compare.

Results:

- raw sha256 = `6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116`
- results sha256 = `eef635d71718de8a3a74997b103d637ac51d2459aba678c6acc9b42196bf0988`
- `generational_organization.build_study() == raw["generational_organization"]` true
- `resource_condensation.build_study() == raw["resource_condensation"]` true
- `cross_family.build_study() == raw["cross_family"]` true
- `run_all.build_raw() == raw.json` true
- `results["data_files"]["raw.json"] == raw sha256` true
- `run_all.build_summary(gen, con, cross) == results["summary"]` true
- Lean theorem list in summary = `["first_writer_necessity",
  "autonomous_accumulation_lower_bound",
  "combined_structure_growth_lower_bound"]`
- cross shared principles count 9; tension keys
  `["autonomous_vs_supplied","cumulative_not_isolated",
  "intact_prevented_removed","physical_lifts",
  "rules_topology_representation_scale","universal_necessity"]`

## Commands run and exact results

### Independent verifier

Command (repo root):
`PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/verifier.py --json`

Result: rc0. JSON summary:

- `status`: `PASS`, `errors`: `[]`, `tamper_failures`: `[]`
- `tamper_probes`: `298`
- `tamper_categories` (8): `auditor_rework`, `condensation_rule_scale`,
  `condensation_topology`, `cross_family`, `generational_rule_scale`,
  `generational_topology`, `results`, `results_hash`
- `tamper_coverage_minima`: `{"categories": 6, "total": 25}`
- `checks` (12): `raw_schema`,
  `generational_independent_bfs_topology_repair`,
  `generational_rule_representation_scale`,
  `star_role_scaffold_adjacency_witness_recomputed`,
  `grid_no_catalyze_control_recomputed`, `equal_cost_controls_recomputed`,
  `condensation_independent_bfs_topology_repair`, `condensation_rule_scale`,
  `condensation_organize_raw_recomputed`, `cross_family_direct_keys_and_equal_cost`,
  `results_summary_consistency`, `raw_hash_exact_new_raw`

### Contract tests

Command (repo root):
`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`

Result: rc0, `6 passed`. Test functions:
`test_module_exactness_and_schemas`,
`test_direct_cross_family_and_corrected_scale_values`,
`test_verifier_and_tamper_contract`,
`test_visualization_accessibility_and_semantics`,
`test_auditor_rework_new_fields`,
`test_checker_preservation_allows_discovery_note`.

### Visualization determinism / accessibility

Command (repo root):
`PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`

Result: rc0, `ok=true`, `checked_svg_count=3`, `errors=[]`,
`raw_sha256=6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116`,
`semantics_sha256=e921691ec0e53f99db5bfae89ade87098538663b03c3a91db7b00dfdc403b42a`,
`metadata_sha256=f1914c8005868b0fcbe7fa697937ad84a1ddd6d3b307cd60d765d1220faace2a`,
and `svg_sha256` matching the three SVG hashes in the table above.

### Lean and combined checker

`check_stage1.py` runs Lean in `proofs/lean_mathlib` and reports:

- `compile_rc=0`, `axioms_rc=0`, `forbidden_tokens=[]`
- `first_writer_necessity`: `[propext, Quot.sound]`
  (checker sorted output `["Quot.sound", "propext"]`)
- `autonomous_accumulation_lower_bound`: `[propext, Classical.choice,
  Quot.sound]`
- `combined_structure_growth_lower_bound`: `[propext, Classical.choice,
  Quot.sound]`
- no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom` tokens.

Manifest regeneration was performed last, after every Stage-1 note and the
discovery note were final. The manifest records exact hashes for all required
Stage-1 code/data/docs/visualizations, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
root docs (`AGENTS.md`, `DIRECTION.md`, `manuscript_necessary_fabric.md`) and
the discovery note, plus `claim_count=9`, exact `claim_sha256` matching
`claims.tsv`, and `verifier_tamper_floor={"total": 298, "categories": 8}`.

Command (repo root):
`PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json`

Result: rc0, `overall=PASS`, `errors=[]`; details:
`verifier.status=PASS`, `tamper_probes=298`, 8 categories, no failures;
`pytest.rc=0` (`6 passed`); `visualizations.ok=true`, 3 SVGs, errors `[]`;
Lean compile/axioms rc0 with standard axioms only. Checks:
`required_docs_code_data_visualizations`,
`manifest_hashes_coverage_claim_sha_count`,
`prior_tracked_preservation_baseline_5277dc49`,
`discovery_note_headings_content`, `verifier_pass_tamper_floor`,
`pytest_contract`, `visualize_check`, `lean_compile_namespace_axioms`.

Command (from `/tmp`, absolute script path):
`PYTHONDONTWRITEBYTECODE=1 python3 /home/erikg/causal-fabric/experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json`

Result: rc0, `overall=PASS`, `errors=[]` with the same verifier/pytest/
visualize/Lean details, confirming checker cwd independence and preservation
of all prior tracked files against baseline `5277dc49`.

### Git hygiene

`git status --short` shows only allowed Stage-1 dialectic paths and the exact
mandatory discovery note; `git diff --cached --name-only` is empty (no staged
files).

## Prior-art verification (external; no novelty claim)

Web searches were run for the two neighboring literatures and for alternative
terminology, and the primary sources were fetched and read directly (search
snippets were used only as leads).

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`;
  https://www.mdpi.com/1099-4300/12/7/1733 (full HTML fetched and read,
  30 June 2010). Section 2, "Autocatalytic Sets", defines a reaction subset R
  as reflexively autocatalytic (RA: every reaction in R catalyzed by at least
  one molecule involved in reactions in R), F-generated (every reactant
  constructible from food set F by successive reactions from R), and RAF if
  both; it states RAF captures catalytic closure and is necessary but not
  sufficient for life/heredity (concentration/stoichiometry, containment and
  heredity/selection are not addressed). Used only as neighboring prior art;
  Stage 1 makes no novelty claim over RAF/autocatalytic closure.
- Gravner, J., Griffeath, D. (1998), "Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems", *Advances in Applied Mathematics*
  21(2):241-304, DOI `10.1006/aama.1998.0599`;
  https://www.math.ucdavis.edu/~gravner/papers/cagrowth.pdf (PDF fetched and
  read, 59 pages). Section 2 eq. (2.1) (PDF p. 9) defines Threshold Growth on
  Z²; Theorem 1 (PDF p. 6) states the Shape Theorem: linear spread, limiting
  shape, seed independence, convexity, polygon. These are synchronous lattice
  CA growth results; Stage 1 uses finite asynchronous one-site-write local-event
  worlds with event-count budgets and makes no theorem-number/priority claim
  over Gravner–Griffeath.
- Alternative-terminology search for autonomous local-event scaffold/role
  cumulative organization and star-graph simple-path counterexamples returned
  unrelated multi-agent/organization-architecture results rather than direct
  prior art matching this finite operational construction; no novelty claim is
  made. Neighboring RAF literature surfaced by the search (e.g. later
  autocatalytic-network reviews) is context only and not relied on for any
  theorem in this stage; no theorem number is attributed to sources not
  fetched.

## Discovery note

The mandatory discovery note was written to
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` with
`## Findings`, `## Surprises` and `## Open questions` sections reflecting the
final corrected results and all auditor fixes. It is the only `.pi` file
edited; all other `.pi` files remain unchanged.

## Residual risks / open verification gaps

1. No gate, manifest or preservation risk remains: final verifier, pytest,
   visualization, Lean and checker gates pass from repo root and `/tmp`, and
   manifest hashes are exact. Remaining limitations are scientific scope, not
   verification gaps.
2. Stage-1 evidence is finite deterministic exact BFS/schedules only;
   family-specific transition rules are not formalized in Lean, which carries
   the shared one-site-write first-writer/accumulation and two-predicate
   structure-growth bounds. General stochastic/continuous/infinite-state/
   asymptotic organization theory remains open.
3. Universal scaffold/catalyst necessity is not claimed: rule variants, star
   simple-path obstruction, grid no-catalyze final adjacency, threshold and
   growth/organization counterexamples delimit assumptions; the preserved
   parent `direct_raw` role boundary is cited, not re-run.
4. Low-diameter topology is not equated with spatial dimension; all
   physical/quantum/gravity/agency/evolutionary-selection lifts remain
   unclaimed and require explicit additional axioms.
5. Prior-art review is concept-level and verified against the two fetched
   primary sources above; no novelty or priority claim is made.
