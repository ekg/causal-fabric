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

# Stage 1 Assumptions — Autonomous Organization Dialectic (fifth auditor rework)

**Replacement status.** Scientific assumptions below are preserved unchanged;
replacement final gates, manifest values and provenance are authoritative in the
replacement final-validation section of `STATUS.md`,
`REPLACEMENT_PROVENANCE.md`, and `ORIENTATION_EVIDENCE.md`.

Run `d-20261231T092855-86b69918`, stage 1. Assumptions below match the current
fifth-rework code, data, Lean file, visualizations and documentation observed
read-only by the documentation worker. The rework addresses the independent
auditor's fifth disapproval of commit `e8982037` (verdict `disapproved`,
`at=2026-12-31T15:59:54.828Z`, auditId
`7b75fa8e-5356-4a16-9526-10372bd5f935`). The three fifth-auditor blockers are
corrected in these assumptions and preserved in the notes; prior third/fourth
corrections (admissible concrete condensation Lean semantics, site-indexed
adaptive theorem and binary witness, richer node-colour encoding equivalence,
supplied all-pairs potential interaction index vs emergent links, condensation
cost boundary, equal-cost controls, star/grid/scale/organize, adaptive 296
histogram, recovery A/B/C boundaries, verification-method honesty, scheduling
disposition) remain in force. The verifier worker refreshed verifier/tests; the
fifth-rework final-gates worker regenerated `manifest.json` and ran gates
(superseded). Orientation-compliant remediation session `d72eb1e1` (all four
mandatory AO docs read in full 2026-12-31T20:18:03Z before prior notes)
removed/superseded the retained noncompliant `017728eb` and `404df630` outputs,
restored strict preservation, refreshed notes/claims, regenerated
`manifest.json`, and ran fresh final gates from repository root and `/tmp` (all
PASS; exact counts below). No operator acceptance is claimed.

- **Local-event semantics.** Finite deterministic asynchronous local-event
  worlds from `experiments/autonomous_organization/autonomy_core.py`: an event
  reads its declared local sites plus its write site and writes exactly one
  site; a disabled event returns `None`; histories are finite event words; cost
  is event count (1 per successful event), not a clock. No primitive global
  clock, foliation, spatial lattice, metric, dimension or physical substrate is
  assumed.
- **Adaptive recovery assumptions (fifth-rework correction).**
  - `selected_witness_damage_recovery` measures the final goal state of the
    selected optimal path witness `bond_01,activate_01,bond_12,
    activate_12,bond_23,activate_23` (endpoint `[1,1,1,1,1,0,0,1,0,1]`). It
    has 7 active structure sites (nodes 0-3 and edge registers 01,12,23 at
    sites 4,7,9): 3 cost-1 repairs (`disrupt_node_1` -> `activate_01`;
    `disrupt_node_2` -> `activate_12`; `disrupt_node_3` -> `activate_23`),
    3 cost-3 repairs (`disrupt_edge_01` -> `disrupt_node_1,bond_01,
    activate_01`; `disrupt_edge_12` -> `disrupt_node_2,bond_02,activate_02`;
    `disrupt_edge_23` -> `disrupt_node_3,bond_03,activate_03`), and 1
    irrecoverable case (`disrupt_node_0` -> `[0,1,1,1,1,0,0,1,0,1]`). The
    selected-witness adaptive profile is `cost1=3,cost3=3,unrecoverable=1`,
    sorted profile `[1,1,1,3,3,3,unrecoverable]`, not one-step. Node 0 has no
    lower-index source; only `disrupt_node_0` writes node 0, and every goal
    requires node 0 active; an exhaustive check over all 512 node-0-inactive
    states finds no event setting node 0 active.
  - `all_optimal_goal_endpoints_recovery` enumerates all fully enabled 6-event
    words from initial reaching the adaptive goal: **6 distinct optimal
    endpoint states from 142 optimal words** (word counts 1,6,15,15,15,90).
    Every endpoint has the same **3/3/1 count profile** (`profile_deviations=0`,
    `profile_histogram={"cost1=3,cost3=3,unrecoverable=1":6}`), selected
    endpoint index 0, and endpoint 0's state is the selected witness endpoint.
    **Identical counts do NOT imply identical repair actions:** the 6 endpoints
    have **6 distinct repair-action mappings**
    (`all_endpoints_share_identical_repair_actions=false`,
    `repair_actions_depend_on_active_edge_topology=true`,
    `distinct_repair_action_mapping_count=6`). Endpoint active edge sets:
    `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
    `{01,02,03}`. For active edges `{01,02,03}`, `disrupt_node_2` repairs in 1
    event via `activate_02` while `activate_12` is disabled (`e12` off);
    selected path edges `{01,12,23}` repair `disrupt_node_2` via
    `activate_12`. Each endpoint record holds active edge set, full sorted
    profile/cost histogram, `repair_actions_by_damage_event`,
    `explicit_repair_actions`, `full_damage_profile` and
    `node2_disruption_repair_evidence`; do not generalize selected-witness
    repair actions.
  - `all_reachable_goal_damage_recovery` enumerates all 1024 reachable states
    (full state space 1024), **38 reachable goal states** (full goal states 38;
    edge-count distribution `{3:16,4:15,5:6,6:1}`), and **296 active node/edge-
    site damage cases**; multi-source reverse BFS gives histogram
    `{cost0:84, cost1:96, cost2:18, cost3:60, unrecoverable:38}`; all 38
    unrecoverable are `disrupt_node_0`; max recoverable repair cost 3;
    `all_recover_in_1=false`.
  - **Seven-site per-goal comparison assumption (NEW fifth-rework).** The 16
    reachable seven-site goals (4 active node sites + 3 active edge registers,
    connected spanning trees of K4) are enumerated separately from the 38-goal
    set. Per-goal profile is the 7 per-active-site recovery costs sorted
    ascending over finite costs with `unrecoverable` last; comparison is
    componentwise by rank (finite cost < unrecoverable). Selected profile is
    `[1,1,1,3,3,3,unrecoverable]`; **10 of 16 strictly worse, 6 equal, 0
    better, 0 incomparable**; worst profile
    `[1,2,2,3,3,3,unrecoverable]` at active edges `{03,13,23}` (goal
    `[1,1,1,1,0,0,1,0,1,1]`). Sorted-profile histogram:
    `{"1,1,1,3,3,3,unrecoverable":6, "1,1,2,3,3,3,unrecoverable":9,
    "1,2,2,3,3,3,unrecoverable":1}`. The 16 seven-site goals comprise 112
    damage cases `{1:37, 2:11, 3:48, unrecoverable:16}`, 0 cost-0 cases, and
    one unrecoverable node-0 disruption each. The broader 38-goal set is
    distinct: **22 extra-edge goals** comprise 184 damage cases
    `{0:84,1:59,2:7,3:12,unrecoverable:22}`; all **84 cost-0 cases** lie there
    and **0 cost-0 cases** occur among the 16 tree goals. **Exhaustive
    per-goal profiles CAN be strictly worse than the selected witness**; the
    earlier not-harsher claim is refuted and no not-harsher claim is made.
  - Recovery is to **any** goal-predicate state, not exact state restoration
    (the cost-3 example reaches a different connected spanning goal).
  - A/B distinction assumptions: Family A selected optimal-witness final state
    has 5 active structure sites all cost 1 (max 1), and all reachable damages
    recover within <=1 on path/cycle/grid2x3 (path 137/25 = 20 cost0 + 117
    cost1; cycle 240/44 = 36 + 204; grid2x3 294/54 = 44 + 250; star 0/vacuous;
    0 >1, 0 unrecoverable; `all_recover_in_1=true` nonvacuous). Family B
    selected optimal-witness final state has 5 active sites all cost 1 (max 1);
    path6 all-reachable 560 cases/105 goals = 120 cost0, 387 cost1, 53 >1 (max
    3), 0 unrecoverable; cycle 610/34 >1, star 610/114, grid2x3 660/20; all
    max 3, `all_recover_in_1=false`. C differs from both with cost-3 bridge-
    edge repairs and irrecoverable sole-initial-node disruption; C's selected
    and all 6 optimal endpoints have 3/3/1 counts but 6 distinct action
    mappings; C's exhaustive seven-site per-goal profiles can be strictly worse
    than the selected witness (10/16).
- **Recovery verification-method assumptions (preserved).**
  - For **A and B**, `all_reachable_goal_damage_recovery` computes all exact
    minimum repair distances by multi-source reverse BFS over the full finite
    product state space from all goal-predicate states. Forward BFS
    (`shortest_to_goal`) is run **only** on selected `example_gt1_witnesses`
    (d>1 selected examples, up to `example_limit=5`), and separately on
    selected-witness final-state active sites. `verification_method.
    exhaustive_forward_bfs_all_cases=false`; `selected_example_forward_bfs_
    count` is 0 for A (0 >1 cases) and 5 for B (all four graphs). No
    exhaustive all-case forward-BFS confirmation is claimed for A/B.
  - For **C**, `all_reachable_goal_damage_recovery` is reverse-BFS exact for
    all 296 cases **plus exhaustive independent forward BFS for all 296**
    (258 recoverable + 38 unrecoverable), with 0 distance and 0 reachability
    discrepancies; `verification_method.exhaustive_forward_bfs_all_cases=true`,
    `recoverable_cases_forward_bfs_checked=258`,
    `unrecoverable_cases_forward_bfs_checked=38`,
    `forward_bfs_independent_check.passed=true`.
  - The selected adaptive endpoint profile (7 cases) and all six optimal
    endpoints (42 site cases) use exact forward BFS per site with repair
    witnesses verified by `run_word`; this is distinct from the exhaustive
    all-reachable adaptive compact check. The seven-site per-goal comparison
    inherits the all-296 exhaustive forward-BFS confirmation.
  - `cross_family.recovery_verification_method` records:
    "A/B all-reachable recovery: reverse BFS exact all cases plus forward BFS
    selected examples only; C: reverse BFS all cases plus exhaustive forward-
    BFS all cases. No exhaustive independent forward-BFS across all families is
    claimed." Family A/B entries have `exhaustive_forward_bfs_all_cases=false`
    (selected counts 0 and 5); family C true (258 + 38).
- **Scheduling-dependence assumptions (preserved with fifth-rework length-6
  qualification).**
  - `generational_organization.scheduling_dependence_study()` enumerates all
    fully enabled word sequences of length 5 from each topology's intact
    initial state using only non-disruption actions (`nucleate/grow/role/
    catalyze`), and **exhaustively enumerates all enabled disruption-free
    length-6 path6 words**, recording terminal-without-disruption status,
    goal/failing counts, endpoint breakdown and the subset of all-scaffold
    dead-end words.
  - Length-5 measured counts: path6 80 total / 10 goal / 70 fail (4 goal
    endpoints); cycle6 26/256 (9 goal endpoints); star6 0/1920; grid2x3
    172/1040 (11 goal endpoints). Path6 goal example
    `nucleate_1,grow_0,role_2,catalyze_3,role_4` -> `[2,2,3,2,3,0]`; failing
    same-budget word `nucleate_1,grow_0,grow_2,grow_3,grow_4` ->
    `[2,2,2,2,2,0]`; both fully enabled and disruption-free.
  - **Length-6 path6 exact enumeration:** 160 total enabled disruption-free
    words; **all 160 terminal without any enabled non-disruption action**
    (nonterminal 0); **125 goal-failing**; **35 goal-reaching**; **32 distinct
    endpoints with 5 words each**; **7 distinct goal endpoints**; **only 5 end
    entirely in scaffolds** (subset of the 125 failing / 160 terminal).
    Structure histogram: `scaffold=6,role=0:5`; `scaffold=5,role=1:25`;
    `scaffold=4,role=2:50`; `scaffold=3,role=3:50`;
    `scaffold=2,role=4:25`; `scaffold=1,role=5:5`.
  - Legal dead-end history: `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5`
    -> `[2,2,2,2,2,2]`; enabled non-disruption actions `[]`; enabled all
    `[disrupt_0..disrupt_5]`; 5 same-length all-scaffold dead-end words (late
    permutations of `grow_0,grow_2,grow_3,grow_4,grow_5` after `nucleate_1`),
    which are a subset, not the complete set of terminal or goal-failing
    six-event words.
  - `existence_vs_schedule_independence`: `existential_local_formation=true`,
    `schedule_independent_organization=false`,
    `schedule_independence_claim_refuted=true`. Existential local formation is
    supported; schedule-independent organization is refuted for these finite
    worlds.
  - `carried_question_disposition` for
    `notes/autonomous_organization/discoveries.md:34-36` has status
    `dispositioned_boundary_schedule_dependence`; the prior question is
    dispositioned as a boundary/refuted schedule-independent claim (with the
    length-6 qualification), and future work should redirect to
    schedule-dependence quantification. The frozen prior file is not edited.
- **Family A generational** (vacant0, raw1, scaffold2, role3). Initial states
  contain raw monomers only (path/cycle/grid: raw at sites 0 and 2; star: raw
  at sites 1 and 2); no scaffold or role is supplied or installed. Uniform
  per-site rules: `nucleate_i` (vacant with >=2 raw neighbors -> scaffold),
  `grow_i` (vacant/raw with adjacent scaffold -> scaffold), `role_i`
  (vacant/raw with adjacent scaffold/role -> role), `catalyze_i` (vacant with
  adjacent role -> scaffold), `disrupt_i` (site -> vacant). Goal: `scaffold>=3`,
  `role>=2` **and** a simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of
  length 4. Matched budget is 5; removed prefix is `nucleate_seed`,
  `disrupt_seed` (cost 2). Selected-witness recovery all 5 active sites in 1
  event on path/cycle/grid2x3, star empty.
- **Star obstruction semantics.** `alternating_chain` searches simple paths of
  distinct vertices (no repeated vertices or edges). Star6 has max simple path
  3 vertices (leaf-hub-leaf), so no 4-vertex simple path exists and the
  length-4 alternation goal is structurally impossible regardless of states.
  This is not an inability of roles to neighbor scaffolds: the legal word
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]` with
  role0 adjacent to newly catalyzed scaffold3, chain length 3 `[1,0,3]`, chain
  length 4 `None`. Count-only goal is evaluated separately and reaches 5 on
  star6.
- **Grid no-catalyze control.** `intact_no_catalyze_grid` disables the
  `catalyze` rule on grid2x3 while keeping all other rules and initial raw
  monomers; exact BFS reaches the alternating-chain goal in 5 events via
  `nucleate_1,grow_0,grow_3,role_2,role_4` (final state `[2,2,3,2,3,0]`,
  final chain `[2,1,4,3]`, zero catalyze events). Final adjacency is therefore
  not assumed to establish causal generation by catalysis; on path6 disabling
  catalysis raises cost from 5 to 7, so catalysis is a cost-saving route there.
- **Equal-cost intervention controls.** Each family compares a retained
  structure prefix and a removed-structure prefix of equal cost, using an idle
  site (`disrupt_5` on initially vacant site 5; `disrupt_edge_23` on initially
  off edge register 23 for Family C), while disrupting the formed seed returns
  to the initial state. Family A path/cycle/grid2x3: retained
  `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (both cost 2);
  Family B all four graphs: retained `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3; star uses seed site 0 instead
  of 1); Family C n=4: retained `bond_01,disrupt_edge_23` vs removed
  `bond_01,disrupt_edge_01` (both cost 2). No-op initial controls use repeated
  idle disruptions of the same cost and leave initial unchanged. Savings:
  Family A **one** event (retained post 4/total 6 vs removed post 5/total 7;
  matched budget 6 true/false; no-op 7), Family B **two** events (4/7 vs 6/9;
  matched budget 7 true/false; no-op 9), Family C **one** event (5/7 vs 6/8;
  matched budget 7 true/false; no-op 8). On generational star6 the
  remaining/total/matched values are `null` because the alternating-chain goal
  is unreachable.
- **Family B resource condensation and classification** (vacant0, raw1,
  double2, catalyst3, role4). Same initial raw configurations as Family A
  (path/cycle/grid2x3 `[1,0,1,0,0,0]`, raw at sites 0 and 2; star
  `[0,1,1,0,0,0]`, raw at sites 1 and 2); removal-control seed site 1 on
  path/cycle/grid2x3 and 0 on star. Rules: `gather_i` (vacant with >=2 raw
  neighbors -> double), `condense_i` (double with >=2 raw neighbors ->
  catalyst), `grow_catalyst_i` (vacant/raw/double with adjacent catalyst ->
  catalyst), `organize_i` (vacant/raw/double with adjacent catalyst/role ->
  role; old states 0/1/2, raw 1 permitted), `disrupt_i` (-> vacant).
  `organize_allowed_old_states=[0,1,2]`; witness
  `gather_1,condense_1,organize_0` acts on old raw state 1 and yields
  `[4,3,1,0,0,0]`; 141/189 explicit scale schedules use raw-site organize.
  Goal: `catalyst>=3` and `role>=2`. Matched budget 7; removed prefix is
  `gather_seed,condense_seed,disrupt_seed` (cost 3).
  **Classification assumption:** cross-family analysis classifies Family B as
  `cost_model_boundary_delayed_projection`
  (`independent_organizational_mechanism=false`), not as an independent
  organizational mechanism: projection VAC0->0, RAW1->1, DOUBLE2->0,
  CAT3->2, ROLE4->3 maps reachable states and projected transition relation
  (after hiding unchanged transitions) exactly to the generational no-catalyze
  relation on all four graphs (6661/8866/8788/9828 edges); full generational
  adds extra catalyze transitions 623/756/709/733; 28 profiles (27 nonempty)
  each +1, goal 6 vs 5. Family B selected-witness recovery all 5 active sites
  cost 1; all-reachable path6 560/105 (120 cost0, 387 cost1, 53 >1 max 3, 0
  unrecoverable), cycle 610/34 >1, star 610/114, grid2x3 660/20, max 3,
  `all_recover_in_1=false`.
- **Admissible condensation Lean semantics (preserved third-rework fix).** The
  Lean condensation theorem no longer quantifies over arbitrary `LocalEvent`s
  with an abstract sufficient condition. It assumes concrete token values
  `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4`; `CondRuleTag` constructors
  `gather (threshold)`, `condense (threshold)`, `growCatalyst`, `organize`,
  `disrupt`; exact `condRule` semantics matching `resource_condensation.py`:
  `gather` (old `VAC` and raw count >= threshold -> `DOUBLE`), `condense` (old
  `DOUBLE` and raw count >= threshold -> `CAT`), `growCatalyst` (old
  `VAC`/`RAW`/`DOUBLE` and read `CAT` -> `CAT`), `organize` (old
  `VAC`/`RAW`/`DOUBLE` and read `CAT` or `ROLE` -> `ROLE`), `disrupt` (-> `VAC`);
  Stage-1 thresholds are 2. `CondAdmissible e := ∃ tag, e.rule = condRule tag`
  excludes arbitrary constant structure-writing events;
  `constantCatEvent_not_admissible` proves the no-read constant-`CAT` event is
  not admissible. `condRule_structure_write` and its event-level form prove
  every admissible structure output either reads an already-structure neighbor
  or overwrites old `DOUBLE`. Initial tokens in `{VAC, RAW}`, all word events
  `CondAdmissible`, and `k >= 1` final structure sites (`CAT` or `ROLE`) imply
  `k + 1 <= word.length`. Nonvacuity/correspondence witnesses:
  `cond_rule_examples` (all five tags), `cond_run_witness` (path6
  `condInit = [RAW,VAC,RAW,VAC,VAC,VAC]`, `condWord = [gather_1,condense_1,
  grow_catalyst_2,organize_0]`, `condFinal = [ROLE,CAT,CAT,VAC,VAC,VAC]`, 3
  structure sites), `cond_admissible_witness`, `cond_init_witness`,
  `cond_disrupt_run_witness`, tight `condensation_witness_lower_bound
  (3 + 1 <= 4)`.
- **Family C adaptive topology-register world**
  (`adaptive_topology_organization.py`). n=4 default: binary node-activity
  sites 0..3 and binary edge-register sites 4..9 in pair order
  01,02,03,12,13,23 (01=4, 02=5, 03=6, 12=7, 13=8, 23=9), so 10 binary sites
  and `2^10=1024` states. Initial condition only node 0 active and all edge
  registers off; no active links are supplied/installed. Uniform one-site-write
  events: `bond_ij` (i<j) reads nodes i,j and edge e_ij, writing e_ij=1 iff
  node i active, node j inactive and e_ij off; `activate_ij` reads node i and
  edge e_ij, writing node j=1 iff node i active and e_ij on;
  `disrupt_edge_ij` writes e_ij=0; `disrupt_node_i` writes node i=0. Declared
  orientation is i<j (lower active source to higher inactive target), a scope
  boundary: initial only node 3 active has no enabled bond and is unreachable.
  Goal: all n nodes active, at least n-1 active edge registers, and active-edge
  graph connected spanning all n nodes.
- **Family C representation and supplied interaction structure assumptions
  (preserved third-rework corrections).** Baseline separate edge-register
  sites are NOT intrinsically necessary. Site-local richer node-colour
  encoding: 4 node-colour sites, alphabet sizes 2/4/8/16; node j colour packs
  own activity (bit0) plus incoming edge bits `e_{ij}` at target endpoint j
  (node0: activity; node1: activity/e01; node2: activity/e02/e12; node3:
  activity/e03/e13/e23); 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4
  disrupt_node), one write per event. All `1024 * 22 = 22,528` state/action
  pairs checked: enabled 12,544, disabled 9,984, 0 enabled/disabled/transition
  discrepancies, changed-node-colour histogram `{0:5888, 1:6656}`, max 1 node
  colour changed, goal-predicate discrepancies 0, bijection verified, encoded
  intact min 6 with the same witness. Earlier impossibility claim refuted;
  separate edge-register sites NOT intrinsically necessary; distinctness from
  specific family A/B baseline rule families remains plausible (rule table,
  causal role, goal) but not intrinsic. `potential_interaction_structure =
  all_pairs_complete_supplied`: one binary edge register and
  `bond`/`activate`/`disrupt_edge` events indexed over every unordered pair
  i<j, plus declared read-index/action structure, are a declared supplied
  specialization, not emergent. What is emergent is which edge registers
  become active links during a run (initial active links `[]`) and alter causal
  accessibility. Active links/topology are emergent; the world does NOT assume
  or claim fixed graph topology or all interaction structure is absent.
- **Rule variants.** Declared per-family only: generational `allow_catalyze`,
  `allow_grow`, `role_rule="scaffold_only"` on path6 plus separate grid2x3
  `allow_catalyze=False`; condensation `gather_threshold`/`condense_threshold`,
  `allow_grow`, `allow_organize` on path6; adaptive `allow_bond=False`,
  `allow_activate=False` on n=4 plus `initial_active_node=3` orientation
  boundary. Preserved `direct_raw` counterexample cited from prior refocus
  study (`notes/autonomous_organization/claims.tsv` AA-06 and
  `experiments/autonomous_organization/autonomy_worlds.py:275-282`), not re-run
  in this stage's modules.
- **Representation variant.** Family A relabels integer states to strings on
  path6 with same event rules/neighbors; invariance tested at achieved
  min-cost witness level on that world only. Family C has separate explicit
  site-local richer node-colour encoding verification described above.
- **Scale studies.** Explicit local-rule schedules (not BFS) over:
  - generational path/cycle n in {5,6,8,10,12}, even L in {4,6,8} with
    capacity `n>=max(L,5)` (24 rows), minimum events `max(L,5)`, exact n6 path
    BFS L4=5/L6=6;
  - condensation path/cycle/star n in {6,8,10,12}, k=1..4, r=0..3,
    `k+r<=n` (189 rows), minimum `k+r+1` with exact n6 path BFS five rows
    matching 2,3,4,5,6;
  - adaptive n=4,5,6,7 path-chain schedules `2(n-1)` events = 6/8/10/12, all
    4 optimally achieving goal; exact BFS n4/n5 match; lower bound from
    site-indexed n-1 node writes + n-1 edge-register writes.
  Infinite/asymptotic/stochastic/continuous extensions remain open/scoped.
- **Recovery definitions (witness-relative and all-reachable; updated).**
  Selected optimal-witness final goal state measured by
  `witness_final_state_recovery` (per-site `disrupt_i` then BFS back to goal),
  summarized by `witness_all_single_site_recoverable` and
  `witness_max_repair_cost`; for C also `selected_witness_damage_recovery`
  (7-site 3/3/1 profile) and `all_optimal_goal_endpoints_recovery` (6
  endpoints/142 words, all 3/3/1 counts but 6 distinct repair-action mappings).
  Separately, `all_reachable_goal_damage_recovery` enumerates all states
  reachable from initial, all reachable goal states, and every active structure
  site in each goal state; it disrupts one site and computes exact minimum
  local events to any goal-predicate state via multi-source reverse BFS, and
  separately records the 16 seven-site goals with sorted recovery profiles.
  Verification method is reverse-BFS all cases for A/B with forward-BFS
  selected examples only (A 0, B 5; `exhaustive_forward_bfs_all_cases=false`),
  and reverse-BFS all 296 cases plus exhaustive forward-BFS all 296 (258+38;
  `exhaustive_forward_bfs_all_cases=true`) for C. No exhaustive independent
  forward-BFS across all families is claimed. Exact A/B/C numbers are given
  above; no universal one-step/universal-repair/not-harsher assumption is
  made. Recovery is to any goal-predicate state, not exact restoration.
- **Lean (unchanged exact statements).** `AutonomousDialecticStage1.lean`
  sha256 `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`
  defines finite `LocalState n Q = Fin n -> Q` and one-site-write `LocalEvent`
  (correspondence to `autonomy_core.py` documented in file). It declares five
  theorems, all checked in `theorem_map.tsv`:
  `first_writer_necessity` (`propext, Quot.sound`),
  `autonomous_accumulation_lower_bound`,
  `combined_structure_growth_lower_bound`,
  `condensation_priming_lower_bound` (concrete `CondRuleTag`/`condRule`/
  `CondAdmissible`, initial `{VAC,RAW}`, admissible word events, `k>=1` final
  structures -> `k+1 <= word.length`, witnesses and tightness as above), and
  `adaptive_topology_spanning_lower_bound` (site-indexed `nodeActive
  edgeActive : Fin nsites -> Q -> Bool`, disjoint `Nnodes`/`Nedges`, initial
  node-active `<=1` and no edge-active site, final all `Nnodes` and
  `>=Nnodes.card-1` edge-active in `Nedges` -> `2*(Nnodes.card-1) <=
  word.length`, via site-indexed lemmas, plus binary n=4 witness and tight
  `adaptive_witness_lower_bound`). Axiom probe observed rc0 in the prior
  rework (Lean source sha unchanged in this fifth rework):
  `first_writer_necessity` on `[propext, Quot.sound]`; other four on
  `[propext, Classical.choice, Quot.sound]`; forbidden tokens `[]`. Fifth
  rework final Lean compile and axiom probe re-run PASS rc0 (all five
  theorems and witnesses on allowed axioms only). No universal
  every-`LocalEvent` hstep and no value-only adaptive predicate description
  remains.
- **Cross-family synthesis.** `cross_family.build_study()` executes directly
  and equals `raw.cross_family`; current counts **12 shared principles, 11
  counterexamples, 7 tension entries** (`tensions_resolved_scoped` keys listed
  in report). Shared principles include A/C distinct mechanisms, supplied
  all-pairs potential interaction index vs emergent active links, schedule-
  dependence boundary (with length-6 qualification), honest recovery boundary
  A/B/C and verification-method scope (with seven-site per-goal comparison and
  6 distinct endpoint action mappings), condensation delayed-projection
  classification, equal-cost controls (A 1, B 2, C 1), star path obstruction,
  grid no-catalyze boundary, richer node-colour encoding equivalence, and
  preserved parent direct-role boundary. `recovery_verification_method` and
  `carried_question_dispositions` are present and match the assumptions above;
  `prior_interpretation_refuted`/`refuted_prior_interpretations` record the
  not-harsher and identical-action generalizations as false.
- **Manifest and gates (ninth-auditor remediation final-gates sync COMPLETED,
  all PASS).** Orientation-compliant session `d72eb1e1` (mandatory reads
  completed 2026-12-31T20:18:03Z before prior notes) removed/superseded the
  retained noncompliant `017728eb` successor allowlist/notes wording and
  `404df630` manifest/note sync; no operator acceptance is claimed. Current
  gate files: `verifier.py` sha256
  `266d8840e249b070dcdaef3e162d2aef731ffdd42fb701b677c7bc0ea1b6a91d`
  (620872 bytes), `test_stage1_contract.py`
  `e4ba34103a5bbb1607c48d199bb231bac700fec6736036abf23b3fcd85658b0c`
  (119783), `check_stage1.py`
  `36706b4853481c40190673b57862b7bffa6ae41db4644081871245103d2eb818`
  (25341). `manifest.json` was regenerated over all 30 required Stage-1
  artifacts with exact sha256 per file, `claim_count=11`, current
  `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
  theorem names in order and tamper floor `{"total":1252,"categories":16}`
  (manifest file sha256 recorded in the final acceptance report). Validation:
  `verifier.py --json` PASS rc0, 30 checks, 0 errors, 1252 tamper probes/16
  categories, 0 failures; `pytest -q test_stage1_contract.py` 11 passed
  (425.73s); `visualize.py --check --json` ok=true/3 SVGs/errors=[];
  `check_stage1.py --json` overall PASS `errors=[]` from repository root and
  `/tmp` (Lean compile rc0, axiom probe rc0, all five theorems allowed axioms
  only; preservation baseline `5277dc49` frozen prior trees/root claims
  byte-identical, strict allowed paths only AO dialectic prefixes + exact
  discovery note; successor paths rejected). Historical fourth-rework gates
  (verifier PASS 27 checks/1080 probes/15 categories, pytest 10 passed,
  checker PASS root and `/tmp`, manifest 30 files) and the fifth-rework
  final-gates output from noncompliant `404df630` are superseded/historical
  only. Gate/probe counts are validation scaffolding, not progress measures.
- **Scope exclusions.** No physical curvature, relativity, quantum, gravity,
  agency, evolutionary-selection or spatial-dimension claim; low-diameter
  star/grid topologies not equated with dimension. Prior local threshold
  growth and RAF/autocatalytic closure literature acknowledged; no novelty
  claim over those general concepts. All general/stochastic/infinite/physical
  lifts remain unclaimed.
