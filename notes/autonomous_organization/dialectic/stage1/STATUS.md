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

# Stage 1 Status — Autonomous Organization Dialectic (fifth auditor rework)

## Replacement final validation (authoritative, 2026-12-31)

This replacement Stage 1 reissues the historical fifth-auditor-rework
scientific record after the mandatory four-document reads (21:09:08Z–21:09:22Z),
replacement `orientation.md` write (21:09:25Z–21:09:49.199Z), first
historical-branch inspection (21:09:50Z), and retained-artifact copy
(21:11:53Z). Fresh orientation-compliant research-worker session
`bc83af7e-6450-42a5-80a9-e9243bbc0976` (session log id
`01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 21:08:58.670Z) is the sole
author/contributor of submitted replacement files; the main thread performed
only git coordination; historical branch session contributions are
non-relied-upon and superseded; no retained noncompliant contributor; historical
orientation exceptions exist only in the archived branch and are not
retroactively cured. See `REPLACEMENT_PROVENANCE.md` and
`ORIENTATION_EVIDENCE.md`.

Authoritative replacement values: `manifest.json` covers the same 30 required
Stage-1 files as the historical branch checker/manifest list, refreshed with
current hashes; `claim_count=11`; current `claim_sha256`
`9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`; five
Lean theorem names in order (`first_writer_necessity`,
`autonomous_accumulation_lower_bound`,
`combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`,
`adaptive_topology_spanning_lower_bound`); verifier tamper floor
`{"total":1252,"categories":16}`; replacement `orientation.md` sha256
`b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`. The
manifest file sha256 is recorded in `REPLACEMENT_PROVENANCE.md` and the final
acceptance report.

Replacement final gates (this session; standalone observations plus final
checker verification after manifest refresh):

- `python3 experiments/autonomous_organization/dialectic/stage1/verifier.py --json`
  from repository root: rc0, status PASS, 30 checks, 0 errors, 1252 tamper
  probes across 16 categories, 0 tamper failures (21:13:35Z–21:17:18Z).
- `python3 -m pytest -q experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`
  from repository root: 11 passed in 422.68s (0:07:02), rc0
  (21:17:23Z–21:24:26Z).
- `python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`:
  rc0, `ok=true`, `checked_svg_count=3`, `errors=[]`, raw sha
  `152adab0...`, metadata sha `58f5ba3f...`, semantics sha `361c74f1...`
  (21:24:33Z).
- `python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py --json`
  from repository root AND cwd `/tmp`: overall PASS, `errors=[]`, all eight
  checker gates pass; `details.verifier` PASS (30 checks, 0 errors, 1252
  probes, 16 categories, 0 failures); pytest rc0/11 passed; visualizations
  ok=true/3 SVGs; Lean compile rc0, axiom probe rc0, all five theorems and
  witnesses on allowed axioms only (`first_writer_necessity`: `[propext,
  Quot.sound]`; the other four: `[propext, Classical.choice, Quot.sound]`;
  forbidden tokens `[]`); strict preservation baseline `5277dc49` verified
  with only AO dialectic prefixes
  (`experiments/autonomous_organization/dialectic/`,
  `notes/autonomous_organization/dialectic/`) and exact discovery note
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
  allowed (no successor paths).

## Historical branch status text (archival only; superseded by replacement)

Run `d-20261231T092855-86b69918`, stage 1. Rework after the independent
auditor's fifth disapproval of commit `e8982037` (verdict `disapproved`,
`at=2026-12-31T15:59:54.828Z`, auditId
`7b75fa8e-5356-4a16-9526-10372bd5f935`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`; provider `openai-codex/gpt-6.3-astra`). The auditor
reproduced both data files byte-for-byte, verified the Lean proofs and
independent verifier, and confirmed baseline preservation, but found three
interpretation errors; all three are addressed in the current fifth-rework
code/data and notes. Earlier orientation records and audit history are
preserved. Ninth-auditor remediation session `d72eb1e1` (orientation-compliant:
all four mandatory AO documents read in full 2026-12-31T20:18:03Z before any
prior note) refreshed `orientation.md` to preserve the fifth-rework pre-work
record and add the ninth-auditor remediation orientation/disposition, removed
all retained noncompliant support work, and regenerated `manifest.json` over
all 30 required Stage-1 artifacts. The previously retained `017728eb`
checker successor allowlist/notes wording and `404df630` manifest/note sync are
removed/superseded; no operator acceptance is claimed. The adaptive scale
schedule `{n-2,n-1}` and condensed 741-word discovery note are preserved.
Strict preservation: `check_stage1.py` allows new/changed paths only under the
AO Dialectic Stage-1 prefixes (`experiments/autonomous_organization/dialectic/`,
`notes/autonomous_organization/dialectic/`) and the exact mandatory discovery
note `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`;
baseline `5277dc49` frozen prior trees/root claims remain byte-identical and
any other prior tracked or `.pi` change is rejected. All fifth-rework
scientific counts/claims below are unchanged.

## Fifth-auditor blockers and current corrected state

1. **Adaptive recovery overstated in the opposite direction —
   CORRECTED/REFUTED.** The prior fourth-rework text at `report.md:540-541`
   claimed exhaustive recovery is not harsher than the selected witness at the
   per-goal profile level; that claim is deleted and explicitly refuted, and no
   not-harsher claim is made in any notes or discovery note. Current
   `adaptive_topology_organization.py` / `data/raw.json`:
   - Exact enumeration of all **16 reachable seven-site goals** (4 node sites +
     3 tree edges) with **sorted-cost ordering** (finite costs ascending,
     `unrecoverable` last): selected witness profile
     `[1,1,1,3,3,3,unrecoverable]` (goal `[1,1,1,1,1,0,0,1,0,1]`, edges
     `{01,12,23}`); **10 of 16 strictly worse**, **6 equal**, **0 better**,
     0 incomparable; **worst profile `[1,2,2,3,3,3,unrecoverable]`** at active
     edges `{03,13,23}` (goal `[1,1,1,1,0,0,1,0,1,1]`, `worst_profile_goal_count
     =1`). Sorted-profile histogram: `{1,1,1,3,3,3,unrecoverable:6;
     1,1,2,3,3,3,unrecoverable:9; 1,2,2,3,3,3,unrecoverable:1}`. The 16
     seven-site goals give 112 damage cases `{1:37, 2:11, 3:48,
     unrecoverable:16}`, 0 cost-0 cases, one unrecoverable node-0 disruption in
     every goal.
   - **38-goal set distinct:** 16 seven-site goals are a strict subset of 38
     reachable goal states (edge-count distribution `{3:16,4:15,5:6,6:1}`);
     the other **22 extra-edge goals** account for 184 cases `{0:84,1:59,2:7,
     3:12,unrecoverable:22}`. All **84 cost-0 cases** are among extra-edge
     goals and **0 cost-0 cases** occur among the 16 tree goals.
   - Exhaustive all-reachable recovery preserves the **296 cases** over 38
     goals and histogram `{cost0:84, cost1:96, cost2:18, cost3:60,
     unrecoverable:38}`; all 38 unrecoverable are `disrupt_node_0`; max
     recoverable cost 3; `all_recover_in_1=false`. Selected 7-site **3/3/1**
     profile (3 cost-1, 3 cost-3, 1 irrecoverable) preserved.
   - **Exhaustive per-goal profiles CAN be strictly worse than the selected
     witness** (10/16, e.g. `{03,13,23}` -> `[1,2,2,3,3,3,unrecoverable]` vs
     selected `[1,1,1,3,3,3,unrecoverable]`); no not-harsher claim.
2. **Identical recovery counts do not imply identical repair actions —
   CORRECTED.** The prior `cross_family.py:1053-1056` text generalized the
   selected path's repair actions to all optimal endpoints; that
   generalization is removed/refuted. `all_optimal_goal_endpoints_recovery(4)`:
   **6 distinct optimal endpoint states from 142 optimal words** (counts
   1,6,15,15,15,90), all sharing the **3/3/1 count profile**
   (`profile_deviations=0`, `profile_histogram={"cost1=3,cost3=3,
   unrecoverable=1":6}`), **but the 6 endpoints have 6 distinct repair-action
   mappings** (`all_endpoints_share_identical_repair_actions=false`,
   `repair_actions_depend_on_active_edge_topology=true`,
   `distinct_repair_action_mapping_count=6`). Endpoint active edge sets:
   `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
   `{01,02,03}`. For `{01,02,03}`, `disrupt_node_2` repairs via
   **`activate_02`** while **`activate_12` is disabled** (`e12` off); selected
   path `{01,12,23}` uses **`activate_12`**. Per-endpoint records hold active
   edge set, full sorted profile/cost histogram, `repair_actions_by_damage_
   event`, `explicit_repair_actions` and `node2_disruption_repair_evidence`.
   Do not generalize selected-witness actions.
3. **Dead-end counts need qualification — CORRECTED.** The prior fourth-rework
   `report.md:636` reported five same-length dead-end words without
   qualification. Exact path6 length-6 enumeration: **160 total enabled
   disruption-free words**; **all 160 terminal without any enabled
   non-disruption action** (nonterminal 0); **125 goal-failing**; **35
   goal-reaching**; **32 endpoints x 5 words**; **7 goal endpoints**; **only 5
   end entirely in scaffolds** (subset of the 125 failing / 160 terminal).
   Structure histogram: `scaffold=6,role=0:5`; `5/1:25`; `4/2:50`; `3/3:50`;
   `2/4:25`; `1/5:5`. Prior length-5 counts preserved: path6 **80 total / 10
   goal / 70 fail**; cycle6 **26/256**; star6 **0/1920**; grid2x3 **172/1040**.
   Legal six-event dead-end witness
   `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`,
   `enabled_non_disruption_actions=[]`, `enabled_all_actions=
   [disrupt_0..disrupt_5]`, remains valid; its 5 all-scaffold words are the
   qualified subset.

## Prior third/fourth-rework corrections preserved

- **Condensation Lean semantics non-vacuous.** `AutonomousDialecticStage1.lean`
  unchanged sha256 `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`:
  concrete `CondRuleTag`/`condRule`/`CondAdmissible`,
  `constantCatEvent_not_admissible`, `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`,
  `condensation_priming_lower_bound` (initial `{VAC,RAW}`, admissible word
  events, `k>=1` final structures -> `k+1<=length`), witnesses
  `cond_rule_examples`, `cond_run_witness` (`[RAW,VAC,RAW,VAC,VAC,VAC]` +
  `[gather_1,condense_1,grow_catalyst_2,organize_0]` ->
  `[ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structures), `cond_admissible_witness`,
  `cond_init_witness`, `cond_disrupt_run_witness`, tight
  `condensation_witness_lower_bound 3+1<=4`.
- **Adaptive Lean theorem site-indexed.** `adaptive_topology_spanning_lower_bound`
  with `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
  `Nnodes`/`Nedges`, initial node-active <=1 and no edge-active, final all
  `Nnodes` and >=`Nnodes.card-1` edge-active -> `2*(Nnodes.card-1)<=length`;
  binary n=4 10-site witness `adaInit` node0 only, 6-event `adaWord`, decide
  premises, tight `2*(4-1)<=6`, `ada_witness_counts` 4 nodes/3 edges/6 events.
- **Encoding equivalence and supplied potential structure.** Site-local richer
  node-colour encoding 4 sites alphabets 2/4/8/16, 22 actions, all 22,528
  state/action pairs match baseline (enabled 12,544/disabled 9,984, 0
  discrepancies, changed histogram `{0:5888,1:6656}`, max 1 changed, goal
  discrepancies 0, bijection true, encoded intact min 6 same witness).
  Separate edge-register sites not intrinsically necessary; earlier
  impossibility claim refuted. `potential_interaction_structure =
  all_pairs_complete_supplied` is supplied; active links/topology are emergent
  (initial active links `[]`); no claim fixed topology/rule-index fully absent.
- **Condensation cost boundary, equal-cost, star/grid/scale/organize.**
  Family B classified `cost_model_boundary_delayed_projection` (projection
  VAC0->0, RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3; projected reachable states
  983/1217/1296/1296, projected edge sets 6661/8866/8788/9828 equal
  generational no-catalyze, extra catalyze edges 623/756/709/733, 28 profiles
  with 27 nonempty each +1, goal 6 vs 5). Equal-cost savings A one (4/6 vs
  5/7, matched 6, no-op 7), B two (4/7 vs 6/9, matched 7, no-op 9), C one
  (5/7 vs 6/8, matched 7, no-op 8). Star6 no 4-vertex simple path (count-only
  5; legal role-scaffold adjacency witness `nucleate_0,grow_1,disrupt_0,
  role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3 `[1,0,3]`, chain4 None);
  grid2x3 no-catalyze 5 (`nucleate_1,grow_0,grow_3,role_2,role_4`, chain
  `[2,1,4,3]`); path6 no_catalyze 7/no_grow 5/role_scaffold_only 5; symbolic
  relabeling invariant; scale `max(L,5)`/`n>=max(L,5)` 24/24 optimal, exact n6
  BFS L4=5/L6=6, refutations L6n8/L8n9/L4n5; condensation organize old states
  `[0,1,2]` with raw permitted witness `gather_1,condense_1,organize_0` ->
  `[4,3,1,0,0,0]`, 141/189 scale schedules use it, 189/189 optimal `k+r+1`,
  exact n6 BFS 2,3,4,5,6.
- **Family A/B/C core boundaries.** A path/cycle/grid intact 5, star
  alternating unreachable 1296 states, prevented unreachable, removed total 7,
  first scaffold 1, first role 2/4, selected recovery 5 sites all 1; B intact 6
  all four, prevented unreachable, removed total 9, first catalyst 2, first
  role 3/6; C n=4 1024 reachable states, intact 6 witness `bond_01,
  activate_01,bond_12,activate_12,bond_23,activate_23`, growth counts 1..7,
  prevented unreachable states 1, removed total 8, bond_disabled states 2,
  activate_disabled states 16, initial node3-only states 2, causal
  accessibility initial activates [], bonds 01,02,03, no-bond states 2 max 1
  node, zero-edge states 16 no activate, connectivity counterexample
  `[1,1,1,1,1,1,0,1,0,0]`, scale n=4..7 6/8/10/12 optimal, exact BFS n4 min6
  (155 explored)/n5 min8 (2048 explored), lower bound 2(n-1).
- **Recovery A/B/C boundaries and verification-method honesty preserved.**
  Family A selected witness 5 sites all cost 1; all-reachable path 137/25 (20
  cost0,117 cost1), cycle 240/44 (36,204), grid2x3 294/54 (44,250), star
  0/vacuous; 0 >1, 0 unrecoverable, `all_recover_in_1=true` nonvacuous.
  Family B selected witness 5 sites all cost 1; path6 all-reachable 560/105
  (120 cost0, 387 cost1, 53 >1 max 3, 0 unrecoverable), cycle 610/34 >1, star
  610/114, grid2x3 660/20; all max 3, `all_recover_in_1=false`. C selected and
  all 6 optimal endpoints 3/3/1 counts but 6 distinct action mappings;
  exhaustive 38 goals/296 histogram as above. Verification: A/B reverse-BFS
  exact all cases plus forward BFS selected examples only (A
  `selected_example_forward_bfs_count=0`, B 5;
  `exhaustive_forward_bfs_all_cases=false`); C reverse-BFS all 296 plus
  exhaustive forward-BFS all 296 (258 recoverable + 38 unrecoverable, 0
  discrepancies, `forward_bfs_independent_check.passed=true`,
  `exhaustive_forward_bfs_all_cases=true`); selected/all-optimal C profiles
  forward BFS per site (7 cases; 42 site cases);
  `cross_family.recovery_verification_method` states no exhaustive independent
  forward-BFS across all families is claimed. Recovery is to any goal-predicate
  state, not exact restoration.
- **Scheduling disposition preserved and qualified.** Path6 length-5 80/10/70,
  cycle 26/256, star 0/1920, grid2x3 172/1040; exact length-6 path6 160/160
  terminal, 125 fail, 35 goal, 32 endpoints x 5 words, 7 goal endpoints, 5
  all-scaffold subset; `existential_local_formation=true`,
  `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`; carried question status
  `dispositioned_boundary_schedule_dependence`; frozen prior file untouched.

## Historical branch artifact hashes (archival only; superseded by replacement)

- `adaptive_topology_organization.py`
  `bf7da4e00304134886ab3b9ad01f180eb35ddc80b55c148148b224af97c75a2e`
  (132904 bytes); `generational_organization.py`
  `78cb81aa889706e279f55746fb5bb3f94c54c17aa829f7b8735a7864d87fbc4a`
  (67255); `cross_family.py`
  `86e3b91fb39b071da7ead126f5108f62a0834273c0ecf888d65eb9e512b4a1a7`
  (94554); `resource_condensation.py`
  `142d181bf83f396eef8dbeb520502243cbf3776046445cf49fb67976a3161c3d`
  (28492, unchanged); `run_all.py`
  `2995bea250b9f72f67c3fc9a699e761743bead6c89be824de3200d11f5ca6985`
  (31386); `visualize.py`
  `d3f13287923a2dccf3c5677d0168ad15421e6874f4f312b966448c75121b2bcb`
  (121974); `AutonomousDialecticStage1.lean`
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`
  (39410, unchanged).
- `data/raw.json` 1279451 bytes sha256
  `152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018`
  (schema `autonomous_dialectic_stage1_v1`); `data/results.json` 895474 bytes
  sha256 `dcfb7d10c851b7d588d5990d02a21f1dbf4ff3caa9c4aabc3b8d7dde70198d84`
  (schema `autonomous_dialectic_stage1_results_v1`); `results.data_files.
  raw.json` equals current raw; summary has five Lean names and 12 shared/11
  counterexamples/7 tensions fields.
- Visualizations metadata sha256
  `58f5ba3fd5751fd1e97232b2da6429ccc80b8fcb821871a8491d556bfcf9bb44`;
  SVGs `generational_growth.svg` `e9b88460...`, `family_comparison.svg`
  `c29aafb5...`, `rule_scale_boundaries.svg` `edd05847...`;
  `visualize.py --check --json` observed ok=true, checked_svg_count=3,
  errors=[].
- Historical branch `orientation.md` sha256
  `30871b02e62ca6549213ab3885646b585fd16a030f1f122909b492d32ee75989`
  (archival only; superseded by replacement `orientation.md` sha256
  `b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`);
  `theorem_map.tsv` sha256
  `4cd6c805fbf18d01edb2f235e84aab02ac4e877876665d877241da66310553a4`
  (unchanged five rows).
- Historical branch current gate files (archival only; superseded by replacement; verified in ninth-auditor remediation): `verifier.py`
  sha256 `266d8840e249b070dcdaef3e162d2aef731ffdd42fb701b677c7bc0ea1b6a91d`
  (620872 bytes), `test_stage1_contract.py`
  `e4ba34103a5bbb1607c48d199bb231bac700fec6736036abf23b3fcd85658b0c`
  (119783), `check_stage1.py`
  `36706b4853481c40190673b57862b7bffa6ae41db4644081871245103d2eb818`
  (25341). `manifest.json` was regenerated over all 30 required Stage-1
  artifacts with `claim_count=11`, current `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`,
  the five Lean theorem names in order, and verifier tamper floor
  `{"total":1252,"categories":16}`. The manifest file sha256 is recorded in
  the final acceptance report (not embedded here because embedding it would
  change this hashed note).

## Historical branch ninth-auditor remediation final validation (archival only; superseded by replacement)

Observed by orientation-compliant session `d72eb1e1` after all final edits.

- **`verifier.py --json` (repo root):** status PASS, rc 0, 30 checks,
  0 errors, 1252 tamper probes across 16 categories, 0 tamper failures.
  Categories: `adaptive_topology`, `auditor_rework`, `auditor_rework2`,
  `auditor_rework3`, `auditor_rework4`, `auditor_rework5`,
  `condensation_projection`, `condensation_rule_scale`,
  `condensation_topology`, `cross_family`, `generational_rule_scale`,
  `generational_topology`, `lean_theorems`, `recovery_boundary`, `results`,
  `results_hash`.
- **`pytest -q experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`:**
  11 passed in 425.73s (rc 0).
- **`visualize.py --check --json`:** rc 0, `ok=true`,
  `checked_svg_count=3`, `errors=[]`, raw sha `152adab0...`, semantics sha
  `361c74f1...`, metadata sha `58f5ba3f...`.
- **`check_stage1.py --json` from repository root AND cwd `/tmp`:** overall
  PASS, `errors=[]`, all eight checker gates pass; `details.verifier` PASS
  0 errors/1252 probes/16 categories/0 failures; `details.pytest` rc 0;
  `details.visualizations` ok true/3 SVGs; Lean compile rc 0, axiom probe
  rc 0, all five theorems and witnesses on allowed axioms only
  (`first_writer_necessity` [propext, Quot.sound]; the other four
  [propext, Classical.choice, Quot.sound]; forbidden tokens []); preservation
  baseline `5277dc49` frozen prior tracked/root claims byte-identical, only
  AO dialectic prefixes and the exact discovery note allowed.
- **Manifest:** 30 required Stage-1 artifacts exact sha256, `claim_count=11`,
  `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`,
  five theorem names, tamper floor 1252 probes/16 categories.
- **Historical fifth-rework validation (from noncompliant `404df630`,
  superseded and not relied upon):** verifier PASS 30 checks/1252 probes/16
  categories, pytest 11 passed (508.43s), checker PASS root and `/tmp`; these
  are superseded by the ninth-auditor remediation runs above.
- **Historical fourth-rework gate status (superseded, for lineage only):**
  verifier PASS rc0, 27 checks, 0 errors, 1080 tamper probes across 15
  categories, 0 failures; pytest 10 passed (272.22s); `check_stage1.py --json`
  PASS root and `/tmp`; manifest 30 hashed files, `claim_count=11`,
  fourth-rework `claim_sha256`
  `2044d50d3a316084bbaa3127109ce381e11f7a8b4f73c4080f8cdd19587e33a8`,
  tamper floor `{"total":1080,"categories":15}`. Fifth audit rejected that
  commit for interpretation errors; these gates are historical only.
- **Read-only recomputations (preserved):** direct recomputations all equal
  current `data/raw.json`: `selected_witness_damage_recovery(4)` 0.27s
  (7-site 3/3/1, seven-site comparison 10/6/0/0, worst
  `[1,2,2,3,3,3,unrecoverable]` at `{03,13,23}`);
  `all_optimal_goal_endpoints_recovery(4)` 8.57s (6 endpoints/142 words,
  deviations 0, 6 distinct action mappings, `{01,02,03}` node-2 `activate_02`
  with `activate_12` disabled); `all_reachable_goal_damage_recovery(4)` 0.26s
  (1024/38/296, histogram `{0:84,1:96,2:18,3:60,unrecoverable:38}`, seven-site
  16/112 `{1:37,2:11,3:48,unrecoverable:16}`, extra-edge 22/184
  `{0:84,1:59,2:7,3:12,unrecoverable:22}`, forward check 0 discrepancies);
  `generational_organization.scheduling_dependence_study()` 0.05s (length-5
  counts, length-6 160/160 terminal, 125 fail, 35 goal, 32 endpoints x 5
  words, 7 goal endpoints, 5 all-scaffold subset);
  `cross_family.build_study()` 12.34s (12/11/7, corrected interpretations).

## Scope, residual risks and open items

- Finite deterministic exact local-event worlds only; no primitive global
  clock, metric, lattice, physical curvature, quantum, gravity, agency or
  evolutionary-selection claim; low-diameter topology not equated with
  dimension. General/stochastic/continuous/infinite/asymptotic theories and
  all physical lifts remain open/unclaimed.
- Family B is a cost-model delayed-projection boundary, not independent
  mechanism evidence; Family C has supplied all-pairs potential interaction
  index, emergent active links/topology, non-intrinsic separate edge-register
  presentation. A/B/C recovery claims are witness-relative plus exact
  all-reachable boundaries with honest verification scopes; C per-goal
  seven-site profiles are strictly worse than the selected witness in 10/16
  goals and endpoint repair actions differ across all 6 optimal endpoints; no
  universal repair or not-harsher claim.
- Schedule dependence is explicit, not schedule-independent organization;
  path6 length-6 enumeration is 160/160 terminal, 125 failing, 35 goal, with
  only 5 all-scaffold dead-end words as a subset. Future work should quantify
  schedule dependence and conditions for schedule-robust organization.
- **Preservation allowlist (strict baseline restored):** Baseline `5277dc49`
  frozen prior trees/root claims remain byte-identical. Only the AO Dialectic
  Stage-1 allowed prefixes
  (`experiments/autonomous_organization/dialectic/`,
  `notes/autonomous_organization/dialectic/`) and the exact mandatory discovery
  note `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
  may be new/changed. The `017728eb` successor allowlist entries/comments were
  removed/reverted; any other tracked or `.pi` path (including successor paths)
  is rejected. Final `check_stage1.py --json` runs from repository root and
  `/tmp` verified this strict allowlist with overall PASS and `errors=[]`.
- Prior-art context only (Gravner–Griffeath 1998; Hordijk–Hein–Steel 2010; no
  novelty claim).

## Historical branch files written and final sync (archival only; superseded by replacement)

- Documentation worker: `notes/autonomous_organization/dialectic/stage1/
  {STATUS.md,report.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,
  claims.tsv,discoveries.md}` and
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
- Historical fifth-rework final-gates worker (noncompliant `404df630`,
  superseded): refreshed those Stage-1 notes/discovery files and regenerated
  `manifest.json`; its output is not relied upon.
- Ninth-auditor remediation (orientation-compliant session `d72eb1e1`) wrote
  `experiments/autonomous_organization/dialectic/stage1/{check_stage1.py,
  manifest.json}`, `notes/autonomous_organization/dialectic/stage1/{orientation.md,
  ORIENTATION_EVIDENCE.md,report.md,STATUS.md,evidence_record.md,
  dispositions.md,discoveries.md,ASSUMPTIONS.md,claims.tsv}` and
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  `theorem_map.tsv` (five unchanged Lean rows) was retained unchanged;
  `resource_condensation.py` (`142d181b...`) and
  `AutonomousDialecticStage1.lean` (`9764ee33...`) are unchanged.
- No Stage-1 code, data, Lean, visualizations, verifier, tests or prior files
  were edited by this remediation; it reverted the checker allowlist, refreshed
  the permitted notes/discovery and regenerated `manifest.json`. Do not
  commit (left unstaged for review).
