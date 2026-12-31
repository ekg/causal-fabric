> **Replacement-session provenance (authoritative; supersedes historical branch).**
> This file is a scientific record reissued in the clean baseline worktree
> (`5277dc49`) by fresh orientation-compliant research-worker session
> `bc83af7e-6450-42a5-80a9-e9243bbc0976` (session log id
> `01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 2026-12-31T21:08:58.670Z),
> after full mandatory reads of `AGENTS.md`, `DIRECTION.md`,
> `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and `manuscript_necessary_fabric.md`
> (21:09:08Z–21:09:22Z) and after writing replacement `orientation.md`
> (21:09:25Z–21:09:49.199Z), before the first historical-branch inspection
> (21:09:50Z) and before copying any retained artifact (21:11:53Z). It
> supersedes historical branch `ao-stage1-pre-replacement` (commit `8010ee86`)
> for submission. All historical-branch provenance, session IDs, commit/audit
> references, hashes and gate results below are retained as archival
> scientific/historical record only and are **not relied upon** for submission;
> historical orientation exceptions exist only in the archived branch and are
> not retroactively cured. No retained noncompliant contributor is relied upon.
> Authoritative replacement provenance/orientation evidence:
> `REPLACEMENT_PROVENANCE.md` and `ORIENTATION_EVIDENCE.md`; replacement
> manifest/gate values are in the replacement final-validation section of
> `STATUS.md`, in those provenance records, and in the final acceptance report.
> Replacement `orientation.md` sha256:
> `b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`.
> Scientific findings/results below are preserved.

# Stage 1 Report — Autonomous Organization Dialectic (fifth auditor rework)

## Replacement reissue status (authoritative, 2026-12-31)

This scientific report is reissued in the clean baseline worktree (`5277dc49`)
by fresh orientation-compliant research-worker session
`bc83af7e-6450-42a5-80a9-e9243bbc0976` (session log id
`01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 21:08:58.670Z) after mandatory
reads of `AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` (21:09:08Z–21:09:22Z), after writing
replacement `orientation.md` (21:09:25Z–21:09:49.199Z), before first
historical-branch inspection (21:09:50Z), and before copying retained
artifacts (21:11:53Z). It supersedes historical branch
`ao-stage1-pre-replacement` (commit `8010ee86`) for submission. All
historical-branch provenance, session IDs, commit/audit references, hashes and
gate results in the report body below are retained as archival
scientific/historical record only and are **not relied upon**; historical
orientation exceptions exist only in the archived branch and are not
retroactively cured. No retained noncompliant contributor is relied upon. The
main thread performed only git coordination.

Authoritative replacement manifest/gates: 30 required files hashed with current
sha256; `claim_count=11`; `claim_sha256`
`9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`; five Lean
theorem names; tamper floor `{"total":1252,"categories":16}`; replacement
`orientation.md` sha256
`b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`;
`verifier.py --json` PASS 30 checks/0 errors/1252 probes/16 categories/0
failures; `pytest -q test_stage1_contract.py` 11 passed in 422.68s;
`visualize.py --check --json` ok=true/3 SVGs/errors=[];
`check_stage1.py --json` overall PASS `errors=[]` from repository root and
`/tmp` (Lean compile/axioms rc0, allowed axioms only; strict preservation
baseline `5277dc49` with only AO dialectic prefixes + exact discovery note).
Manifest sha256, full provenance and orientation evidence:
`REPLACEMENT_PROVENANCE.md`, `ORIENTATION_EVIDENCE.md`, and the replacement
final-validation section of `STATUS.md`.

## Historical branch report text (archival only; superseded by replacement)

Run `d-20261231T092855-86b69918`, stage 1. Governing vision: `DIRECTION.md`
(read in full with `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`). Replacement orientation record:
`notes/autonomous_organization/dialectic/stage1/orientation.md`, authored by
fresh replacement session `bc83af7e-6450-42a5-80a9-e9243bbc0976` after the
mandatory full reads and before any branch inspection or artifact copy,
retaining the five required points and superseding the historical branch for
submission. The historical branch's orientation and provenance text is archival
only and not relied upon. The `{n-2,n-1}` adaptive scale schedule and the
condensed 741-word discovery note are preserved.

## Rework basis and fifth-auditor corrections

The independent auditor disapproved commit `e8982037` at
`2026-12-31T15:59:54.828Z` (auditId
`7b75fa8e-5356-4a16-9526-10372bd5f935`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`; provider `openai-codex/gpt-6.3-astra`). The auditor
reproduced both data files byte-for-byte, verified the Lean proofs and
independent verifier, and confirmed baseline preservation, but found three
interpretation errors. All three are corrected in the current fifth-rework
implementation/data and notes; prior third/fourth-auditor corrections are
preserved below.

1. **Adaptive recovery overstated in the opposite direction — CORRECTED /
   REFUTED.** The prior fourth-rework text at `report.md:540-541` claimed that
   exhaustive recovery is not harsher than the selected witness at the
   per-goal profile level. That claim is deleted and explicitly refuted; no
   not-harsher claim is made anywhere in these notes or the discovery note.
   The current `adaptive_topology_organization.py` records the exact
   enumeration of all **16 reachable seven-site goals** (4 active node sites
   + 3 active edge registers, i.e. connected spanning trees of K4) with the
   documented **sorted-cost ordering**: per-goal profile is the 7 per-active-
   site recovery costs sorted ascending over finite costs with
   `unrecoverable` last (equivalently unrecoverable ranked above any finite
   cost); comparison is componentwise by rank with any finite cost <
   unrecoverable. The selected witness profile is
   `[1,1,1,3,3,3,unrecoverable]` (selected goal state
   `[1,1,1,1,1,0,0,1,0,1]`, active edges `{01,12,23}`). Exact results:
   - **10 of 16 strictly worse** than the selected witness, **6 equal**,
     **0 better**, **0 incomparable** (`comparison_counts` =
     `{"strictly_worse":10,"equal":6,"strictly_better":0,"incomparable":0}`;
     `matches_expected_seven_site_goals=true`,
     `strictly_worse_count_matches_auditor=true`).
   - Worst sorted profile `[1,2,2,3,3,3,unrecoverable]` at active edges
     `{03,13,23}` (goal state `[1,1,1,1,0,0,1,0,1,1]`; cost histogram
     `{1:1, 2:2, 3:3, unrecoverable:1}`; `worst_profile_goal_count=1`). The
     auditor's example is reproduced exactly: active edges `{03,13,23}` yield
     `[1,2,2,3,3,3,unrecoverable]` vs selected
     `[1,1,1,3,3,3,unrecoverable]`.
   - Sorted-profile histogram over the 16 seven-site goals:
     `{1,1,1,3,3,3,unrecoverable: 6; 1,1,2,3,3,3,unrecoverable: 9;
     1,2,2,3,3,3,unrecoverable: 1}`. The 16 seven-site goals account for
     112 damage cases with histogram `{1:37, 2:11, 3:48, unrecoverable:16}`;
     **all 16 contain one unrecoverable node-0 disruption and zero cost-0
     cases**.
   - **The 38-goal all-reachable set is distinct:** 16 seven-site goals (edge
     count exactly 3) are a strict subset of the **38 reachable goal states**
     (edge-count distribution `{3:16, 4:15, 5:6, 6:1}`). The other **22
     extra-edge goals** account for 184 damage cases with histogram
     `{0:84, 1:59, 2:7, 3:12, unrecoverable:22}`. All **84 cost-0 cases** lie
     in the extra-edge goals (disrupting a redundant extra edge still leaves
     a goal-predicate state); there are **0 cost-0 cases among the 16 tree
     goals**.
   - Exhaustive all-reachable recovery preserves the **296 damage cases**
     over 38 goals and histogram `{cost0:84, cost1:96, cost2:18, cost3:60,
     unrecoverable:38}`; all 38 unrecoverable are `disrupt_node_0`, max
     recoverable cost 3, `all_recover_in_1=false`.
   - **Exhaustive per-goal profiles CAN be strictly worse than the selected
     witness** (10/16 seven-site goals strictly worse, including
     `{03,13,23}` -> `[1,2,2,3,3,3,unrecoverable]`); the earlier not-harsher
     claim is refuted (`exhaustive_recovery_not_harsher_claim_refuted=true`,
     `exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness
     =true`). The selected 7-site **3/3/1** profile (3 cost-1, 3 cost-3, 1
     irrecoverable node-0 disruption) and the 296-case histogram are preserved.
   - The full 16-row enumeration is given in the "Seven-site per-goal
     comparison" subsection below.
2. **Identical recovery counts do not imply identical repair actions —
   CORRECTED.** The prior `cross_family.py:1053-1056` text generalized the
   selected path's repair actions to all optimal endpoints; that
   generalization is removed and explicitly refuted. Current
   `all_optimal_goal_endpoints_recovery(4)` enumerates **6 distinct optimal
   endpoint states from 142 optimal words** (endpoint word counts
   `1,6,15,15,15,90`). Every endpoint has the same **3/3/1 count profile**
   (`profile_deviations=0`; `profile_histogram={"cost1=3,cost3=3,
   unrecoverable=1":6}`), **but the 6 endpoints have 6 distinct repair-action
   mappings** (`all_endpoints_share_identical_repair_actions=false`,
   `repair_actions_depend_on_active_edge_topology=true`,
   `distinct_repair_action_mapping_count=6`). Endpoint active edge sets are
   `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
   `{01,02,03}`. For the optimal endpoint with active edges `{01,02,03}`,
   `disrupt_node_2` repairs in 1 event with **`activate_02`** while
   **`activate_12` is disabled** (`e12` off; enabled activate events after
   disruption `[activate_01, activate_02, activate_03]`), whereas the selected
   path endpoint `{01,12,23}` repairs `disrupt_node_2` with **`activate_12`**.
   Per-endpoint records retain the active edge set, full sorted profile/cost
   histogram, `repair_actions_by_damage_event`, `explicit_repair_actions`,
   `full_damage_profile` and `node2_disruption_repair_evidence`; do not
   generalize selected-witness repair actions to other optimal endpoints.
3. **Dead-end counts qualified — CORRECTED.** The prior fourth-rework
   `report.md:636` reported five same-length dead-end words without
   qualification. Current `scheduling_dependence_study()` exactly enumerates
   all **160 enabled disruption-free length-6 path6 words**: **all 160 are
   terminal without any enabled non-disruption action**
   (`path6_length6_terminal_without_disruption_count=160`,
   `path6_length6_nonterminal_without_disruption_count=0`,
   `path6_length6_all_terminal_without_disruption=true`); **125 fail the
   organization goal** and **35 reach it**
   (`path6_length6_goal_failing_count=125`,
   `path6_length6_goal_reaching_count=35`); **32 distinct endpoints with 5
   words each**, **7 distinct goal endpoints**; and **only 5 words end
   entirely in scaffolds** (`path6_length6_all_scaffold_dead_end_count=5`),
   a **subset** of the 125 goal-failing / 160 terminal words. Structure
   histogram over the 160 words: `scaffold=6,role=0:5`;
   `scaffold=5,role=1:25`; `scaffold=4,role=2:50`;
   `scaffold=3,role=3:50`; `scaffold=2,role=4:25`; `scaffold=1,role=5:5`.
   The prior length-5 counts are preserved: path6 **80 total / 10 goal / 70
   fail** (4 goal endpoints), cycle6 **26/256** (9 goal endpoints), star6
   **0/1920**, grid2x3 **172/1040** (11 goal endpoints). The legal six-event
   dead-end witness `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` ->
   `[2,2,2,2,2,2]` with `enabled_non_disruption_actions=[]` and
   `enabled_all_actions=[disrupt_0..disrupt_5]` remains valid; its five
   all-scaffold words are the qualified subset above.

## Prior third/fourth-auditor corrections retained (unchanged Lean and model facts)

The third-auditor findings were resolved at commit `0fbde4e6` (auditId
`eb287de8-666e-4886-8feb-4d41c247c53f`, `2026-12-31T12:47:25.735Z`) and the
fourth-auditor findings at commit `e8982037` (auditId
`bd311cb0-ccb8-4b47-8c4c-1907fd4f87df`,
`2026-12-31T13:58:23.165Z`) and remain in force, with the three fifth-rework
interpretation corrections above:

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
   witnesses: `cond_rule_examples` (all five tags), `cond_run_witness` path6
   `[RAW,VAC,RAW,VAC,VAC,VAC]` +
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
4. **Condensation cost boundary, equal-cost, star/grid/scale/organize,
   scheduling disposition, and verification-method honesty.** Preserved:
   - Family B classified `cost_model_boundary_delayed_projection`
     (`independent_organizational_mechanism=false`); projection VAC0->0,
     RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3 reproduces the generational
     no-catalyze reachable transition relation on all four graphs after
     hiding projected-unchanged transitions (path/cycle/star/grid edges
     6661/8866/8788/9828; extra catalyze edges 623/756/709/733; 28 profiles
     per graph with 27 nonempty, each +1; goal min 6 vs count-only 5).
   - Equal-cost savings A one (4/6 vs 5/7, matched budget 6, no-op 7), B two
     (4/7 vs 6/9, matched 7, no-op 9), C one (5/7 vs 6/8, matched 7, no-op 8).
   - Star6 alternating goal unreachable due to no 4-vertex simple path (max
     simple path 3 vertices), not inability of roles to neighbor scaffolds
     (legal witness `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ->
     `[3,2,1,2,0,0]`, chain3 `[1,0,3]`, chain4 `None`; count-only 5);
     grid2x3 no-catalyze reaches the alternating goal in 5
     (`nucleate_1,grow_0,grow_3,role_2,role_4`, chain `[2,1,4,3]`); path6
     no_catalyze 7/no_grow 5/role_scaffold_only 5; symbolic relabeling
     invariant; corrected scale law `max(L,5)`/`n>=max(L,5)`, 24/24 optimal,
     exact n6 BFS L4=5/L6=6, refutations L6n8/L8n9/L4n5; condensation
     organize old states `[0,1,2]` with raw permitted witness
     `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189 schedules
     use it, 189/189 optimal `k+r+1`, exact n6 BFS 2,3,4,5,6.
   - Scheduling disposition: the carried question at
     `notes/autonomous_organization/discoveries.md:34-36` is
     `dispositioned_boundary_schedule_dependence`, with
     `existential_local_formation=true`,
     `schedule_independent_organization=false`,
     `schedule_independence_claim_refuted=true`; the frozen prior file was
     not edited. The length-6 qualification above is now part of the
     disposition text, while the length-5 counts and dead-end witness are
     preserved.
   - Verification-method honesty preserved: A/B `all_reachable_goal_damage_
     recovery` is exact multi-source reverse BFS for all cases plus forward
     BFS on selected `example_gt1_witnesses` only (A `selected_example_forward_
     bfs_count=0` because 0 >1 cases; B count 5 up to `example_limit`;
     `exhaustive_forward_bfs_all_cases=false`) and separately on selected-
     witness final-state active sites; C is reverse-BFS exact for all 296
     cases plus exhaustive independent forward BFS for all 296 (258
     recoverable + 38 unrecoverable, 0 discrepancies,
     `forward_bfs_independent_check.passed=true`,
     `exhaustive_forward_bfs_all_cases=true`); selected/all-optimal C profiles
     use exact forward BFS per site (7 cases; 6 endpoints x 7 sites = 42 site
     cases). `cross_family.recovery_verification_method` states: "A/B all-
     reachable recovery: reverse BFS exact all cases plus forward BFS selected
     examples only; C: reverse BFS all cases plus exhaustive forward-BFS all
     cases. No exhaustive independent forward-BFS across all families is
     claimed."
   - Prior second-auditor corrections preserved: A and C are the two distinct
     tested mechanism candidates; B is the delayed-projection boundary;
     equal-cost controls, star obstruction, grid no-catalyze boundary,
     condensation raw-organize rule and corrected `max(L,5)` scale law.

## Evidence base (current artifacts observed in this fifth rework)

- `adaptive_topology_organization.py` sha256
  `bf7da4e00304134886ab3b9ad01f180eb35ddc80b55c148148b224af97c75a2e`
  (132904 bytes); family C, site-local node-colour encoding, selected/all-
  optimal/exhaustive recovery, seven-site per-goal comparison, endpoint-
  specific repair-action mappings, verification-method fields.
- `cross_family.py` sha256
  `86e3b91fb39b071da7ead126f5108f62a0834273c0ecf888d65eb9e512b4a1a7`
  (94554 bytes); 12 shared principles, 11 counterexamples, 7 tension entries,
  seven-site profiles, endpoint action mappings, length-6 scheduling fields,
  recovery verification-method fields and carried-question dispositions.
- `generational_organization.py` sha256
  `78cb81aa889706e279f55746fb5bb3f94c54c17aa829f7b8735a7864d87fbc4a`
  (67255 bytes); family A plus exact scheduling-dependence study including
  all-160 length-6 enumeration and endpoint breakdown.
- `resource_condensation.py` sha256
  `142d181bf83f396eef8dbeb520502243cbf3776046445cf49fb67976a3161c3d`
  (28492 bytes, unchanged); family B kept as cost-model delayed-projection
  boundary, with A/B recovery verification-method fields.
- `run_all.py` sha256
  `2995bea250b9f72f67c3fc9a699e761743bead6c89be824de3200d11f5ca6985`
  (31386 bytes); summaries for selected/all-optimal/seven-site recovery,
  scheduling length-6 enumeration, carried dispositions and recovery
  verification method.
- `AutonomousDialecticStage1.lean` sha256
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`
  (39410 bytes, unchanged); five theorems and witnesses as above.
- `visualize.py` sha256
  `d3f13287923a2dccf3c5677d0168ad15421e6874f4f312b966448c75121b2bcb`
  (121974 bytes); 3 accessible SVGs and metadata semantics.
- `data/raw.json` schema `autonomous_dialectic_stage1_v1`, 1279451 bytes,
  sha256 `152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`,
  895474 bytes, sha256
  `dcfb7d10c851b7d588d5990d02a21f1dbf4ff3caa9c4aabc3b8d7dde70198d84`.
  `results.data_files.raw.json` equals the current raw hash; summary records
  all five Lean theorem names, `shared_principles_count=12`,
  `counterexample_names` length 11, `tensions_keys` length 7, and the
  corrected recovery/scheduling fields.
- `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json`
  sha256 `58f5ba3fd5751fd1e97232b2da6429ccc80b8fcb821871a8491d556bfcf9bb44`
  (raw_sha256 equals current raw); SVGs:
  `generational_growth.svg` `e9b88460c11831bf45f07c48bd1368f44feb516058b3c72869429c3c16990cbc`,
  `family_comparison.svg` `c29aafb5f0f68007add462de2b7b376fe4c885ba8f2ebab8ad4e58fa662280c0`,
  `rule_scale_boundaries.svg` `edd05847d3a9f6c81baf28d485c56e399ba89b27b02212817ac47b17bd744b53`.
  Direct `visualize.py --check --json` observed `ok=true`,
  `checked_svg_count=3`, `errors=[]`, raw sha `152adab0...`, semantics sha
  `361c74f12b3c3fe8eb9bfe21b14e24eb1c2a964e614789acbe0c3f9ecf4e52a8`.
- Historical branch `orientation.md` sha256
  `30871b02e62ca6549213ab3885646b585fd16a030f1f122909b492d32ee75989`
  (archival only; superseded by replacement `orientation.md` sha256
  `b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`);
  `theorem_map.tsv` sha256
  `4cd6c805fbf18d01edb2f235e84aab02ac4e877876665d877241da66310553a4`
  (unchanged five rows).
- **Historical branch current gate files (archival only; superseded by replacement; verified in ninth-auditor remediation):** `verifier.py`
  sha256 `266d8840e249b070dcdaef3e162d2aef731ffdd42fb701b677c7bc0ea1b6a91d`
  (620872 bytes), `test_stage1_contract.py`
  `e4ba34103a5bbb1607c48d199bb231bac700fec6736036abf23b3fcd85658b0c`
  (119783 bytes), `check_stage1.py`
  `36706b4853481c40190673b57862b7bffa6ae41db4644081871245103d2eb818`
  (25341 bytes). `manifest.json` is regenerated over all 30 required Stage-1
  artifacts with `claim_count=11`, current `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
  theorem names and verifier tamper floor `{"total":1252,"categories":16}`;
  its file sha256 is recorded in the final acceptance report (not embedded
  here because embedding it would change this hashed report). Prior
  fourth-rework gates are superseded historical lineage only.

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
- **Scheduling dependence boundary (preserved with fifth-rework length-6
  qualification; see below):** existential formation on path/cycle/grid does
  not imply schedule-independent organization; only 10/80 path6 length-5
  disruption-free words reach the goal, and the exact length-6 enumeration
  shows all 160 enabled disruption-free six-event path6 words are terminal
  without any enabled non-disruption action, 125 fail the goal, 35 reach it,
  and only 5 all-scaffold dead-end words are a subset.

## Family B — resource condensation (cost-model boundary / delayed projection)

`resource_condensation.py` (unchanged) has values vacant0, raw1, double2,
catalyst3, role4; `gather` 0->2 (>=2 raw neighbors), `condense` 2->3 (>=2 raw
neighbors), `grow_catalyst` 0/1/2->3 (adjacent catalyst), `organize` 0/1/2->4
(adjacent catalyst or role; **raw 1 permitted**,
`organize_allowed_old_states=[0,1,2]`), `disrupt` ->0. The exact condensation
measurements are preserved, but `cross_family.py` classifies family B as
`cost_model_boundary_delayed_projection`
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
- **Scale:** path-chain schedule `bond_01,activate_01,...,bond_{n-2,n-1},
  activate_{n-2,n-1}` for n=4,5,6,7 has event counts 6,8,10,12 = `2(n-1)`,
  all 4/4 schedules optimal. Exact BFS confirms n=4 min 6 (155 states explored
  within the 1024-state space) and n=5 min 8 (2048 states explored). Lower
  bound: n-1 new node-activity sites plus n-1 new edge-register sites, each
  requiring a distinct one-site write, so `>=2(n-1)` events; now formalized
  site-indexedly in Lean.
- **Selected-witness damage recovery (preserved fifth-rework interpretation):**
  selected optimal path-witness endpoint `[1,1,1,1,1,0,0,1,0,1]` has 7 active
  structure sites (nodes 0-3; active edges 01,12,23): 3 cost-1 repairs
  (`disrupt_node_1` -> `activate_01`, `disrupt_node_2` -> `activate_12`,
  `disrupt_node_3` -> `activate_23`), 3 cost-3 repairs (`disrupt_edge_01` ->
  `disrupt_node_1,bond_01,activate_01`; `disrupt_edge_12` ->
  `disrupt_node_2,bond_02,activate_02`; `disrupt_edge_23` ->
  `disrupt_node_3,bond_03,activate_03`), 1 irrecoverable (`disrupt_node_0` ->
  `[0,1,1,1,1,0,0,1,0,1]`). It is **not one-step**. The selected-witness
  profile is one of the 16 seven-site profiles; exhaustive per-goal profiles
  can be strictly worse than it (10/16) — see the seven-site comparison below.
  No not-harsher claim is made.
- **All optimal endpoints (CORRECTED fifth rework):** 6 distinct optimal
  endpoint states from 142 optimal words (word counts 1,6,15,15,15,90); every
  endpoint has the same 3/3/1 count profile (`profile_deviations=0`),
  selected endpoint index 0, **but the 6 endpoints have 6 distinct repair-
  action mappings** (`all_endpoints_share_identical_repair_actions=false`,
  `distinct_repair_action_mapping_count=6`); per-endpoint records hold the
  active edge set, full sorted profile/cost histogram, and explicit repair
  actions. Full detail in the "All six optimal endpoints" subsection below.
- **All-reachable recovery boundary for C:** 1024 reachable states (full
  1024), 38 reachable goal states (full 38; edge-count distribution
  `{3:16,4:15,5:6,6:1}`), 296 damage cases: `{cost0:84, cost1:96, cost2:18,
  cost3:60, unrecoverable:38}`. All 38 unrecoverable are `disrupt_node_0`;
  max recoverable cost 3; `all_recover_in_1=false`; examples as in the
  fourth-auditor correction. Reverse BFS all 296 cases plus exhaustive forward
  BFS all 296 cases (258 recoverable + 38 unrecoverable), 0 discrepancies.
- **Seven-site per-goal comparison (NEW fifth-rework correction):** all 16
  reachable seven-site goals are enumerated with the documented sorted-cost
  ordering; selected `[1,1,1,3,3,3,unrecoverable]`, 10 strictly worse, 6
  equal, 0 better, worst `[1,2,2,3,3,3,unrecoverable]` at `{03,13,23}`. Full
  table below. The 38-goal set is distinct: 22 extra-edge goals and 84 cost-0
  cases; 0 cost-0 cases among the 16 tree goals.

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

### All six optimal endpoints (142 optimal words): same counts, distinct actions

All six distinct optimal endpoint states have active structure sites = 7
(4 active nodes + 3 active edges), sorted profile
`[1,1,1,3,3,3,unrecoverable]`, cost histogram `{1:3,3:3,unrecoverable:1}`,
profile signature `cost1=3,cost3=3,unrecoverable=1`, and `node_0`
irrecoverable in all six.

| idx | active edges | endpoint state | optimal words | repair actions by damage event (nodes 1-3; edges; node0 null) |
|---:|---|---|---:|---|
| 0 | {01,12,23} | `[1,1,1,1,1,0,0,1,0,1]` | 1 | n1:`activate_01`; n2:`activate_12`; n3:`activate_23`; e01:`disrupt_node_1,bond_01,activate_01`; e12:`disrupt_node_2,bond_02,activate_02`; e23:`disrupt_node_3,bond_03,activate_03` |
| 1 | {01,12,13} | `[1,1,1,1,1,0,0,1,1,0]` | 6 | n1:`activate_01`; n2:`activate_12`; n3:`activate_13`; e01:`disrupt_node_1,bond_01,activate_01`; e12:`disrupt_node_2,bond_02,activate_02`; e13:`disrupt_node_3,bond_03,activate_03` |
| 2 | {01,03,12} | `[1,1,1,1,1,0,1,1,0,0]` | 15 | n1:`activate_01`; n2:`activate_12`; n3:`activate_03`; e01:`disrupt_node_1,bond_01,activate_01`; e03:`disrupt_node_3,bond_03,activate_03`; e12:`disrupt_node_2,bond_02,activate_02` |
| 3 | {01,02,23} | `[1,1,1,1,1,1,0,0,0,1]` | 15 | n1:`activate_01`; n2:`activate_02`; n3:`activate_23`; e01:`disrupt_node_1,bond_01,activate_01`; e02:`disrupt_node_2,bond_02,activate_02`; e23:`disrupt_node_3,bond_03,activate_03` |
| 4 | {01,02,13} | `[1,1,1,1,1,1,0,0,1,0]` | 15 | n1:`activate_01`; n2:`activate_02`; n3:`activate_13`; e01:`disrupt_node_1,bond_01,activate_01`; e02:`disrupt_node_2,bond_02,activate_02`; e13:`disrupt_node_3,bond_03,activate_03` |
| 5 | {01,02,03} | `[1,1,1,1,1,1,1,0,0,0]` | 90 | n1:`activate_01`; n2:`activate_02`; n3:`activate_03`; e01:`disrupt_node_1,bond_01,activate_01`; e02:`disrupt_node_2,bond_02,activate_02`; e03:`disrupt_node_3,bond_03,activate_03` |

Total optimal words 142. `distinct_repair_action_mapping_count=6`
(`all_endpoints_share_identical_repair_actions=false`;
`repair_actions_depend_on_active_edge_topology=true`). Endpoint-specific
evidence: for active edges `{01,02,03}`, `disrupt_node_2` -> damaged
`[1,1,0,1,1,1,1,0,0,0]`, min repair 1 via `activate_02`; after disruption
`activate_02` is enabled and `activate_12` is disabled because `e12` is off
(`enabled_activate_events_after_disruption=[activate_01, activate_02,
activate_03]`). For selected path edges `{01,12,23}`, `disrupt_node_2` ->
`[1,1,0,1,1,0,0,1,0,1]`, min repair 1 via `activate_12`
(`enabled_activate_events_after_disruption=[activate_01, activate_12]`).
Do not generalize selected-witness repair actions to other optimal endpoints.

### Seven-site per-goal comparison (all 16 reachable tree goals)

Definition: enumerate all reachable goal states with exactly 7 active
structure sites (4 active node sites + 3 active edge registers, i.e. connected
spanning trees of K4); for each active site apply its local disruption and
compute the exact minimum local events to any goal-predicate state; record each
goal's sorted recovery profile. Ordering: finite recovery costs sorted
ascending, `unrecoverable` last; comparison componentwise by rank with any
finite cost < unrecoverable (P strictly worse than S iff every P_i >= S_i and
P != S; strictly better iff every P_i <= S_i and P != S; equal iff P == S;
otherwise incomparable). The active-site index order does not produce the
auditor examples; the sorted ordering does (selected index-order
`['unrecoverable',1,1,1,3,3,3]`; `{03,13,23}` index-order
`['unrecoverable',2,2,1,3,3,3]`).

| # | active edges | goal state | sorted recovery profile | vs selected |
|---:|---|---|---|---|
| 1 | {03,13,23} | `[1,1,1,1,0,0,1,0,1,1]` | `[1,2,2,3,3,3,unrecoverable]` | strictly worse |
| 2 | {03,12,23} | `[1,1,1,1,0,0,1,1,0,1]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 3 | {03,12,13} | `[1,1,1,1,0,0,1,1,1,0]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 4 | {02,13,23} | `[1,1,1,1,0,1,0,0,1,1]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 5 | {02,12,23} | `[1,1,1,1,0,1,0,1,0,1]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 6 | {02,12,13} | `[1,1,1,1,0,1,0,1,1,0]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 7 | {02,03,13} | `[1,1,1,1,0,1,1,0,1,0]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 8 | {02,03,12} | `[1,1,1,1,0,1,1,1,0,0]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 9 | {01,13,23} | `[1,1,1,1,1,0,0,0,1,1]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 10 | {01,03,23} | `[1,1,1,1,1,0,1,0,0,1]` | `[1,1,2,3,3,3,unrecoverable]` | strictly worse |
| 11 | {01,12,23} | `[1,1,1,1,1,0,0,1,0,1]` | `[1,1,1,3,3,3,unrecoverable]` | equal (selected witness) |
| 12 | {01,12,13} | `[1,1,1,1,1,0,0,1,1,0]` | `[1,1,1,3,3,3,unrecoverable]` | equal |
| 13 | {01,03,12} | `[1,1,1,1,1,0,1,1,0,0]` | `[1,1,1,3,3,3,unrecoverable]` | equal |
| 14 | {01,02,23} | `[1,1,1,1,1,1,0,0,0,1]` | `[1,1,1,3,3,3,unrecoverable]` | equal |
| 15 | {01,02,13} | `[1,1,1,1,1,1,0,0,1,0]` | `[1,1,1,3,3,3,unrecoverable]` | equal |
| 16 | {01,02,03} | `[1,1,1,1,1,1,1,0,0,0]` | `[1,1,1,3,3,3,unrecoverable]` | equal |

Counts: strictly worse 10 (9 rows with `[1,1,2,3,3,3,unrecoverable]` plus row
1 with `[1,2,2,3,3,3,unrecoverable]`), equal 6, better 0, incomparable 0.
Sorted-profile histogram: `{"1,1,1,3,3,3,unrecoverable":6,
"1,1,2,3,3,3,unrecoverable":9, "1,2,2,3,3,3,unrecoverable":1}`.
Seven-site damage cases: 112 with histogram `{1:37, 2:11, 3:48,
unrecoverable:16}`; zero cost-0 cases; all 16 contain one unrecoverable
node-0 disruption. **All-reachable 38-goal scope distinction:** the 16
seven-site goals are a strict subset of the 38 reachable goal states; the
other 22 goals have 4, 5 or 6 active edges (edge-count distribution
`{3:16,4:15,5:6,6:1}`) and 184 damage cases with histogram `{0:84,1:59,2:7,
3:12,unrecoverable:22}`. All 84 cost-0 cases are in the extra-edge goals;
there are 0 cost-0 cases among the 16 tree goals. Total all-reachable
histogram remains `{0:84,1:96,2:18,3:60,unrecoverable:38}` over 296 cases.
**Conclusion:** exhaustive per-goal profiles CAN be strictly worse than the
selected witness; the earlier not-harsher claim is false and no not-harsher
claim is made.

**Qualification of sustained-organization synthesis (honest A/B/C
distinction).** Recovery/persistence is rule-dependent and material to the
synthesis. A all-reachable cases recover within one event on its finite
graphs/predicates (star vacuous); B has >1-event cases (path6 53/560, max 3)
but no irrecoverable cases and its selected witness is all cost 1; C has 38
irrecoverable node-0 disruptions, 60 cost-3 bridge-edge repairs, only 96/296
cost-1 cases; its selected witness and all 6 optimal endpoints have 3 cost-1/
3 cost-3/1 irrecoverable counts, but their repair actions differ by endpoint
topology, and exhaustive seven-site per-goal profiles are strictly worse than
the selected witness in 10 of 16 goals. Recovery is to any goal-predicate
state, not exact restoration (the cost-3 witness reaches a different connected
spanning goal). No universal repair claim is made.

## Scheduling dependence boundary (generational, fifth-rework qualification)

`generational_organization.scheduling_dependence_study()` enumerates fully
enabled disruption-free length-5 words from each topology's intact initial
state (only `nucleate/grow/role/catalyze`; no disruptions), and **exhaustively
enumerates all enabled disruption-free length-6 path6 words**, recording
terminal-without-disruption status, goal/failing counts, endpoint breakdown
and the subset of all-scaffold dead-end words.

| topology | total enabled disruption-free length-5 words | goal words | failing words | distinct goal endpoints |
|---|---:|---:|---:|---:|
| path6 | 80 | 10 | 70 | 4 |
| cycle6 | 256 | 26 | 230 | 9 |
| star6 | 1920 | 0 | 1920 | 0 |
| grid2x3 | 1040 | 172 | 868 | 11 |

Path6 length-6 exact enumeration:

| quantity | value |
|---|---:|
| total enabled disruption-free length-6 words | 160 |
| terminal without any enabled non-disruption action | 160 |
| nonterminal without disruption | 0 |
| goal-failing | 125 |
| goal-reaching | 35 |
| distinct endpoints (5 words each) | 32 |
| distinct goal endpoints | 7 |
| words ending entirely in scaffolds (subset) | 5 |

Structure histogram over the 160 words: `scaffold=6,role=0,raw=0,vacant=0:5`;
`scaffold=5,role=1:25`; `scaffold=4,role=2:50`; `scaffold=3,role=3:50`;
`scaffold=2,role=4:25`; `scaffold=1,role=5:5`. Every endpoint has exactly 5
words. The five all-scaffold dead-end words are only a subset of the 125
goal-failing / 160 terminal words; `dead_end_subset_qualification` records
this explicitly.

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
  There are 5 same-length all-scaffold dead-end words (late permutations of
  `grow_0,grow_2,grow_3,grow_4,grow_5` after `nucleate_1`); they are a
  subset, not the complete set of terminal or goal-failing six-event words.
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
  under revised agenda") as a boundary/refuted schedule-independent claim,
  now with the exact length-6 enumeration qualification. Future work should
  redirect to schedule-dependence quantification (what fraction/conditions of
  schedules organize, and what makes organization robust) rather than treating
  an existential witness as schedule-independent. The frozen prior file
  `notes/autonomous_organization/discoveries.md` was not edited.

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

`cross_family.py` now records the corrected interpretations in
`prior_interpretation_refuted`/`refuted_prior_interpretations`:
`exhaustive_recovery_not_harsher_claim_refuted=true`,
`exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness=true`
(10/16 strictly worse, 6 equal, 0 better; worst
`[1,2,2,3,3,3,unrecoverable]` at `{03,13,23}`),
`all_six_optimal_endpoints_share_identical_repair_actions=false`,
`repair_actions_generalizable_from_selected_witness=false` (6 distinct
action mappings; `{01,02,03}` node-2 repair `activate_02`, `activate_12`
disabled; selected `{01,12,23}` uses `activate_12`), and the length-6
scheduling qualification (160/160 terminal, 125 goal-failing, 35
goal-reaching, 32 endpoints x 5 words, 7 goal endpoints, 5 all-scaffold
subset).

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
endpoint 3/3/1; all 6 optimal endpoints same 3/3/1 counts but 6 distinct
repair-action mappings; exhaustive C 38 goals/296 cases with 38 irrecoverable
node-0 and 60 cost-3; seven-site per-goal comparison 10/16 strictly worse;
A <=1 on nonvacuous; B path6 53 >1 max 3), the schedule-dependence boundary
(path6 10/80 goal words; exact length-6 enumeration 160/160 terminal, 125
failing, 35 reaching, 5 all-scaffold subset; existence vs schedule
independence), cross-topology boundaries, scale/lower bounds, representation
equivalence (22,528 pairs, 0 discrepancies, max 1 node colour changed;
separate edge registers not intrinsically necessary), and rule
boundaries/counterexamples. `recovery_verification_method` records A/B
reverse-BFS all cases plus selected forward-BFS only (A 0, B 5;
`exhaustive_forward_bfs_all_cases=false`) and C reverse-BFS all cases plus
exhaustive forward-BFS all 296 (258+38;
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
unchanged) compiles rc0 in a read-only temp-copy probe (observed in prior
rework; source unchanged), has no forbidden tokens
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

## Verification status (fifth rework; final gates all PASS)

Observed read-only in this fifth-rework documentation step (current code/data,
no edits to code/data/Lean/visualizer/verifier/tests/checker):
- `selected_witness_damage_recovery(4)` recomputed (0.27s): equals `raw`; 7
  active structure sites; histogram `{'1':3,'3':3,'unrecoverable':1}`; sorted
  profile `[1,1,1,3,3,3,unrecoverable]`; `all_reachable_seven_site_goal_comparison`
  records 10 strictly worse / 6 equal / 0 better; refuted prior
  interpretations as above.
- `all_optimal_goal_endpoints_recovery(4)` recomputed (8.57s): equals `raw`;
  6 endpoints, 142 optimal words (1,6,15,15,15,90), profile histogram
  `{'cost1=3,cost3=3,unrecoverable=1': 6}`, deviations 0, selected index 0,
  `distinct_repair_action_mapping_count=6`,
  `all_endpoints_share_identical_repair_actions=false`; endpoint `{01,02,03}`
  node-2 repair `activate_02` with `activate_12` disabled.
- `all_reachable_goal_damage_recovery(4)` recomputed (0.26s): equals `raw`;
  1024 states, 38 goals, 296 cases, histogram `{0:84,1:96,2:18,3:60,
  unrecoverable:38}`, all 38 unrecoverable node-0; seven-site section 16
  goals/112 cases `{1:37,2:11,3:48,unrecoverable:16}`, 0 cost-0; 22 extra-edge
  goals/184 cases `{0:84,1:59,2:7,3:12,unrecoverable:22}`, 84 cost-0;
  verification_method exhaustive forward BFS true, 258 recoverable + 38
  unrecoverable checked; forward check passed with 0 discrepancies.
- `generational_organization.scheduling_dependence_study()` recomputed
  (0.05s): equals `raw`; per-topology length-5 goal/total path 10/80, cycle
  26/256, star 0/1920, grid2x3 172/1040; exact length-6 path6 enumeration
  160 total, 160 terminal without disruption, 0 nonterminal, 125 goal-failing,
  35 goal-reaching, 32 endpoints x 5 words, 7 goal endpoints, 5 all-scaffold
  dead ends (subset), structure histogram as above; `existential_local_formation
  =true`, `schedule_independent_organization=false`; carried disposition
  status `dispositioned_boundary_schedule_dependence`.
- `cross_family.build_study()` recomputed (12.34s): equals `raw`; 12 shared
  principles, 11 counterexamples, 7 tensions; corrected
  `prior_interpretation_refuted`/`refuted_prior_interpretations`,
  `recovery_verification_method` statement and family A/B/C flags as above;
  carried disposition present.
- `visualize.py --check --json`: rc0, `ok=true`, `checked_svg_count=3`,
  `errors=[]`, raw sha `152adab0...`, semantics sha `361c74f1...`, metadata
  sha `58f5ba3f...`, SVG hashes as in Evidence base.
- Lean source unchanged (`9764ee33...`); read-only compile + `#print axioms`
  probe observed rc0 in prior rework: `first_writer_necessity` on `[propext,
  Quot.sound]`; other four on `[propext, Classical.choice, Quot.sound]`;
  forbidden tokens `[]`. Final fifth-rework re-run PASS rc0 (Lean compile and
  axiom probe), all five theorems and witnesses on allowed axioms only.
- `results.data_files.raw.json` equals current raw sha; summary records all
  five Lean theorem names, shared count 12, counterexample count 11, tensions
  count 7.
- **Ninth-auditor remediation preservation state (current, strict):**
  `check_stage1.py` allows new/changed paths only under the AO Dialectic
  Stage-1 prefixes (`experiments/autonomous_organization/dialectic/`,
  `notes/autonomous_organization/dialectic/`) and the exact mandatory
  discovery note `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`;
  every other tracked or `.pi` path is rejected. Baseline `5277dc49` frozen
  prior trees/root claims remain byte-identical. The successor allowlist
  entries/comments from `017728eb` are removed/reverted; `_path_allowed` is
  true only for the AO Dialectic prefixes and exact discovery note and false
  for prior tracked paths (`AGENTS.md`, `DIRECTION.md`,
  `manuscript_necessary_fabric.md`,
  `experiments/autonomous_organization/autonomy_core.py`,
  `.pi/dialectic/state.json`,
  `.pi/dialectic/runs/other/discoveries/stage-1.md`) as well as for
  `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
  `manuscript_spontaneous_organization.md`,
  `notes/spontaneous_organization/...` and
  `experiments/spontaneous_organization/...`. Actual `_preservation_errors`
  over baseline `5277dc49` diff/status returned `[]`. `017728eb`
  allowlist/notes work and `404df630` manifest/note sync are removed /
  superseded by this orientation-compliant remediation; no operator
  acceptance is claimed.

**Ninth-auditor remediation final gates (all PASS; observed by
orientation-compliant session `d72eb1e1`):**
`verifier.py --json` rc0 status PASS, 30 checks, 0 errors, 1252 tamper probes
across 16 categories, 0 tamper failures (categories include
`auditor_rework`..`auditor_rework5`, `adaptive_topology`,
`recovery_boundary`, `condensation_projection`, `cross_family`, `results`,
`results_hash`, `lean_theorems` and the rule/topology categories);
`pytest -q test_stage1_contract.py` 11 passed in 425.73s; `visualize.py
--check --json` rc0 `ok=true`, `checked_svg_count=3`, `errors=[]`;
`check_stage1.py --json` overall PASS `errors=[]` from repository root AND
`/tmp` (Lean compile rc0, axiom probe rc0, all five theorems and witnesses on
allowed axioms only; preservation baseline `5277dc49` frozen prior
 tracked/root claims byte-identical, only AO dialectic prefixes + exact
discovery note allowed); `manifest.json` regenerated over 30 required Stage-1
artifacts, exact sha256 per file, `claim_count=11`, current `claim_sha256`
`9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
Lean theorem names, tamper floor `{"total":1252,"categories":16}`. The
fifth-rework final-gates output attributed to the noncompliant `404df630` is
superseded and not relied upon.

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
node-0 disruptions and 60 cost-3 cases out of 296; selected/all-optimal 3/3/1
counts; 6 distinct endpoint action mappings; 16 seven-site per-goal profiles
with 10 strictly worse than the selected witness). The results establish
existential local formation under some legal schedules, not schedule-
independent organization; path6 has only 10/80 length-5 goal words and exact
length-6 enumeration gives 160/160 terminal without disruption, 125
goal-failing, 35 goal-reaching, and only 5 all-scaffold dead ends as a subset.
Open: general arbitrary-rule/stochastic/continuous/infinite-state/asymptotic
organization theory; schedule-dependence quantification and conditions for
schedule-robust organization; per-goal/endpoint recovery heterogeneity beyond
the declared finite worlds; universal scaffold/catalyst/topology necessity;
intrinsic/representation-invariant necessity of distinct edge registers
(refuted for this encoding; general characterization open); universal repair
rates (false for studied B/C cases and A star vacuous; C selected/all-optimal
3/3/1 and exhaustive 38 irrecoverable node-0/60 cost-3; 10/16 seven-site goals
strictly worse); observer-relative discovery; shared universal fabric-response
laws; and all physical/quantum/gravity lifts (requiring explicit additional
axioms). Counts of checks, probes, schedules, theorems and tests are validation
scaffolding, not conceptual progress measures.

## Historical branch changed files and final sync status (archival only; superseded by replacement)

- **Changed by this fifth-rework documentation step:** the permitted Stage-1
  notes `notes/autonomous_organization/dialectic/stage1/{report.md,STATUS.md,
  ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,discoveries.md}`
  and `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  `orientation.md` (rewritten fifth-rework pre-work record with five points)
  and `theorem_map.tsv` (five unchanged Lean rows) were retained unchanged.
- **Changed earlier in this fifth-rework implementation step (not by this
  notes worker):** `adaptive_topology_organization.py`,
  `generational_organization.py`, `cross_family.py`, `run_all.py`,
  `visualize.py`, `data/raw.json`, `data/results.json`, and the four
  visualization files (metadata + 3 SVGs) under
  `notes/autonomous_organization/dialectic/stage1/visualizations/`.
  `resource_condensation.py` and `AutonomousDialecticStage1.lean` are
  unchanged (`142d181b...`, `9764ee33...`).
- **Historical branch ninth-auditor remediation (archival only; superseded by replacement session
  `d72eb1e1`):** removed/superseded the retained `017728eb` checker
  allowlist/notes wording and `404df630` manifest/note sync. Reverted
  `check_stage1.py` to strict baseline preservation (only AO Dialectic
  Stage-1 prefixes and the exact discovery note; prior/root files
  byte-identical). Rewrote/refreshed `orientation.md`, `ORIENTATION_EVIDENCE.md`,
  `report.md`, `STATUS.md`, `evidence_record.md`, `dispositions.md`,
  `discoveries.md`, `ASSUMPTIONS.md`, `claims.tsv`, and the discovery note
  (741 words preserved); regenerated `manifest.json`. No Stage-1 code, data,
  Lean, visualizations, verifier, tests or prior files were edited by this
  remediation.
- **Final-gates sync — COMPLETED by ninth-auditor remediation, all PASS.**
  Orientation-compliant session `d72eb1e1` regenerated `manifest.json` over
  all 30 required Stage-1 artifacts (exact sha256, `claim_count=11`, current
  `claim_sha256` `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`,
  five Lean theorem names, verifier tamper floor
  `{"total":1252,"categories":16}`) and synced permitted Stage-1
  notes/discovery to final counts. Verification results: `verifier.py --json`
  PASS rc0, 30 checks, 0 errors, 1252 tamper probes/16 categories, 0 failures;
  `pytest -q test_stage1_contract.py` 11 passed in 425.73s; `visualize.py
  --check --json` ok=true/3 SVGs/errors=[]; `check_stage1.py --json` overall
  PASS `errors=[]` from repository root AND `/tmp` (Lean compile rc0, axiom
  probe rc0 all five theorems allowed axioms only, preservation baseline
  `5277dc49` frozen prior trees/root claims byte-identical with only AO
  dialectic prefixes + exact discovery note allowed). Historical
  fourth-rework gates (27 checks/1080 probes/15 categories/10 passed) remain
  lineage only and are not fifth-rework results; the `404df630` final-gates
  output is superseded and not relied upon. The remediation wrote only the
  listed notes, discovery note, `check_stage1.py` and `manifest.json`; no
  code, data, Lean, visualizations, verifier, tests or prior files were
  edited.
