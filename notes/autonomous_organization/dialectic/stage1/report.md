# Stage 1 Report — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Governing vision: `DIRECTION.md`
(read in full with `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`). Rework orientation record:
`notes/autonomous_organization/dialectic/stage1/orientation.md` (the initial
Stage-1 pass lacked a pre-work orientation; the rework orientation records that
process correction transparently).

## Rework basis and corrections

Commit `6aa4133b` was disapproved by the independent auditor at
`2026-12-31T10:47:53.728Z` (audit `07812db8-fb5e-49a4-92e8-479ecd88be03`;
report in `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). The auditor found one false published scientific
conclusion, missing equal-cost controls, an internal condensation-rule
conflict, a checker preservation bug, and outdated documentation/orientation.
All have been corrected in the revised artifacts and are recorded explicitly
here.

- **Star obstruction corrected.** The published claim that star roles cannot
  neighbor scaffolds was false. Star6 has no 4-vertex simple path (its longest
  simple path has 3 vertices: leaf-hub-leaf), so the length-4 alternating-chain
  goal is impossible. The legal history
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends at `[3,2,1,2,0,0]`
  with role0 adjacent to newly catalyzed scaffold3; it has alternating chain
  length 3 `[1,0,3]` and length-4 chain `None`.
- **Grid no-catalyze control added.** On grid2x3, with `catalyze` disabled, the
  alternating-chain goal is still reached in 5 events by
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final state `[2,2,3,2,3,0]`,
  final chain `[2,1,4,3]`, with zero catalyze events. Final adjacency
  therefore does not establish causal generation by catalysis; catalysis is a
  cost-saving route on path6 (7 events without it), not a universal necessity
  for final adjacency.
- **Equal-cost intervention controls added.** Both families now compare retained
  and removed structures after equal-cost prefixes (same prefix cost, an
  idle-vacant-site `disrupt_5` no-op versus disrupting the formed seed) plus a
  no-op initial control. This isolates the structural contribution from
  elapsed prefix cost.
- **Condensation organize rule corrected.** `organize` accepts old states
  `0/1/2` (vacant/raw/double), with raw 1 explicitly permitted;
  `organize_allowed_old_states=[0,1,2]`. The raw-using witness
  `gather_1,condense_1,organize_0` yields `[4,3,1,0,0,0]`, and 141 of 189
  explicit scale schedules use the raw-site organize transition. The earlier
  docstring that excluded raw sites was a prior conflicting definition and is
  corrected.
- **Corrected generational scale law.** Minimum events are `max(L,5)` and
  capacity is `n>=max(L,5)` on path/cycle for even `L>=4`; 24/24 explicit
  schedules are optimal; explicit counterexamples refute the old `L+1` events /
  `n>=L+2` capacity formula at L6 n8 (6 events), L8 n9 (8 events) and L4 n5
  (5 events).
- **Prior reviewer P0/P1/P2 fixes retained.** Direct
  `cross_family.build_study()` succeeds with no compatibility wrapper,
  `first_role_removed_total` read directly (4 generational / 6 condensation),
  `cross_family_module_note` absent, shared-principles qualification updated.
- **Checker and documentation fixed.** `check_stage1.py` now permits the exact
  mandatory discovery-note path during preservation checks. All Stage-1 notes,
  claims and the discovery note now report the actual final gate results; the
  manifest was regenerated last from the final artifacts.

## Evidence base

Current artifact hashes at rework verification:

- `generational_organization.py`: `65bc11ef185e803e21757061eea02aac3b662b3b71745911e244627fa0986466`
  (36845 bytes); `resource_condensation.py`:
  `e0cd5a10555ef9c61c2ac215f07775f80556dd2e58b0f40b6009d1cdccdf0eff`
  (20061 bytes); `cross_family.py`:
  `5cde1e83541138ba09ff5af78d4fcb38f46543ab2fd3fe0ea4d12540860ac78a`
  (15053 bytes); `run_all.py`:
  `4c58f1d190114e143be4cc8d8249894004b4b1c88f04adcdc5c4c1574d92a0e0`
  (9996 bytes); `verifier.py`:
  `c6343c729d045dcaf44923c28691179216118da150b10a569d3ecae89890bc14`
  (132974 bytes); `visualize.py`:
  `6c839557001d9ff93ff25e308892e363c6c4f2d62a917da9ab144656ae9cec53`
  (75669 bytes); `AutonomousDialecticStage1.lean`:
  `dd43204d9cf51669cf415f8dba1b7f7306503b13408a4ee56d54020c9a974e2c`
  (9838 bytes); `check_stage1.py`:
  `7aba80ae02cdfec41d8fd37b5abdd1ca2e43757d9ea21bc72d62faa9708ef9df`
  (18443 bytes); `test_stage1_contract.py`:
  `095abc08d1c9354c9074e3e1eed9a3e403441a22b5af252ff4e29ff9432b033d`
  (38295 bytes).
- Stored data: `data/raw.json` schema `autonomous_dialectic_stage1_v1`,
  279976 bytes, sha256
  `6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`, 43947
  bytes, sha256
  `eef635d71718de8a3a74997b103d637ac51d2459aba678c6acc9b42196bf0988`.
  `results.data_files.raw.json` equals the raw hash; direct
  `generational_organization.build_study()`,
  `resource_condensation.build_study()`, `cross_family.build_study()` and
  `run_all.build_raw()` all match the stored raw; `build_summary(...)` matches
  the stored results summary.
- Visualizations: 3 SVGs, `visualize.py --check --json` returns `ok=true`,
  `checked_svg_count=3`, `errors=[]`, `raw_sha256` equal to the stored raw hash,
  `semantics_sha256=e921691ec0e53f99db5bfae89ade87098538663b03c3a91db7b00dfdc403b42a`,
  `metadata_sha256=f1914c8005868b0fcbe7fa697937ad84a1ddd6d3b307cd60d765d1220faace2a`;
  SVG hashes: `generational_growth.svg`
  `1f42092f5a003304cdbb80889848898c269c86eb7de811b31bc6265012e88887`,
  `family_comparison.svg`
  `8ae0f96efd767a61ca90a2a7874933e037fdfe06fb4ac814ffbfae0b9ed01d4a`,
  `rule_scale_boundaries.svg`
  `d7619913ca534de86fefdd988b9a675d2ea81c28f8cde2a62305e74c00c4cb30`.

## Family A — generational scaffold/role organization

`generational_organization.py`: finite 6-site asynchronous one-site-write
worlds on path, cycle, star and grid2x3; state values vacant0, raw1, scaffold2,
role3. Initial states contain raw monomers only; no scaffold/role is supplied
or installed. Uniform local rules: `nucleate_i` (vacant with >=2 raw neighbors
-> scaffold), `grow_i` (vacant/raw with adjacent scaffold -> scaffold),
`role_i` (vacant/raw with adjacent scaffold/role -> role), `catalyze_i`
(vacant with adjacent role -> scaffold), `disrupt_i` (site -> vacant). Goal:
`scaffold>=3`, `role>=2` **and** a simple alternating
SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of length 4.

Exact BFS results (`budget=5`):

| topology | intact min | count-only goal | prevented | removed total | removed at budget5 | first role intact / removed total | goal-site recovery |
|---|---:|---:|---:|---:|---|---:|---:|
| path6 | 5 | 5 | unreachable | 7 | goal false (max scaffold 3, max role 2; 28 states) | 2 / 4 | all 5 sites in 1 event |
| cycle6 | 5 | 5 | unreachable | 7 | goal false (max scaffold 3, max role 2; 32 states) | 2 / 4 | all 5 sites in 1 event |
| grid2x3 | 5 | 5 | unreachable | 7 | goal false (max scaffold 3, max role 2; 56 states) | 2 / 4 | all 5 sites in 1 event |
| star6 | alternating goal unreachable (1296 states) | 5 | unreachable | unreachable | goal false (max scaffold 3, max role 2; 84 states) | 2 / 4 | no goal state (empty recovery list) |

- Path intact witness: `["nucleate_1","grow_0","role_2","catalyze_3","role_4"]`;
  growth trace organized (`scaffold+role`) counts are `0,1,2,3,4,5`, strictly
  cumulative, final alternating chain `[1,2,3,4]`.
- Grid2x3 intact witness:
  `["nucleate_1","grow_0","grow_3","role_2","role_4"]`; final chain
  `[2,1,4,3]`.
- Star count-only goal reaches 5 events with witness
  `["nucleate_0","grow_1","grow_2","role_3","role_4"]`, while the
  alternating-chain goal is unreachable at any budget. The obstruction is
  structural, not role-scaffold adjacency: star6's max simple path is 3
  vertices; the legal witness `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3`
  ends `[3,2,1,2,0,0]`, with role0 adjacent to newly catalyzed scaffold3 and
  alternating chain length 3 `[1,0,3]`, chain length 4 `None`.
- Removed prefix `["nucleate_seed","disrupt_seed"]` costs 2 and returns to the
  intact initial state on all topologies. First scaffold intact costs 1;
  first role costs 2 intact, is unreachable prevented, and costs 4 total
  removed. Every goal site on path/cycle/grid2x3 recovers in 1 event.
- **Equal-cost intervention control (idle vacant site 5).** On path/cycle/
  grid2x3, retained prefix `["nucleate_1","disrupt_5"]` (cost 2, idle no-op)
  leaves the formed structure with post-prefix remaining goal min 4 and total
  min 6; removed prefix `["nucleate_1","disrupt_1"]` (cost 2, returns to
  initial) has remaining goal min 5 and total min 7. At matched budget 6,
  retained succeeds and removed fails. A no-op initial control
  `["disrupt_5","disrupt_5"]` leaves initial and has total min 7, equal to the
  removed total. Thus the retained-versus-removed difference is attributable to
  the causal intervention on the formed structure, not to prefix cost or event
  type. On star6 all remaining/total/matched values are `null` because the
  alternating-chain goal is unreachable; the retained idle no-op and removed
  return-to-initial checks still hold.
- **Rule variants (path6):** `no_catalyze` goal min 7 (count-only 5; witness
  uses `disrupt_2`), `no_grow` min 5 (`nucleate_1,role_2,catalyze_3,role_4,
  catalyze_5`), `role_scaffold_only` min 5 (`nucleate_1,grow_2,role_3,
  catalyze_4,role_5`). Grid2x3 no-catalyze control reaches the alternating goal
  in 5 events without catalysis (witness `nucleate_1,grow_0,grow_3,role_2,
  role_4`; final chain `[2,1,4,3]`), so final adjacency is not evidence of
  causal generation by catalysis.
- **Representation variant:** canonical min 5, symbolic labels min 5, same
  witness; `representation_invariant=true` and `witnesses_equal=true`.

### Corrected scale law and explicit counterexamples

For even chain length `L>=4` under goal `scaffold>=3, role>=2` on path/cycle,
minimum events = `max(L,5)` and capacity = `n>=max(L,5)`. Lower-bound reason:
each of the L chain sites must be written at least once (`>=L` events), and the
goal counts require `>=3` scaffold + `>=2` role = 5 distinct structure sites
(`>=5` events), so `>=max(L,5)`.

- 24 explicit schedule rows: path and cycle each over n in {5,6,8,10,12},
  L in {4,6,8} with `n>=max(L,5)` (12 rows per graph; 24 total), all
  `schedule_optimal=true` and `all_schedules_optimal=true`.
- L=4: 5 events on `n>=5`, witness
  `nucleate_1,role_2,catalyze_3,role_4,grow_0`; counts scaffold 3 / role 2;
  at n=5 path chain `[1,2,3,4]`, cycle chain `[0,4,3,2]` (for n>=6 both return
  `[1,2,3,4]`). The length-4 chain itself has only 2 scaffolds, so a third
  scaffold site is added (5 events, not 4).
- L=6: 6 events on `n>=6`, witness
  `nucleate_1,role_0,role_2,catalyze_3,role_4,catalyze_5`; scaffold 3 / role 3;
  chain `[0,1,2,3,4,5]`.
- L=8: 8 events on `n>=8`, witness adds `role_6,catalyze_7`; scaffold 4 /
  role 4; chain `[0,1,2,3,4,5,6,7]`.
- Exact n=6 path BFS checks: L=4 reachable min 5, expected 5, witness
  `nucleate_1,grow_0,role_2,catalyze_3,role_4` (`matches=true`); L=6 reachable
  min 6, expected 6, witness `nucleate_1,role_0,role_2,catalyze_3,role_4,
  catalyze_5` (`matches=true`).
- Explicit counterexamples refuting old `L+1` / `n>=L+2`:
  - `L6_n8_refutes_L_plus_1`: path/cycle n=8, L=6; 6-event word achieves
    scaffold 3 / role 3 alternating chain length 6; old formula predicted 7.
  - `L8_n9_refutes_L_plus_1_and_capacity`: path/cycle n=9, L=8; 8-event word
    achieves scaffold 4 / role 4 alternating chain length 8; old formula
    predicted 9 and old capacity `n>=10` failed at n=9.
  - `L4_n5_refutes_n_ge_L_plus_2_capacity`: path/cycle n=5, L=4; 5-event word
    achieves scaffold 3 / role 2 alternating chain length 4; old capacity
    `n>=6` failed at n=5.

## Family B — resource condensation

`resource_condensation.py`: same finite framework; values vacant0, raw1,
double2, catalyst3, role4; uniform rules `gather_i` (vacant with >=2 raw
neighbors -> double), `condense_i` (double with >=2 raw neighbors -> catalyst),
`grow_catalyst_i` (vacant/raw/double with adjacent catalyst -> catalyst),
`organize_i` (vacant/raw/double with adjacent catalyst/role -> role; old
states 0/1/2, raw 1 permitted), `disrupt_i` (-> vacant). The explicit rule
metadata is `organize_allowed_old_states=[0,1,2]`; the raw-using witness
`gather_1,condense_1,organize_0` is enabled, acts on old state 1, and yields
`[4,3,1,0,0,0]` (disabled under a raw-forbidden variant); 141/189 explicit
scale schedules use this raw-site organize transition. Goal: `catalyst>=3`
and `role>=2`.

Exact BFS results (`budget=7`) on path6, cycle6, star6 and grid2x3:

| measurement | path | cycle | star | grid2x3 |
|---|---:|---:|---:|---:|
| intact min | 6 | 6 | 6 | 6 |
| prevented single raw | unreachable | unreachable | unreachable | unreachable |
| removed total min (prefix cost 3) | 9 | 9 | 9 | 9 |
| removed at matched budget7 | goal false (31 states; max catalyst 3, max role 2) | goal false (34 states; 3/2) | goal false (88 states; 3/2) | goal false (56 states; 3/2) |
| first catalyst intact | 2 | 2 | 2 | 2 |
| first role intact / removed total | 3 / 6 | 3 / 6 | 3 / 6 | 3 / 6 |
| goal-site recovery | all 5 sites in 1 event | all 5 sites in 1 event | all 5 sites in 1 event | all 5 sites in 1 event |
| `post_equals_initial` after removal | true | true | true | true |

- Path/cycle/grid intact witness:
  `["gather_1","condense_1","grow_catalyst_0","grow_catalyst_2","organize_3","organize_4"]`;
  star witness uses seed site 0
  (`gather_0,condense_0,grow_catalyst_1,grow_catalyst_2,organize_3,organize_4`).
  Path growth counts across 6 events: catalyst `0,0,1,2,3,3,3`; role
  `0,0,0,0,0,1,2`; catalyst+role `0,0,1,2,3,4,5` (first gather creates an
  intermediate double, not a catalyst/role).
- Removed prefix `["gather_seed","condense_seed","disrupt_seed"]` (cost 3)
  returns to initial; remaining goal min 6, total 9.
- **Equal-cost intervention control (idle vacant site 5), all four graphs.**
  Retained prefix `["gather_1","condense_1","disrupt_5"]` (cost 3, idle no-op)
  leaves the formed structure with remaining goal min 4 and total min 7;
  removed prefix `["gather_1","condense_1","disrupt_1"]` (cost 3, returns to
  initial) has remaining goal min 6 and total min 9. At matched budget 7,
  retained succeeds and removed fails. No-op initial control
  `["disrupt_5","disrupt_5","disrupt_5"]` leaves initial and has total min 9,
  equal to the removed total. The difference is structural, not prefix cost.
  (For star, retained prefix uses seed 0:
  `gather_0,condense_0,disrupt_5`; removed uses `gather_0,condense_0,
  disrupt_0`; outcome profile is the same 4/7 vs 6/9, matched 7 true/false,
  no-op 9.)
- Path6 rule variants: `threshold1` on prevented single raw reaches goal in 6;
  `threshold3` intact unreachable; `no_grow` intact unreachable; `no_organize`
  intact unreachable.
- Scale: 189 explicit schedules across path/cycle/star n=6,8,10,12
  (k=1..4 catalyst, r=0..3 role, capacity k+r<=n) all achieve k+r+1 events
  and are optimal (`all_schedules_optimal=true`). Exact n=6 path BFS checks
  (k,r)=(1,0),(2,0),(2,1),(3,1),(3,2) match 2,3,4,5,6
  (`exact_n6_all_match=true`).

## Cross-family synthesis

Direct `cross_family.build_study()` executes and matches stored
`raw["cross_family"]`, with `run_all.build_raw() == raw.json`. It reads
`first_role_removed_total` directly from both families (4 generational / 6
condensation) with no compatibility wrapper; `cross_family_module_note`
is absent. The synthesis has 9 shared principles and 6 tension keys
(`autonomous_vs_supplied`, `intact_prevented_removed`, `cumulative_not_isolated`,
`rules_topology_representation_scale`, `universal_necessity`, `physical_lifts`).

Measured shared pattern (scoped to the two declared rule families):

- **Autonomous onset without supply/install:** both families start from raw
  monomers only under uniform local one-site-write rules; structures form by
  nucleation/condensation and growth, with no installation event.
- **Cumulative organization:** the generational path grows organized sites
  0->5 in 5 events and ends in an actual alternating chain; the condensation
  path grows catalyst+role sites 0->5 across 6 events. Every goal site in both
  families recovers from single-site disruption in 1 local event (generational
  path/cycle/grid2x3; condensation all four fabrics).
- **Matched intact/prevented/removed and equal-cost controls:** intact reaches
  the goal at minimum cost (5 generational, 6 condensation); prevented
  single-raw worlds are unreachable at any budget in both families; removal
  returns to the initial state and raises total minimum cost to 7 (generational,
  prefix 2) and 9 (condensation, prefix 3), so matched budgets 5 and 7 fail.
  Equal-cost retained prefixes show retained post 4/total 6 vs removed 5/7
  (generational; matched budget 6 true/false; no-op total 7) and retained
  post 4/total 7 vs removed 6/9 (condensation; matched budget 7 true/false;
  no-op total 9). First role costs 2 intact / 4 removed total (generational)
  and 3 intact / 6 removed total (condensation), unreachable prevented.
- **Star exception in the generational family:** alternating-chain goal
  unreachable on star6 because star6 has no 4-vertex simple path (max simple
  path 3 vertices), not because roles cannot neighbor scaffolds; the legal
  star witness shows role0 adjacent to newly catalyzed scaffold3, chain length
  3 `[1,0,3]`, chain length 4 `None`. Condensation's count goal holds on all
  four fabrics including star.
- **Rule/topology/representation/scale:** condensation's catalyst+role count
  goal is invariant across path/cycle/star/grid; generational alternating-chain
  goal is identical on path/cycle/grid2x3 but blocked on star. Grid2x3 reaches
  the alternating goal in 5 events with catalysis disabled, so final adjacency
  is not causal generation by catalysis. Symbolic relabeling preserves the
  generational witness and min cost 5. Explicit scale schedules verify
  `max(L,5)` (24/24 optimal) and k+r+1 (189/189 optimal) on the declared
  families and n ranges. Condensation organize explicitly accepts old states
  0/1/2 with raw permitted (141/189 schedules use raw-site organize).
- **Honest counterexamples/scope:** rule variants show scaffold/catalysis,
  growth, role rules and thresholds are rule-conditioned rather than
  universally necessary. The direct raw-role boundary is preserved from the
  parent autonomous-organization counterexample
  (`notes/autonomous_organization/claims.tsv` AA-06 /
  `experiments/autonomous_organization/autonomy_worlds.py:275-282`:
  `direct_raw` role rule gives first role without scaffold) and is **not**
  re-run in stage 1. No universal scaffold/catalyst necessity is claimed for
  arbitrary rules or topologies.
- **Tensions/scope:** autonomous-vs-supplied and intact/prevented/removed are
  resolved for the declared finite families with equal-cost structural controls;
  cumulative-vs-isolated is resolved in the finite profiles; rules/topology/
  representation/scale are partially resolved/scoped with explicit boundaries;
  universal necessity and all physical/quantum/gravity/agency/selection lifts
  remain open/unclaimed.

## Final verification and gate results

- `verifier.py --json`: **PASS**, 12 checks, 0 errors, 298 tamper probes across
  8 categories (`auditor_rework`, `condensation_rule_scale`,
  `condensation_topology`, `cross_family`, `generational_rule_scale`,
  `generational_topology`, `results`, `results_hash`), 0 tamper failures.
- `pytest -q .../test_stage1_contract.py`: **6 passed** (the six contract test
  functions: module exactness/schemas, direct cross-family/corrected scale,
  verifier/tamper contract, visualization accessibility/semantics,
  auditor-rework new fields, checker preservation allows discovery note).
- `visualize.py --check --json`: **ok=true**, 3 SVGs, `errors=[]`, raw/metadata/
  semantics hashes as listed above.
- Lean `AutonomousDialecticStage1.lean`: compile rc0; axioms rc0;
  `first_writer_necessity` `[propext, Quot.sound]`;
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` `[propext, Classical.choice,
  Quot.sound]`; no forbidden tokens.
- `check_stage1.py --json`: **overall=PASS**, `errors=[]`, from both the
  repository root and `/tmp`, after the manifest was regenerated last from all
  required Stage-1 code/data/docs/visualizations, agenda, root docs and
  discovery note. Manifest records `claim_count=9` and exact
  `claim_sha256` matching `claims.tsv`, plus exact hashes for every covered
  file and actual verifier tamper counts (298 probes / 8 categories).
- Counts of checks, probes, schedules, theorems and tests are validation
  scaffolding, not conceptual progress measures.

## Scope and prior-art context

Finite deterministic exact local-event worlds; event count is the cost; no
primitive global clock, metric, lattice, physical curvature, quantum, gravity,
agency or evolutionary-selection claim. Low-diameter topology is not equated
with spatial dimension. Prior-art context only: Gravner & Griffeath (1998,
*Advances in Applied Mathematics* 21(2):241-304, DOI `10.1006/aama.1998.0599`,
PDF fetched/read) Section 2 eq. (2.1) threshold growth and Theorem 1 Shape
Theorem (PDF p. 6); Hordijk, Hein & Steel (2010, *Entropy* 12(7):1733-1742,
DOI `10.3390/e12071733`, full HTML fetched/read) Section 2 RA/F-generated/RAF
definitions and its statement that RAF is necessary but not sufficient for
life/heredity. No novelty or priority claim is made.
