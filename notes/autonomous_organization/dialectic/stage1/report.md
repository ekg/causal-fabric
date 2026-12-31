# Stage 1 Report — Autonomous Organization Dialectic (fourth auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing vision: `DIRECTION.md`
(read in full with `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`). Pre-work orientation record:
`notes/autonomous_organization/dialectic/stage1/orientation.md`, the rewritten
compliant fourth-rework pre-work orientation retaining the five required points.
It is retained unaltered by this notes rework.

## Rework basis and fourth-auditor corrections

The independent auditor disapproved commit `0fbde4e6` at
`2026-12-31T13:58:23.165Z` (auditId `bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`;
report in `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`; provider `openai-codex/gpt-6.3-astra`). The auditor
reproduced the stored studies, checked the revised Lean proofs and
operational witnesses, passed the contract tests and confirmed the four prior
blockers were substantively addressed, but found three remaining blockers.
All three are addressed in the current fourth-rework implementation/data and
notes; prior third-auditor corrections are preserved below.

1. **Adaptive recovery interpretation corrected (RESOLVED / REFUTED).**
   The earlier notes claimed selected-witness adaptive recovery was one-step
   and that exhaustive recovery was harsher than the selected witness. Those
   claims were false and are deleted/refuted. The current
   `adaptive_topology_organization.py` records:
   - `selected_witness_damage_recovery` for the selected optimal path-witness
     endpoint `[1,1,1,1,1,0,0,1,0,1]`: **7 active structure sites** (nodes
     `0,1,2,3` and edges `01,12,23`; active edge registers at sites 4, 7, 9),
     with **3 cost-1** repairs (`disrupt_node_1` -> `activate_01`,
     `disrupt_node_2` -> `activate_12`, `disrupt_node_3` -> `activate_23`),
     **3 cost-3** repairs (`disrupt_edge_01` ->
     `disrupt_node_1,bond_01,activate_01`; `disrupt_edge_12` ->
     `disrupt_node_2,bond_02,activate_02`; `disrupt_edge_23` ->
     `disrupt_node_3,bond_03,activate_03`), and **1 irrecoverable** case
     (`disrupt_node_0`). Profile signature
     `cost1=3,cost3=3,unrecoverable=1`; selected-witness adaptive recovery is
     **NOT one-step**. Node 0 has no lower-index source; only
     `disrupt_node_0` writes node 0 and no event sets node 0 active once
     inactive, while every goal requires node 0 active (exhaustive check over
     all 512 node-0-inactive states: `node0_activation_exhaustive_witnesses=[]`).
   - `all_optimal_goal_endpoints_recovery`: **6 distinct optimal endpoint
     states** (length 6 optimal; endpoint word counts 1, 6, 15, 15, 15, 90 =
     **142 optimal words**), every endpoint has the same 3/3/1 profile
     (`profile_deviations=0`, `distinct_profile_signatures =
     ["cost1=3,cost3=3,unrecoverable=1"]`, `profile_histogram` has count 6 for
     that signature), and `selected_witness_endpoint_index=0` with
     `selected_witness_endpoint_in_optimal_endpoints=true`.
   - Exhaustive adaptive `all_reachable_goal_damage_recovery`: **1024
     reachable states** (full state space 1024), **38 reachable goal states**
     (full goal states 38; edge-count distribution `{3:16,4:15,5:6,6:1}`),
     **296 damage cases**, histogram
     `{0:84, 1:96, 2:18, 3:60, unrecoverable:38}`; all 38 unrecoverable cases
     are `disrupt_node_0`; max recoverable cost 3; `all_recover_in_1=false`.
     Cost-3 example: goal `[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` ->
     `[1,1,1,1,0,0,0,0,1,1]`, repair
     `[disrupt_node_1,bond_01,activate_01]`. Cost-2 example: same goal,
     `disrupt_node_1` -> `[1,0,1,1,0,0,1,0,1,1]`, repair
     `[bond_01,activate_01]`. Irrecoverable example: same goal,
     `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`. Recovery is to **any**
     goal-predicate state, not exact restoration (the cost-3 witness reaches a
     different connected spanning goal, for example).
   - **Explicit distinction from A and B:** Family A selected optimal-witness
     final state has 5 active structure sites, all cost 1 (max 1), and all
     reachable damage cases recover in 1 event (path 137 cases/25 goals = 20
     cost0 + 117 cost1; cycle 240/44 = 36 + 204; grid2x3 294/54 = 44 + 250;
     star 0/vacuous; 0 >1, 0 unrecoverable; `all_recover_in_1=true` on the
     nonvacuous graphs). Family B selected optimal-witness final state has 5
     active structure sites, all cost 1 (max 1), while path6 all-reachable has
     560 cases/105 goals = 120 cost0, 387 cost1, 53 >1 (max 3), 0
     unrecoverable; cycle 610/34 >1, star 610/114, grid2x3 660/20, all max 3
     and `all_recover_in_1=false`. Family C differs from both: its selected
     optimal endpoint is not all-cost-1, and it has both **cost-3
     bridge-edge repairs** and **irrecoverable disruption of the sole initial
     node (node 0)**. Unlike A, C has >1 and irrecoverable cases; unlike B,
     C's selected witness has cost-3 and irrecoverable cases and its
     irrecoverable cases exist. The earlier claim that exhaustive recovery is
     harsher than the selected witness is explicitly false: exhaustive
     all-reachable recovery contains the same 3/3/1 per-goal profile at those
     endpoints, so no harsher-than-selected claim is made.
2. **Scheduling dependence boundary added and carried question disposed
   (RESOLVED).** `generational_organization.scheduling_dependence_study()`
   enumerates all fully enabled disruption-free length-5 words from each
   intact initial state (nucleate/grow/role/catalyze only), and six-event
   disruption-free growth histories on path6:
   - **path6:** 80 total enabled disruption-free length-5 words, **10 reach
     the alternating goal**, **70 fail** (10/80; 4 distinct goal endpoints).
     Example goal word `nucleate_1,grow_0,role_2,catalyze_3,role_4` ->
     `[2,2,3,2,3,0]`; same-budget failing word
     `nucleate_1,grow_0,grow_2,grow_3,grow_4` -> `[2,2,2,2,2,0]`; both fully
     enabled and disruption-free from the same initial state `[1,0,1,0,0,0]`.
   - **cycle:** 26/256 (230 fail; 9 distinct goal endpoints).
   - **star:** 0/1920 (alternating goal unreachable due to no 4-vertex simple
     path).
   - **grid2x3:** 172/1040 (11 distinct goal endpoints).
   - **Legal dead-end history:** `nucleate_1,grow_0,grow_2,grow_3,grow_4,
     grow_5` -> `[2,2,2,2,2,2]` (all scaffolds), legal with all six events
     enabled; in that state enabled non-disruption actions are `[]` and
     enabled all actions are only `disrupt_0..disrupt_5`;
     `dead_end_history_count_same_length=5` (five late permutations of
     `grow_0,grow_2,grow_3,grow_4,grow_5` after `nucleate_1`), and
     `no_further_non_disruption_action_enabled=true`.
   - `existence_vs_schedule_independence`:
     `existential_local_formation=true`, `schedule_independent_organization=
     false`, `schedule_independence_claim_refuted=true`. The results establish
     existential local formation under some legal schedules, **not**
     schedule-independent organization.
   - `carried_question_disposition` for prior
     `notes/autonomous_organization/discoveries.md:34-36` has status
     `dispositioned_boundary_schedule_dependence`, explicitly dispositioning
     the carried scheduling question as a boundary/refuted schedule-independent
     claim and redirecting future work to schedule-dependence quantification
     (and to adaptive/constrained settings). The frozen prior file was not
     edited.
   - Cross-family synthesis counts are now **12 shared principles**, **11
     counterexamples**, **7 tension entries** (`tensions_resolved_scoped`
     keys: `autonomous_vs_supplied`, `cumulative_not_isolated`,
     `intact_prevented_removed`, `physical_lifts`,
     `rules_topology_representation_scale`, `scheduling_dependence_boundary`,
     `universal_necessity`); two new counterexamples are
     `schedule_dependence_path6_only_10_of_80_words_reach_goal` and
     `schedule_dead_end_all_scaffold_no_non_disruption_action`.
3. **Verification descriptions aligned with implementation (RESOLVED).**
   The earlier sentence claiming exhaustive independent forward-BFS
   confirmation across families was an overstatement and is corrected
   everywhere in these notes and the discovery note:
   - **Families A/B all-reachable recovery:** exact multi-source reverse BFS
     over the full finite product state space from all goal-predicate states
     for **all** cases; forward BFS (`shortest_to_goal`) runs only on selected
     `example_gt1_witnesses` (d>1 selected examples, up to `example_limit=5`),
     and separately on selected-witness final-state active sites.
     `verification_method.exhaustive_forward_bfs_all_cases=false` for A/B;
     `selected_example_forward_bfs_count=0` for Family A (all A graphs have 0
     >1 cases) and `selected_example_forward_bfs_count=5` for Family B on all
     four graphs (up to 5 selected examples). No exhaustive all-case
     forward-BFS claim is made for A/B.
   - **Family C all-reachable recovery:** exact multi-source reverse BFS over
     the full finite product state space for all 296 cases **plus exhaustive
     independent forward BFS for all 296 cases** (258 recoverable + 38
     unrecoverable), with `forward_bfs_independent_check` reporting 0
     distance discrepancies, 0 reachability discrepancies and `passed=true`;
     `verification_method.exhaustive_forward_bfs_all_cases=true`,
     `recoverable_cases_forward_bfs_checked=258`,
     `unrecoverable_cases_forward_bfs_checked=38`.
   - The selected adaptive endpoint profile (7 cases) and all six optimal
     endpoints (6 x 7 = 42 site cases) use exact forward BFS per site with
     repair witnesses verified by `run_word`; the all-reachable adaptive
     compact check is the separate reverse-BFS-plus-exhaustive-forward-BFS
     enumeration above.
   - `cross_family.recovery_verification_method` records this explicitly:
     `cross_family_statement = "A/B all-reachable recovery: reverse BFS exact
     all cases plus forward BFS selected examples only; C: reverse BFS all
     cases plus exhaustive forward-BFS all cases. No exhaustive independent
     forward-BFS across all families is claimed."` Its `family_A` and
     `family_B` entries have `exhaustive_forward_bfs_all_cases=false`
     (selected counts 0 and 5); `family_C` has
     `exhaustive_forward_bfs_all_cases=true` (258 + 38 checked).

## Prior third-auditor corrections retained (unchanged Lean and model facts)

The four third-auditor rejection findings were resolved at commit `0fbde4e6`
(auditId `eb287de8-666e-4886-8feb-4d41c247c53f`, `2026-12-31T12:47:25.735Z`)
and remain in force without substantive change:

1. **Admissible concrete condensation Lean semantics and nonvacuity
   witnesses.** `AutonomousDialecticStage1.lean` (unchanged sha256
   `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`)
   defines concrete token values `VAC=0, RAW=1, DOUBLE=2, CAT=3, ROLE=4`;
   `CondRuleTag` constructors `gather (threshold)`, `condense (threshold)`,
   `growCatalyst`, `organize`, `disrupt`; exact `condRule` matching
   `resource_condensation.py`; `CondAdmissible e := exists tag, e.rule =
   condRule tag`; `constantCatEvent_not_admissible` excludes an arbitrary
   constant no-read `CAT` writer; `condRule_structure_write` and
   `admissible_structure_write_primed_or_neighbor` show every admissible
   structure write reads an already-structure neighbor or overwrites old
   `DOUBLE`; `condensation_priming_lower_bound` requires initial tokens in
   `{VAC,RAW}`, every word event `CondAdmissible`, `k>=1` final structure
   sites, and proves `k + 1 <= word.length`. Nonvacuity/correspondence
   witnesses are unchanged: `cond_rule_examples` (all five tags),
   `cond_run_witness` path6 `[RAW,VAC,RAW,VAC,VAC,VAC]` +
   `[gather_1,condense_1,grow_catalyst_2,organize_0]` ->
   `[ROLE,CAT,CAT,VAC,VAC,VAC]` (3 structure sites),
   `cond_admissible_witness`, `cond_init_witness`,
   `cond_disrupt_run_witness`, tight `condensation_witness_lower_bound
   (3+1<=4)`. Axioms: `propext, Classical.choice, Quot.sound`; no universal
   every-`LocalEvent` premise remains.
2. **Site-indexed adaptive theorem and binary witness.** Unchanged:
   `adaptive_topology_spanning_lower_bound` takes
   `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
   `Nnodes`/`Nedges`, initial node-active count `<=1`, no edge-active site
   (`forall i, edgeActive i (x i) = false`), final all `Nnodes` node-active
   and at least `Nnodes.card-1` edge-active sites in `Nedges`, and proves
   `2*(Nnodes.card-1) <= word.length` via
   `site_indexed_accumulation_lower_bound` and
   `site_indexed_combined_structure_growth_lower_bound` (connectivity not
   assumed). Binary `Bool` witness: `nsites=10`, nodes `0..3`, edge registers
   `4..9` (pairs `01,02,03,12,13,23`), `adaNodeActive`/`adaEdgeActive`,
   `adaInit` only node 0 true, `adaFinal` nodes 0..3 plus edges
   `e01,e12,e23` (sites 0,1,2,3,4,7,9), 6-event `adaWord =
   bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`; all premises
   proved by `decide` (`ada_run_witness`, `ada_hpartition`, `ada_hinitNode`,
   `ada_hinitEdge`, `ada_hfinalNodes`, `ada_hfinalEdges`); tight
   `adaptive_witness_lower_bound` `2*(4-1)<=6` and `ada_witness_counts`
   (4 nodes, 3 active edges, 6 events); axioms `propext, Classical.choice,
   Quot.sound`. No value-only predicate claim remains.
3. **Richer node-colour encoding equivalence and supplied potential
   structure.** Unchanged: `site_local_node_colour_encoding(4)` uses 4
   node-colour sites with alphabet sizes `{0:2,1:4,2:8,3:16}`, node j packing
   own activity (bit0) plus incoming edge bits `e_ij` at target endpoint j
   (node0 activity; node1 activity/e01; node2 activity/e02/e12; node3
   activity/e03/e13/e23); 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4
   disrupt_node); all `1024*22 = 22,528` state/action pairs match baseline:
   enabled 12,544, disabled 9,984, 0 enabled/disabled/transition
   discrepancies, changed-node-colour histogram `{0:5888,1:6656}`, max 1 node
   colour changed, goal-predicate discrepancies 0, bijection verified,
   encoded intact min 6 with the same witness. Separate edge-register sites
   are **not intrinsically necessary**; the earlier impossibility claim is
   refuted; the distinction from the specific family A/B baseline rule
   families remains plausible (different rule table, causal role, goal) but
   is not intrinsic. `potential_interaction_structure =
   all_pairs_complete_supplied` (one binary edge register and
   bond/activate/disrupt_edge events indexed over every unordered pair i<j
   plus declared read-index/action structure) is a declared supplied
   specialization; active links/topology are emergent (initial active links
   `[]`); no claim fixed graph topology or rule-index is fully absent.
4. **Adaptive recovery boundary added and now correctly interpreted.** The
   prior third-rework boundary facts are preserved above and in the tables
   below; the fourth-rework correction is the honest selected-witness/all-
   optimal/exhaustive interpretation, the A/B/C distinction, and the accurate
   verification-method fields.

Prior second-auditor corrections remain preserved: Family A and C are the two
distinct tested mechanism candidates; Family B is
`cost_model_boundary_delayed_projection` (`independent_organizational_mechanism
=false`); star obstruction, grid no-catalyze boundary, condensation organize
raw-permitted rule, equal-cost controls (A saves one, B two, C one), and
corrected `max(L,5)` scale law are retained.

## Evidence base (current artifacts observed in this fourth rework)

- `adaptive_topology_organization.py` sha256
  `1b8b6293515dc6ff7418540010b184567949aed303e3d46cbcef340751a89712`
  (100089 bytes); family C, site-local node-colour encoding, selected/all-
  optimal/exhaustive recovery and verification-method fields.
- `cross_family.py` sha256
  `071a134d5038fe7bb53abae6a0c23bb0902e63ecf0b62a2a0552eba30b73543f`
  (81284 bytes); 12 shared principles, 11 counterexamples, 7 tension entries,
  scheduling dependence, recovery verification-method fields and
  carried-question dispositions.
- `generational_organization.py` sha256
  `5172ecca16b5f75140e92d95e76a269cf47d2f92ad54b598d4fd4e8d8f3a9c79`
  (60062 bytes); family A plus exact scheduling-dependence study.
- `resource_condensation.py` sha256
  `142d181bf83f396eef8dbeb520502243cbf3776046445cf49fb67976a3161c3d`
  (28492 bytes); family B kept as cost-model delayed-projection boundary,
  with A/B recovery verification-method fields.
- `run_all.py` sha256
  `c21359ba15235a344ab646d214e188c9b2939da03956a88d58dd0452ad490a72`
  (27336 bytes); summary fields for selected/all-optimal recovery, scheduling
  dependence, carried dispositions and recovery verification method.
- `AutonomousDialecticStage1.lean` sha256
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`
  (39410 bytes), unchanged; five theorems and witnesses as above.
- `visualize.py` sha256
  `52e2e1f0308cf5dd879af48fe9983a188e3e19acbcef018b9f9863cf27bfb88f`
  (114676 bytes); 3 accessible SVGs and metadata semantics.
- `data/raw.json` schema `autonomous_dialectic_stage1_v1`, 695450 bytes,
  sha256 `274dcc821e2c36ac040138e764fd9f98f270fde3af0f4a798a7dcc05da08ef44`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`,
  312787 bytes, sha256
  `da988fe45a791b62c90705c451af630dda48c71837c71b1b72cc70e20cd1a653`.
  `results.data_files.raw.json` equals the current raw hash; summary records
  all five Lean theorem names, `shared_principles_count=12`,
  `counterexample_names` length 11, `tensions_keys` length 7, scheduling
  dependence and recovery verification method.
- Visualizations metadata:
  `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json`
  sha256 `48e072aa64aa0043464b3651768adceb4c3b87fbc8713fc7cf1dce93deb11a4e`
  (2030876 bytes), raw_sha256 equals current raw; SVGs:
  `generational_growth.svg` `4b001bdc79b56c3d29b03258364dda84fb152e9b68c4a0c9629f439161453e8d`,
  `family_comparison.svg` `36c508b505bb98a8f2bb04a109d96629b2bfaf70ec5ac1815e92e466a04f6199`,
  `rule_scale_boundaries.svg` `114fa5902b82159dd9e775495b355a97b1abe1e418fd5f798e893e3d5a699291`.
  Direct `visualize.py --check --json` observed `ok=true`,
  `checked_svg_count=3`, `errors=[]`, raw sha `274dcc82...`, semantics sha
  `5a30e0bda2d67cd0023d6b9a34584889fe39393e7cfe98bf590f4241896f259c`.
- **Gate files and manifest (fourth-rework final state):** `verifier.py` sha256
  `6bfa976e79d13b538236bff54a5917e17a8ba593f9495a66b9d5a4e252b8f99d`
  (493688 bytes), `test_stage1_contract.py`
  `716143258db29ad21b7726a3e7b89b6f4bbd40d47e22ec78379261d9a2c7c288`
  (101819 bytes), `check_stage1.py`
  `c610aff9e67d98a99f72006dc2fbb2226b15e37ac4fb3a3d20e6d74445676eb3`
  (25037 bytes). `manifest.json` regenerated by the final-gates worker over all
  30 required hashed files (10 code/Lean including
  `adaptive_topology_organization.py`, 2 data, 9 notes, 4 visualization files,
  4 root governance docs including `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
  `manuscript_necessary_fabric.md`, plus the mandatory discovery note) with
  exact sha256 hashes, `claim_count=11`, current `claim_sha256`
  `2044d50d3a316084bbaa3127109ce381e11f7a8b4f73c4080f8cdd19587e33a8`, five
  Lean theorem names in exact order, and `verifier_tamper_floor`
  `{"total":1080,"categories":15}`. Prior third-rework gate results
  (verifier 23 checks/940 probes/14 categories, pytest 9 passed, checker PASS
  at `0fbde4e6`) are historical only.

## Family A — generational scaffold/role organization (distinct mechanism)

`generational_organization.py`: finite 6-site asynchronous one-site-write
worlds on path, cycle, star and grid2x3; values vacant0, raw1, scaffold2,
role3. Initial states contain raw monomers only; no scaffold/role is supplied
or installed. Uniform rules: `nucleate_i` (vacant with >=2 raw neighbors ->
scaffold), `grow_i` (vacant/raw with adjacent scaffold -> scaffold), `role_i`
(vacant/raw with adjacent scaffold/role -> role), `catalyze_i` (vacant with
adjacent role -> scaffold), `disrupt_i` (site -> vacant). Goal:
`scaffold>=3`, `role>=2` **and** a simple alternating
SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of length 4.

Exact BFS (`budget=5`):

| topology | intact min | count-only | prevented | removed total | first role intact / removed | selected-witness recovery |
|---|---:|---:|---|---:|---|---|
| path6 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, all cost 1, max 1 |
| cycle6 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, all cost 1, max 1 |
| grid2x3 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, all cost 1, max 1 |
| star6 | unreachable (1296 states) | 5 | unreachable | null (alternating goal unreachable) | 2 / 4 | empty/no goal state |

- Path/cycle intact witness (`min 5`):
  `nucleate_1,grow_0,role_2,catalyze_3,role_4`; final state `[2,2,3,2,3,0]`;
  alternating chain `[1,2,3,4]`; organized (`scaffold+role`) counts
  `0,1,2,3,4,5` (strictly cumulative, `final_goal=true`).
- Grid2x3 intact witness (`min 5`):
  `nucleate_1,grow_0,grow_3,role_2,role_4`; final state `[2,2,3,2,3,0]`;
  alternating chain `[2,1,4,3]`.
- First scaffold intact 1; first role intact 2, prevented unreachable, removed
  total 4. Removed prefix `["nucleate_seed","disrupt_seed"]` (cost 2) returns
  to initial; remaining goal min 5, total min 7; matched budget 5 fails
  (`at_matched_budget.goal_reached=false`). Star removed total null.
- **Star obstruction:** star6 has no 4-vertex simple path (max simple path 3
  vertices: leaf-hub-leaf), so the length-4 alternating-chain goal is
  unreachable regardless of states. This is **not** an inability of roles to
  neighbor scaffolds: legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]`, with
  role0 adjacent to newly catalyzed scaffold3 (`role_scaffold_adjacency
  {"0":[1,3]}`), chain length 3 `[1,0,3]`, chain length 4 `None`. Star
  count-only goal reaches 5 (`nucleate_0,grow_1,grow_2,role_3,role_4`).
- **Equal-cost intervention control (idle vacant site 5), path/cycle/grid2x3:**
  retained prefix `["nucleate_1","disrupt_5"]` (cost 2, idle no-op) leaves the
  formed scaffold with post-prefix goal min 4/total min 6; removed prefix
  `["nucleate_1","disrupt_1"]` (cost 2, returns initial) has post min 5/total
  7; matched budget 6 retained succeeds and removed fails; no-op initial
  control `["disrupt_5","disrupt_5"]` has total 7 equal to removed. The formed
  structure saves **one** event in the generational comparison (post 5 vs 4;
  total 7 vs 6), not two. On star6 the alternating-goal values are null;
  retained idle no-op and removed return-to-initial still hold.
- **Rule/representation variants:** path6 `no_catalyze` min 7 (count-only 5;
  witness uses `disrupt_2`), `no_grow` min 5, `role_scaffold_only` min 5;
  symbolic relabeling preserves min 5 and the same witness
  (`representation_invariant=true`, `witnesses_equal=true`). Grid2x3 with
  `catalyze` disabled reaches alternating goal in 5 via
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final chain `[2,1,4,3]`, zero
  catalyze events. Final adjacency therefore does not establish causal
  generation by catalysis; catalysis saves two events on path6 (7 vs 5) but is
  not a universal necessity for final adjacency.
- **Corrected scale law and refutation counterexamples:** on path/cycle for
  even `L>=4`, minimum events `max(L,5)` and capacity `n>=max(L,5)` (each of L
  chain sites needs a write; goal counts need >=5 distinct structure sites).
  24/24 explicit schedules over n in {5,6,8,10,12}, L in {4,6,8} with
  `n>=max(L,5)` are optimal. Exact n6 path BFS: L4=5 (witness
  `nucleate_1,grow_0,role_2,catalyze_3,role_4`), L6=6 (witness
  `nucleate_1,role_0,role_2,catalyze_3,role_4,catalyze_5`). Explicit
  counterexamples: L6 n8 6-event word (old formula predicted 7); L8 n9
  8-event word (old predicted 9; old capacity `n>=10` false at n=9); L4 n5
  5-event word (old capacity `n>=6` false at n=5).
- **Scheduling dependence boundary (new fourth-rework section; see below):**
  existential formation on path/cycle/grid does not imply schedule-independent
  organization; only 10/80 path6 length-5 disruption-free words reach the
  goal, and a legal six-event growth history dead-ends in all scaffolds.

## Family B — resource condensation (cost-model boundary / delayed projection)

`resource_condensation.py` has values vacant0, raw1, double2, catalyst3,
role4; `gather` 0->2 (>=2 raw neighbors), `condense` 2->3 (>=2 raw neighbors),
`grow_catalyst` 0/1/2->3 (adjacent catalyst), `organize` 0/1/2->4 (adjacent
catalyst or role; **raw 1 permitted**, `organize_allowed_old_states=[0,1,2]`),
`disrupt` ->0. The exact condensation measurements are preserved, but
`cross_family.py` classifies family B as `cost_model_boundary_delayed_projection`
(`independent_organizational_mechanism=false`), not as an independent
organizational mechanism.

Measured data (`budget=7`, all four topologies):

- Intact goal `catalyst>=3, role>=2` in 6 events (path/cycle/grid witness
  `gather_1,condense_1,grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`;
  star seed 0 `gather_0,condense_0,grow_catalyst_1,grow_catalyst_2,organize_3,
  organize_4`); path final state `[3,3,3,4,4,0]`; catalyst counts
  `0,0,1,2,3,3,3`, role counts `0,0,0,0,0,1,2`, catalyst+role
  `0,0,1,2,3,4,5` across 6 events.
- Prevented single raw unreachable on all four; removed prefix
  `gather_seed,condense_seed,disrupt_seed` (cost 3) returns to initial,
  remaining min 6, total min 9; matched budget 7 fails. First catalyst intact
  2; first role intact 3, removed total 6, prevented unreachable.
- Equal-cost control (idle site 5, all four graphs; star uses seed 0):
  retained `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3) -> retained post 4/total 7,
  removed post 6/total 9; matched budget 7 retained true/removed false; no-op
  initial total 9 equals removed. The condensation comparison saves **two**
  events (post 6 vs 4; total 9 vs 7).
- Rule/scale data: path6 threshold1 on prevented single raw reaches goal in 6;
  threshold3, no-grow and no-organize intact unreachable. 189/189 explicit
  schedules across path/cycle/star n=6,8,10,12 (k=1..4 catalyst, r=0..3 role,
  k+r<=n) achieve `k+r+1` optimally; five exact n6 path BFS rows
  (k,r)=(1,0),(2,0),(2,1),(3,1),(3,2) match 2,3,4,5,6. Raw-using organize
  witness `gather_1,condense_1,organize_0` acts on old raw state 1, is enabled
  and yields `[4,3,1,0,0,0]`; disabled if raw organize is forbidden; 141/189
  scale schedules use the raw-site organize transition.
- **Projection evidence (cost-model boundary):** with map VAC0->0, RAW1->1,
  DOUBLE2->0, CAT3->2, ROLE4->3, projected condensation reachable states equal
  generational/generational-no-catalyze reachable states on all four graphs;
  after hiding projected-unchanged transitions the projected transition edge
  set equals the generational no-catalyze relation exactly: path 6661, cycle
  8866, star 8788, grid2x3 9828 edges. Full generational extra catalyze
  transitions are 623/756/709/733 on path/cycle/star/grid2x3. Every one of the
  27 non-empty organization count profiles per graph costs exactly one
  additional condensation event (28 total profiles including empty (0,0));
  count-only goal min 5 vs condensation goal min 6. This is a delayed
  relabeling/projection cost boundary, not independent mechanism evidence.
- **Selected-witness and all-reachable recovery:** selected-witness final
  state has 5 active structure sites, all cost 1 (max 1); path6 all-reachable
  has 560 cases/105 goals = 120 cost0, 387 cost1, 53 >1 (max 3), 0
  unrecoverable; cycle 610/34 >1, star 610/114, grid2x3 660/20; all max 3,
  `all_recover_in_1=false`. Forward BFS is a selected-example cross-check only
  for A/B; see verification method below.

## Family C — adaptive topology-register network (distinct mechanism with scope)

`adaptive_topology_organization.py`: n=4 default world with node-activity sites
0..3 and edge-register sites 4..9 for pairs
`{01:4,02:5,03:6,12:7,13:8,23:9}` (pair order 01,02,03,12,13,23). Binary state
space has `10` sites => `2^10 = 1024` states (all 1024 reached from initial in
the accessibility enumeration). Initial state: only node 0 active, all edge
registers off; no active links are supplied. Uniform one-site-write local
events:

- `bond_ij` (i<j): reads node i, node j and old edge register e_ij; if node i
  active, node j inactive and e_ij off -> e_ij=1;
- `activate_ij` (i<j): reads node i and edge e_ij; if node i active and e_ij
  on -> node j=1;
- `disrupt_edge_ij`: writes e_ij=0; `disrupt_node_i`: writes node i=0.

Goal: all n nodes active, at least n-1 active edge registers, and the active
edge graph (undirected connectivity over active edge registers) is connected
spanning all n nodes.

**Supplied interaction structure vs emergent active links.** The world declares
one binary edge register and `bond`/`activate`/`disrupt_edge` events indexed
over every unordered node pair `i<j`, together with the declared
read-index/action structure: `potential_interaction_structure =
all_pairs_complete_supplied`. This all-pairs complete potential interaction
index is a declared **supplied specialization**, not emergent. What is emergent
is which edge registers become active links during a run (initial active links
`[]`) via local bond events and thereby alter causal accessibility
(activation enablement). Active links/topology are emergent; no claim is made
that fixed graph topology or rule-index/interaction structure is fully absent.

**Representation correction.** In the baseline presentation edge bits are
separate edge-register sites, but this is a representational choice, not an
intrinsic necessity. The explicit site-local richer node-colour encoding
(`_build_node_colour_encoded_world`, `site_local_node_colour_encoding`) uses one
site per node (4 sites) with alphabet sizes 2/4/8/16: node 0 colour = activity;
node 1 = activity + incoming e01; node 2 = activity + incoming e02,e12; node 3
= activity + incoming e03,e13,e23 (edge bits stored at target endpoints). It
has 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4 disrupt_node), one write
per event, and is exhaustive-equivalent to the baseline on all
`1024 * 22 = 22,528` state/action pairs: enabled 12,544, disabled 9,984, 0
enabled discrepancies, 0 disabled discrepancies, 0 transition discrepancies,
changed-node-colour histogram `{0: 5888, 1: 6656}`, max 1 node colour changed,
goal-predicate discrepancies 0, bijection verified, and encoded intact minimum
6 with the same witness `bond_01,activate_01,bond_12,activate_12,bond_23,
activate_23`. Thus separate edge-register sites are NOT intrinsically necessary
and the earlier claim that node-colour updates cannot reproduce activation
enablement is refuted. The adaptive rule family remains distinct from the
specific family A/B baseline rule families (different rule table, causal role
and goal); that distinction is plausible but does not rest on separate
registers.

- **Intact n=4:** min 6 events, witness
  `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`; organized
  active sites (nodes + active edges) along the witness are
  `1,2,3,4,5,6,7` (strictly cumulative), final goal true.
- **Prevented:** all-inactive initial state (no active node) is unreachable
  (`states_explored=1`; no bond/activate event enabled).
- **Removed:** prefix `bond_01,disrupt_edge_01` (cost 2) returns exactly to
  initial; remaining goal min 6, total 8; removal of formed edge destroys the
  enabling structure.
- **Equal-cost intervention control (idle off edge register 23 at site 9):**
  retained prefix `bond_01,disrupt_edge_23` (cost 2, idle no-op; retained
  post active edge `["01"]`, active node `[0]`) leaves post-prefix goal min
  5/total 7; removed prefix `bond_01,disrupt_edge_01` (cost 2, returns
  initial) has post min 6/total 8; matched budget 7 retained succeeds and
  removed fails; no-op initial control
  `disrupt_edge_23,disrupt_edge_23` (cost 2) has total 8 equal to removed.
  The formed edge saves one event (post 6 vs 5; total 8 vs 7).
- **Causal accessibility before edge formation:** initial enabled `activate`
  events `[]`; initial enabled `bond` events `["bond_01","bond_02","bond_03"]`.
  History-respecting states reachable without any bond event: 2 (initial and
  node-0-disrupted), maximum active nodes 1, no enabled activate events in any
  of them (`no_activation_before_edge_formation=true`). There are also 16
  reachable states that happen to have zero currently active edges (histories
  that formed and later disrupted edges); none has an enabled activate event.
  Along the path witness each bond has `activate_enabled_before_bond=false`,
  `activate_enabled_after_bond=true`, `activation_writes_new_node_active=true`,
  `edge_persists_to_final_goal_state=true` (`bond_01` enables node 1,
  `bond_12` node 2, `bond_23` node 3;
  `each_new_persistent_edge_enables_activation=true`).
- **Rule variants:** `bond_disabled` unreachable (`states_explored=2`);
  `activate_disabled` unreachable (`states_explored=16`; node 0 can bond but
  no other node activates); initial only highest-index node 3 active
  unreachable (`states_explored=2`; declared i<j orientation has no enabled
  bond from node 3). `disrupt_edge_returns_to_initial` post equals initial
  true, total 8.
- **Connectivity counterexample:** reachable word
  `bond_01,activate_01,bond_12,bond_02,activate_02,bond_03,activate_03,
  disrupt_edge_03` (all events enabled) yields state
  `[1,1,1,1,1,1,0,1,0,0]`: all 4 nodes active, 3 active edges
  `["01","02","12"]` (>=n-1=3), but triangle on {0,1,2} isolates node 3, so
  `connected=false`, `goal=false`; edge count alone is insufficient.
- **Scale:** path-chain schedule `bond_01,activate_01,...,bond_{n-1,n},
  activate_{n-1,n}` for n=4,5,6,7 has event counts 6,8,10,12 = `2(n-1)`,
  all 4/4 schedules optimal. Exact BFS confirms n=4 min 6 (155 states explored
  within the 1024-state space) and n=5 min 8 (2048 states explored). Lower
  bound: n-1 new node-activity sites plus n-1 new edge-register sites, each
  requiring a distinct one-site write, so `>=2(n-1)` events; now formalized
  site-indexedly in Lean.
- **Selected-witness damage recovery (corrected fourth-rework interpretation):**
  selected optimal path-witness endpoint `[1,1,1,1,1,0,0,1,0,1]` has 7 active
  structure sites (nodes 0-3; active edges 01,12,23): 3 cost-1 repairs
  (`disrupt_node_1` -> `activate_01`, `disrupt_node_2` -> `activate_12`,
  `disrupt_node_3` -> `activate_23`), 3 cost-3 repairs (`disrupt_edge_01` ->
  `disrupt_node_1,bond_01,activate_01`; `disrupt_edge_12` ->
  `disrupt_node_2,bond_02,activate_02`; `disrupt_edge_23` ->
  `disrupt_node_3,bond_03,activate_03`), 1 irrecoverable (`disrupt_node_0` ->
  `[0,1,1,1,1,0,0,1,0,1]`). It is **not one-step**; exhaustive recovery is not
  harsher than the selected witness at the per-goal profile level.
- **All optimal endpoints:** 6 distinct optimal endpoint states from 142
  optimal words (word counts 1,6,15,15,15,90); every endpoint has the same
  3/3/1 profile (`profile_deviations=0`), selected endpoint index 0.
- **All-reachable recovery boundary for C:** 1024 reachable states (full
  1024), 38 reachable goal states (full 38; edge-count distribution
  `{3:16,4:15,5:6,6:1}`), 296 damage cases: `{cost0:84, cost1:96, cost2:18,
  cost3:60, unrecoverable:38}`. All 38 unrecoverable are `disrupt_node_0`;
  max recoverable cost 3; `all_recover_in_1=false`; examples as in the fourth-
  auditor correction above. Reverse BFS all 296 cases plus exhaustive forward
  BFS all 296 cases (258 recoverable + 38 unrecoverable), 0 discrepancies.

## Recovery boundary (all-reachable versus selected-witness; A/B/C)

Selected-witness recovery is measured from the final goal state of the
selected optimal witness and is named
`witness_final_state_recovery`/`witness_all_single_site_recoverable`/
`witness_max_repair_cost`; for C the separate
`selected_witness_damage_recovery` records the 7-site 3/3/1 profile. For A/B
the selected-witness final state has 5 active sites and recovers all in 1
event (max 1); for C selected-witness recovery is not one-step (3 cost1, 3
cost3, 1 irrecoverable). `all_reachable_goal_damage_recovery` separately
enumerates every state reachable from initial, every reachable goal state, and
every active structure site in each goal state; it applies local disruption and
computes exact minimum local events to any goal-predicate state via multi-source
reverse BFS over the full finite product state space. **A/B** confirm only
selected examples by forward BFS (`exhaustive_forward_bfs_all_cases=false`; A
selected count 0 because there are 0 >1 cases; B selected count 5 up to
example_limit), while **C** confirms every one of its 296 cases by forward BFS
(258 recoverable + 38 unrecoverable, 0 discrepancies;
`exhaustive_forward_bfs_all_cases=true`). No exhaustive independent forward-BFS
across all families is claimed.

| family | graph | reachable goal states | total cases | cost0 | cost1 | >1 | unrecoverable | max recoverable | all_recover_in_1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A gen | path | 25 | 137 | 20 | 117 | 0 | 0 | 1 | true |
| A gen | cycle | 44 | 240 | 36 | 204 | 0 | 0 | 1 | true |
| A gen | grid2x3 | 54 | 294 | 44 | 250 | 0 | 0 | 1 | true |
| A gen | star | 0 | 0 | 0 | 0 | 0 | 0 | null | null (vacuous) |
| B cond | path | 105 | 560 | 120 | 387 | 53 | 0 | 3 | false |
| B cond | cycle | 115 | 610 | 120 | 456 | 34 | 0 | 3 | false |
| B cond | star | 115 | 610 | 120 | 376 | 114 | 0 | 3 | false |
| B cond | grid2x3 | 125 | 660 | 120 | 520 | 20 | 0 | 3 | false |
| C adaptive n4 | n4 | 38 | 296 | 84 | 96 | 78 (18 cost2 + 60 cost3) | 38 | 3 | false |

Family C detailed histogram: `{0:84, 1:96, 2:18, 3:60, unrecoverable:38}`;
all 38 unrecoverable `disrupt_node_0`; `cost_counts_by_site`: each of 6 edge
sites `{0:14, 3:10}`, `node_0 {unrecoverable:38}`, `node_1 {1:24, 2:14}`,
`node_2 {1:34, 2:4}`, `node_3 {1:38}`. Cost-3 example: goal
`[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` ->
`[1,1,1,1,0,0,0,0,1,1]`, repair `[disrupt_node_1,bond_01,activate_01]` (3
events); cost-2 example: same goal, `disrupt_node_1` ->
`[1,0,1,1,0,0,1,0,1,1]`, repair `[bond_01,activate_01]`; irrecoverable
example: same goal, `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`. Bridge-edge
disruption needs 3 events because `bond_{ij}` requires the target node
inactive (disrupt target, bond, reactivate). Family B path6 example: goal
`[3,4,3,3,4,0]`, disrupt site 0, 3 events `disrupt_1,grow_catalyst_1,organize_0`.

**Qualification of sustained-organization synthesis (honest A/B/C
distinction).** Recovery/persistence is rule-dependent and material to the
synthesis. A all-reachable cases recover within one event on its finite
graphs/predicates (star vacuous); B has >1-event cases (path6 53/560, max 3)
but no irrecoverable cases and its selected witness is all cost 1; C has 38
irrecoverable node-0 disruptions, 60 cost-3 bridge-edge repairs, only 96/296
cost-1 cases, and its selected witness and all 6 optimal endpoints already
have 3 cost-1/3 cost-3/1 irrecoverable. The earlier statement that selected-
witness adaptive recovery is one-step or that exhaustive recovery is harsher
than the selected witness is false. Recovery is to any goal-predicate state,
not exact restoration (the cost-3 witness reaches a different connected
spanning goal). No universal repair claim is made.

## Scheduling dependence boundary (generational, new fourth-rework boundary)

`generational_organization.scheduling_dependence_study()` enumerates fully
enabled disruption-free length-5 words from each topology's intact initial
state (only `nucleate/grow/role/catalyze`; no disruptions), and legal six-event
disruption-free growth histories on path6:

| topology | total enabled disruption-free length-5 words | goal words | failing words | distinct goal endpoints |
|---|---:|---:|---:|---:|
| path6 | 80 | 10 | 70 | 4 |
| cycle6 | 256 | 26 | 230 | 9 |
| star6 | 1920 | 0 | 1920 | 0 |
| grid2x3 | 1040 | 172 | 868 | 11 |

- Same-budget examples on path6 from intact initial state `[1,0,1,0,0,0]`:
  goal word `nucleate_1,grow_0,role_2,catalyze_3,role_4` -> `[2,2,3,2,3,0]`
  (`goal_reached=true`); failing word `nucleate_1,grow_0,grow_2,grow_3,
  grow_4` -> `[2,2,2,2,2,0]` (`goal_reached=false`). Both are fully enabled
  and disruption-free.
- Legal six-event dead-end growth history:
  `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`
  (`final_all_scaffolds=true`, `legal_all_events_enabled=true`). At that state
  `enabled_non_disruption_actions=[]`, `enabled_all_actions =
  [disrupt_0..disrupt_5]`, and `no_further_non_disruption_action_enabled=true`.
  There are 5 same-length dead-end words (permutations of
  `grow_0,grow_2,grow_3,grow_4,grow_5` after `nucleate_1`).
- `existence_vs_schedule_independence`: `existential_local_formation=true`,
  `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`. The results establish
  existential local formation under some legal schedules, not schedule-
  independent organization.
- `carried_question_disposition` for
  `notes/autonomous_organization/discoveries.md:34-36`:
  status `dispositioned_boundary_schedule_dependence`; explicitly dispositions
  the carried question ("Whether local self-assembly + cumulative role/scaffold
  growth transfers to asynchronous concurrent scheduling, adaptive graph
  topologies and resource-constrained distributed systems; planned next work
  under revised agenda") as a boundary/refuted schedule-independent claim.
  Future work should redirect to schedule-dependence quantification (what
  fraction/conditions of schedules organize, and what makes organization
  robust) rather than treating an existential witness as schedule-independent.
  The frozen prior file `notes/autonomous_organization/discoveries.md` was not
  edited.

## Cross-family synthesis

Direct `cross_family.build_study()` runs without wrappers and currently equals
stored `raw.cross_family`; current counts are **12 shared principles**, **11
counterexamples**, and **7 tension entries** (`tensions_resolved_scoped`;
`tensions_keys` sorted list `['autonomous_vs_supplied', 'cumulative_not_isolated',
'intact_prevented_removed', 'physical_lifts',
'rules_topology_representation_scale', 'scheduling_dependence_boundary',
'universal_necessity']`). Counterexample names include
`condensation_delayed_projection_not_independent_mechanism`,
`recovery_selected_witness_does_not_generalize`,
`adaptive_topology_bond_disabled_unreachable`,
`adaptive_topology_activate_disabled_unreachable`,
`adaptive_topology_edge_count_not_connectivity`,
`adaptive_topology_oriented_bond_rule_boundary`,
`separate_edge_register_sites_not_intrinsically_necessary`,
`adaptive_node_0_disruption_irrecoverable`,
`adaptive_bridge_edge_disruption_requires_three_events`,
`schedule_dependence_path6_only_10_of_80_words_reach_goal`,
`schedule_dead_end_all_scaffold_no_non_disruption_action`.

Mechanism classification is explicit: Family A role-catalyzed generational
scaffold/role
(`independent_role_catalyzed_generational_scaffold_mechanism`); Family C
adaptive topology-register network
(`distinct_autonomous_topology_register_mechanism`,
`independent_organizational_mechanism=true`, distinct from the specific A/B
baseline rule families, with supplied all-pairs potential interaction index and
emergent active links; not an intrinsic separate-register claim); Family B
`cost_model_boundary_delayed_projection`
(`independent_organizational_mechanism=false`).

Matched controls with idle site/register cost hold prefix cost fixed:

| family | retained post / total | removed post / total | matched budget | no-op total | saving |
|---|---|---|---|---|---:|
| A generational | 4 / 6 | 5 / 7 | 6 (retained true, removed false) | 7 | 1 |
| B condensation | 4 / 7 | 6 / 9 | 7 (retained true, removed false) | 9 | 2 |
| C adaptive | 5 / 7 | 6 / 8 | 7 (retained true, removed false) | 8 | 1 |

Shared principles (12) include the two distinct mechanisms, autonomous onset,
potential interaction index vs emergent active links, cumulative organization,
matched intact/prevented/removed controls, structure enabling further
organization, the qualified recovery boundary A/B/C (selected adaptive
endpoint 3/3/1; all 6 optimal endpoints same 3/3/1; exhaustive C 38
goals/296 cases with 38 irrecoverable node-0 and 60 cost-3; A <=1 on
nonvacuous; B path6 53 >1 max 3), the schedule-dependence boundary (path6
10/80 goal words; all-scaffold dead-end; existence vs schedule independence),
cross-topology boundaries, scale/lower bounds, representation equivalence
(22,528 pairs, 0 discrepancies, max 1 node colour changed; separate edge
registers not intrinsically necessary), and rule boundaries/counterexamples.
`recovery_verification_method` records A/B reverse-BFS all cases plus selected
forward-BFS only (A 0, B 5; `exhaustive_forward_bfs_all_cases=false`) and C
reverse-BFS all cases plus exhaustive forward-BFS all 296 (258+38;
`exhaustive_forward_bfs_all_cases=true`), with no exhaustive independent
forward-BFS across all families claimed. `carried_question_dispositions`
contains the `notes/autonomous_organization/discoveries.md:34-36` entry with
status `dispositioned_boundary_schedule_dependence`. Condensation's exact data
remain as the delayed-projection boundary. All principles are scoped to the
declared finite worlds; no universal necessity claim is made.

## Formalization (Lean; five theorems, unchanged statements)

`experiments/autonomous_organization/dialectic/stage1/
AutonomousDialecticStage1.lean` (sha256
`9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`,
unchanged) compiles rc0 in a read-only temp-copy probe, has no forbidden tokens
(`sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`), and the read-only
`#print axioms` probe reports standard axioms only:

- `first_writer_necessity`: axioms `propext, Quot.sound`. Statement: for finite
  `n`, any `Q`, deterministic one-site-write `LocalEvent`s, successful word
  `runLocal x word = some y`, if `active (x i)=false` and `active (y i)=true`,
  then `∃ e ∈ word, e.write = i`. Correspondence: local-event core
  `apply_event`/`run_word` one-site writes in `autonomy_core.py`.
- `autonomous_accumulation_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: `(activeSites active y \ activeSites active x).card ≤
  word.length`. Correspondence: cumulative structure counts for value-predicate
  families; adaptive binary activity uses the site-indexed helper lemmas below.
- `combined_structure_growth_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement:
  `((structureSites p q y) \ (structureSites p q x)).card ≤ word.length` for
  arbitrary value predicates `p,q`. Correspondence: `SCAF ∨ ROLE` in Family A
  and `CAT ∨ ROLE` in Family B; binary adaptive uses site-indexed predicates
  instead.
- `condensation_priming_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: with concrete `CondRuleTag`/`condRule` and word
  events all `CondAdmissible`, initial tokens in `{VAC, RAW}`, `k >= 1` final
  structure sites (`CAT` or `ROLE`), `k + 1 <= word.length`. Structural rule
  analysis (`condRule_structure_write`,
  `admissible_structure_write_primed_or_neighbor`) shows every admissible
  structure write reads an already-structure neighbor or overwrites old
  `DOUBLE`; `constantCatEvent_not_admissible` excludes the constant no-read
  structure writer. Nonvacuity/correspondence witnesses: `cond_rule_examples`,
  `cond_run_witness` (`condInit = [RAW,VAC,RAW,VAC,VAC,VAC]`, `condWord =
  [gather_1,condense_1,grow_catalyst_2,organize_0]`, `condFinal =
  [ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structure sites), `cond_admissible_witness`,
  `cond_init_witness`, `cond_disrupt_run_witness`, and tight
  `condensation_witness_lower_bound : 3 + 1 <= 4`. Correspondence to Family B
  rules and `k+r+1` law (189 schedules, exact n6 BFS 2,3,4,5,6).
- `adaptive_topology_spanning_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement: site-indexed `nodeActive
  edgeActive : Fin nsites → Q → Bool`, disjoint `Nnodes`/`Nedges`, initial
  node-active count `≤1`, no edge-active site, final all `Nnodes` node-active
  and at least `Nnodes.card-1` edge-active sites in `Nedges`
  `=> 2*(Nnodes.card-1) ≤ word.length`, via
  `site_indexed_accumulation_lower_bound` and
  `site_indexed_combined_structure_growth_lower_bound`; connectivity not
  assumed. Binary `Bool` witness `n=4` sites 0..9 nodes 0..3/edges 4..9,
  `adaInit` only node 0 true, `adaWord` = `bond_01,activate_01,bond_12,
  activate_12,bond_23,activate_23`; all premises proved by `decide`
  (`ada_run_witness`, `ada_hpartition`, `ada_hinitNode`, `ada_hinitEdge`,
  `ada_hfinalNodes`, `ada_hfinalEdges`); tight
  `adaptive_witness_lower_bound : 2*(4-1) ≤ 6` and `ada_witness_counts`
  (4 nodes, 3 active edges, 6 events). No value-only predicate claim.

`theorem_map.tsv` contains all five exact rows with statement, assumptions,
operational correspondence and axiom columns; it is unchanged in this rework.

## Verification status (fourth rework; final gates PASS)

Observed read-only in this fourth-rework documentation step:
- `selected_witness_damage_recovery(4)` recomputed: equals `raw`; 7 active
  structure sites; histogram `{'1':3,'3':3,'unrecoverable':1}`; refuted prior
  interpretations both false.
- `all_optimal_goal_endpoints_recovery(4)` recomputed (8.11s): equals `raw`;
  6 endpoints, 142 optimal words, profile histogram
  `{'cost1=3,cost3=3,unrecoverable=1': 6}`, deviations 0, selected index 0.
- `all_reachable_goal_damage_recovery(4)` recomputed (0.26s): equals `raw`;
  1024 states, 38 goals, 296 cases, histogram `{0:84,1:96,2:18,3:60,
  unrecoverable:38}`, all 38 unrecoverable node-0; verification_method
  exhaustive forward BFS true, 258 recoverable + 38 unrecoverable checked;
  forward check passed with 0 discrepancies.
- `generational_organization.scheduling_dependence_study()` recomputed
  (0.05s): equals `raw`; per-topology goal/total path 10/80, cycle 26/256,
  star 0/1920, grid2x3 172/1040; dead-end witness and 5 same-length dead ends
  as above; `existential_local_formation=true`,
  `schedule_independent_organization=false`; carried disposition status
  `dispositioned_boundary_schedule_dependence`.
- `cross_family.build_study()` recomputed (12.04s): equals `raw`; 12 shared
  principles, 11 counterexamples, 7 tensions; recovery_verification_method
  statement and family A/B/C flags as above; carried disposition present.
- `visualize.py --check --json`: rc0, `ok=true`, `checked_svg_count=3`,
  `errors=[]`, raw sha `274dcc82...`, semantics sha `5a30e0bd...`, metadata
  sha `48e072aa...`, SVG hashes as in Evidence base.
- Read-only Lean compile + `#print axioms` probe (temp copy, current unchanged
  Lean file): rc0; `first_writer_necessity` depends on `[propext,
  Quot.sound]`; the other four theorems depend on `[propext,
  Classical.choice, Quot.sound]`; forbidden tokens `[]`.
- `results.data_files.raw.json` equals current raw sha; summary records all
  five Lean theorem names, shared count 12, counterexample count 11, tensions
  count 7, scheduling dependence and recovery verification method.

**Final-gates validation (PASS):** `verifier.py --json` rc0 `status=PASS`,
27 checks, 0 errors, **1080 tamper probes across 15 categories**, 0 tamper
failures; `pytest -q test_stage1_contract.py` rc0, **10 passed** (272.22s);
`visualize.py --check --json` rc0 `ok=true`, 3 SVGs, `errors=[]`;
`check_stage1.py --json` rc0 `overall=PASS`, `errors=[]` from repository root
and `/tmp` with Lean compile rc0, all five theorems axiom-clean
(`first_writer_necessity` on `[propext, Quot.sound]`, other four on
`[propext, Classical.choice, Quot.sound]`; forbidden tokens `[]`), and
preservation baseline `5277dc49` showing only allowed dialectic prefixes plus
the exact mandatory discovery note changed, frozen prior trees and root
`claims.tsv` byte-identical. `manifest.json` covers all 30 required hashed
files with exact sha256, `claim_count=11`, current `claim_sha256`, five
theorem names synchronized across verifier/checker/manifest/theorem_map/
results summary, and tamper floor 1080/15. All final gates 100% PASS (0
errors/0 failures). Prior third-rework gate results
(verifier 23 checks/940 probes/14 categories, pytest 9 passed, checker PASS
at `0fbde4e6`) are historical only.

## Prior-art context (context only; no novelty claim)

Primary sources were fetched and read directly in the earlier rework (search
results used only as leads; preserved as context):

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010; 10 pages).
  Section 2 defines reflexively autocatalytic (RA), F-generated (F), and RAF
  sets and states RAF is necessary but not sufficient for life/heredity. Used as
  neighboring prior art for catalytic closure; no novelty claim.
- Gravner, J., Griffeath, D. (1998), "Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems", *Advances in Applied Mathematics*
  21(2):241-304, DOI `10.1006/aama.1998.0599`,
  https://www.math.ucdavis.edu/~gravner/papers/cagrowth.pdf (59-page PDF fetched
  and read). Section 2 eq. (2.1) defines Threshold Growth; Theorem 1 (PDF p. 6)
  states the Shape Theorem (linear spread, limiting shape, seed independence,
  convexity, polygon). Synchronous 2D CA context only; Stage 1 uses finite
  asynchronous one-site-write local-event worlds with event-count budgets and
  makes no theorem-number/priority claim.
- Alternative-terminology search (adaptive topology local events; edge registers;
  node colours; distributed self-assembly) returned graph-rewriting,
  distributed-self-assembly and dynamic-network literature as broad neighboring
  context, no direct prior art matching this finite operational construction;
  no novelty or priority claim made.

## Scope, open questions, no overclaims

Finite deterministic exact local-event worlds; event count is the cost, not a
clock; no primitive global clock, metric, lattice, physical substrate,
curvature, quantum, gravity, agency, evolutionary-selection or spatial-dimension
claim. Family B is a cost-model delayed-projection boundary, not independent
mechanism evidence. Family C has a supplied all-pairs complete potential
interaction index, emergent active links/topology, non-intrinsic separate
edge-register presentation, and an explicit recovery boundary (38 irrecoverable
node-0 disruptions and 60 cost-3 cases out of 296; selected/all-optimal 3/3/1).
The results establish existential local formation under some legal schedules,
not schedule-independent organization; path6 has only 10/80 goal words and a
legal all-scaffold dead-end history. Open: general arbitrary-rule/stochastic/
continuous/infinite-state/asymptotic organization theory; schedule-dependence
quantification and conditions for schedule-robust organization; universal
scaffold/catalyst/topology necessity; intrinsic/representation-invariant
necessity of distinct edge registers (refuted for this encoding; general
characterization open); universal repair rates (false for studied B/C cases
and A star vacuous; C irrecoverable node-0 disruptions); observer-relative
discovery; shared universal fabric-response laws; and all physical/quantum/
gravity lifts (requiring explicit additional axioms). Counts of checks, probes,
schedules, theorems and tests are validation scaffolding, not conceptual
progress measures.

## Changed files and final sync status

- **Changed by this fourth-rework documentation and final-gates steps:** the
  permitted Stage-1 notes `notes/autonomous_organization/dialectic/stage1/{report.md,STATUS.md,
  ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,discoveries.md}`
  and `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  `orientation.md` (rewritten fourth-rework pre-work record with five points)
  and `theorem_map.tsv` (five unchanged Lean rows) were retained unchanged.
- **Changed earlier in this fourth-rework implementation step (not by this
  notes worker):** `adaptive_topology_organization.py`,
  `generational_organization.py`, `cross_family.py`,
  `resource_condensation.py`, `run_all.py`, `visualize.py`, `data/raw.json`,
  `data/results.json`, and the four visualization files (metadata + 3 SVGs)
  under `notes/autonomous_organization/dialectic/stage1/visualizations/`.
  `AutonomousDialecticStage1.lean` is unchanged (`9764ee33...`).
- **Final-gates sync complete:** the verifier worker refreshed `verifier.py`,
  `test_stage1_contract.py`, and `check_stage1.py`; the final-gates worker
  regenerated `manifest.json` (exact hashes for all 30 required files,
  `claim_count=11`, current `claim_sha256`, five theorem names, verifier tamper
  floor 1080/15) and ran final gates from repository root and `/tmp` (both
  PASS). No code, data, Lean, verifier, tests, checker, visualization or prior
  file was edited by the notes worker; the final-gates worker regenerated
  `manifest.json` and updated final-gate status wording in permitted Stage-1
  notes and the mandatory discovery note.
