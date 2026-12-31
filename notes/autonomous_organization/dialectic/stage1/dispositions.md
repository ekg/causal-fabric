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

# Stage 1 Dispositions — Autonomous Organization Dialectic (fifth auditor rework)

**Replacement status.** Scientific dispositions below are preserved unchanged;
historical branch provenance/gates in the body are archival only and not relied
upon; replacement final gates, manifest values and provenance are authoritative
in the replacement final-validation section of `STATUS.md`,
`REPLACEMENT_PROVENANCE.md`, and `ORIENTATION_EVIDENCE.md`.

Run `d-20261231T092855-86b69918`, stage 1. The independent auditor disapproved
commit `e8982037` (verdict `disapproved`,
`at=2026-12-31T15:59:54.828Z`, auditId
`7b75fa8e-5356-4a16-9526-10372bd5f935`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). The auditor reproduced both data files byte-for-byte,
verified the Lean proofs and independent verifier, and confirmed baseline
preservation, but identified three interpretation errors (adaptive recovery
overstated in the opposite direction, identical counts wrongly generalized to
identical repair actions, unqualified dead-end counts). Each fifth-auditor
item, prior fourth/third/second/first auditor item, carried-question item and
agenda/seed item is disposed below with measured evidence. Validation counts
are scaffolding, not conceptual progress. The verifier worker refreshed
verifier/tests and the final-gates worker regenerated manifest and ran the
fifth-rework final gates from repository root and `/tmp`; that noncompliant
final-gates output (`404df630`) and its note sync are superseded and not relied
upon by the ninth-auditor remediation. Orientation-compliant session
`d72eb1e1` (mandatory reads completed 2026-12-31T20:18:03Z before prior notes)
removed the retained `017728eb` successor allowlist/notes wording and
`404df630` manifest/note sync, restored strict preservation (only AO Dialectic
Stage-1 prefixes + exact discovery note; baseline `5277dc49` frozen prior
trees/root claims byte-identical), regenerated `manifest.json`, and ran fresh final gates
from root and `/tmp` (all PASS; exact counts below). No operator acceptance is
claimed; all fifth-rework scientific counts/claims and the `{n-2,n-1}` adaptive
schedule and 741-word discovery note are unchanged.

## Fifth-auditor rejection findings (all addressed)

1. **Adaptive recovery overstated in the opposite direction — CORRECTED /
   REFUTED.** Prior fourth-rework `report.md:540-541` claimed exhaustive
   recovery is not harsher than the selected witness at the per-goal profile
   level. That claim is deleted/refuted; no not-harsher claim remains in any
   note or the discovery note. Current `adaptive_topology_organization.py`:
   - All **16 reachable seven-site goals** (4 active nodes + 3 active tree
     edges) are enumerated with sorted-cost ordering (finite recovery costs
     ascending, `unrecoverable` last; componentwise comparison with finite <
     unrecoverable). Selected witness profile
     `[1,1,1,3,3,3,unrecoverable]` (goal `[1,1,1,1,1,0,0,1,0,1]`, edges
     `{01,12,23}`); **10 strictly worse, 6 equal, 0 better, 0 incomparable**;
     **worst `[1,2,2,3,3,3,unrecoverable]` at active edges `{03,13,23}`**
     (goal `[1,1,1,1,0,0,1,0,1,1]`, `worst_profile_goal_count=1`).
     Sorted-profile histogram: `{1,1,1,3,3,3,unrecoverable:6;
     1,1,2,3,3,3,unrecoverable:9; 1,2,2,3,3,3,unrecoverable:1}`. The 16
     seven-site goals comprise 112 damage cases `{1:37, 2:11, 3:48,
     unrecoverable:16}`, 0 cost-0 cases, one unrecoverable node-0 disruption
     each.
   - **38-goal scope distinct:** the 16 seven-site goals are a strict subset of
     38 reachable goal states (edge-count distribution `{3:16,4:15,5:6,6:1}`);
     the other **22 extra-edge goals** comprise 184 cases `{0:84,1:59,2:7,
     3:12,unrecoverable:22}`. All **84 cost-0 cases** are in the extra-edge
     goals; **0 cost-0 cases** are among the 16 tree goals.
   - Preserved selected 7-site **3/3/1** profile and exhaustive **296-case**
     histogram over 38 goals: `{0:84,1:96,2:18,3:60,unrecoverable:38}`; all 38
     unrecoverable are `disrupt_node_0`; max recoverable 3;
     `all_recover_in_1=false`.
   - **Exhaustive per-goal profiles CAN be strictly worse than the selected
     witness**; `exhaustive_recovery_not_harsher_claim_refuted=true` and
     `exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness=
     true`; earlier not-harsher claim false.
2. **Identical recovery counts do not imply identical repair actions —
   CORRECTED.** Prior `cross_family.py:1053-1056` generalized the selected
   path's repair actions to all optimal endpoints; that text is removed and
   refuted. Current `all_optimal_goal_endpoints_recovery(4)`: **6 distinct
   optimal endpoints from 142 optimal words** (word counts 1,6,15,15,15,90),
   all with the same **3/3/1 count profile** (`profile_deviations=0`), **but 6
   distinct repair-action mappings**
   (`all_endpoints_share_identical_repair_actions=false`,
   `repair_actions_depend_on_active_edge_topology=true`,
   `distinct_repair_action_mapping_count=6`). Endpoint active edge sets:
   `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
   `{01,02,03}`. For `{01,02,03}`, `disrupt_node_2` repairs in 1 event via
   **`activate_02`** while **`activate_12` is disabled** (`e12` off; enabled
   activates after disruption `[activate_01, activate_02, activate_03]`);
   selected path `{01,12,23}` repairs `disrupt_node_2` via **`activate_12`**.
   Per-endpoint records retain active edge set, full sorted profile/cost
   histogram, `repair_actions_by_damage_event`, `explicit_repair_actions` and
   `node2_disruption_repair_evidence`. Do not generalize selected-witness
   repair actions.
3. **Dead-end counts need qualification — CORRECTED.** Prior fourth-rework
   `report.md:636` reported five same-length dead-end words unqualified. Exact
   path6 length-6 enumeration: **160 total enabled disruption-free words**;
   **all 160 terminal without any enabled non-disruption action** (nonterminal
   0); **125 goal-failing**; **35 goal-reaching**; **32 endpoints x 5 words**;
   **7 goal endpoints**; **only 5 end entirely in scaffolds** (subset of the
   125 failing / 160 terminal). Structure histogram: `scaffold=6,role=0:5`;
   `5/1:25`; `4/2:50`; `3/3:50`; `2/4:25`; `1/5:5`. Prior length-5 counts
   preserved: path6 **80 total / 10 goal / 70 fail**; cycle6 **26/256**; star6
   **0/1920**; grid2x3 **172/1040**. Legal six-event dead-end witness
   `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`,
   `enabled_non_disruption_actions=[]`, `enabled_all_actions=
   [disrupt_0..disrupt_5]`, remains valid; its 5 all-scaffold words are the
   qualified subset.

## Prior fourth-auditor rejection findings (preserved and corrected above)

1. **Adaptive recovery interpretation corrected (RESOLVED / REFUTED).** Prior
   one-step and harsher-than-selected claims were false; current selected
   witness 7-site 3/3/1 (3 cost-1, 3 cost-3, 1 irrecoverable node-0), node 0
   irrecoverability argument over 512 node-0-inactive states. Exhaustive
   1024/38/296 histogram preserved. The fourth-rework statement that
   exhaustive recovery is not harsher than selected at per-goal level is now
   also refuted by the fifth-auditor seven-site comparison (10/16 strictly
   worse, 6 equal, 0 better; worst `[1,2,2,3,3,3,unrecoverable]` at
   `{03,13,23}`). A/B/C distinction: A selected witness 5 sites all cost 1,
   all-reachable path 137/25 (20 cost0,117 cost1), cycle 240/44 (36,204),
   grid2x3 294/54 (44,250), star 0/vacuous, `all_recover_in_1=true`
   nonvacuous; B selected witness 5 sites all cost 1, path6 all-reachable
   560/105 (120 cost0, 387 cost1, 53 >1 max 3, 0 unrecoverable), cycle
   610/34 >1, star 610/114, grid2x3 660/20, all max 3,
   `all_recover_in_1=false`; C selected/all-optimal 3/3/1 counts with 6
   distinct repair-action mappings, seven-site 10/16 worse, exhaustive 38/296
   as above. Recovery is to any goal-predicate state, not exact restoration.
2. **Scheduling dependence disposed as boundary (RESOLVED, now length-6
   qualified).** `generational_organization.scheduling_dependence_study()` and
   `cross_family.scheduling_dependence`/`carried_question_dispositions`:
   length-5 path6 80/10/70, cycle 26/256, star 0/1920, grid2x3 172/1040;
   length-6 exact path6 160 total/160 terminal without disruption/125
   goal-failing/35 goal-reaching/32 endpoints x 5 words/7 goal endpoints/5
   all-scaffold dead ends as subset; dead-end witness preserved;
   `existence_vs_schedule_independence`: `existential_local_formation=true`,
   `schedule_independent_organization=false`,
   `schedule_independence_claim_refuted=true`; carried question
   `dispositioned_boundary_schedule_dependence`; frozen prior file untouched.
   Cross-family counts **12 shared principles, 11 counterexamples, 7 tension
   entries** (`tensions_resolved_scoped`: `autonomous_vs_supplied`,
   `cumulative_not_isolated`, `intact_prevented_removed`, `physical_lifts`,
   `rules_topology_representation_scale`, `scheduling_dependence_boundary`,
   `universal_necessity`).
3. **Verification descriptions match implementation (RESOLVED, preserved).**
   A/B all-reachable recovery: exact multi-source reverse BFS all cases;
   forward BFS selected `example_gt1_witnesses` only (A 0, B 5;
   `exhaustive_forward_bfs_all_cases=false`) plus selected-witness final-state
   BFS. C: reverse BFS all 296 cases plus exhaustive forward-BFS confirmation
   all 296 (258 recoverable + 38 unrecoverable, 0 discrepancies,
   `exhaustive_forward_bfs_all_cases=true`,
   `forward_bfs_independent_check.passed=true`); selected endpoint (7 cases)
   and all 6 optimal endpoints (42 site cases) exact forward BFS per site.
   `cross_family.recovery_verification_method` states A/B reverse BFS all
   cases + selected forward-BFS only, C reverse BFS all + exhaustive
   forward-BFS all, and "No exhaustive independent forward-BFS across all
   families is claimed." No note claims exhaustive independent forward-BFS
   across all families.

## Prior third-auditor rejection findings (preserved unchanged)

1. **Vacuous condensation proof — RESOLVED (preserved).** Concrete
   `CondRuleTag`/`condRule`/`CondAdmissible` matching
   `resource_condensation.py`; `constantCatEvent_not_admissible`;
   `condRule_structure_write`/`admissible_structure_write_primed_or_neighbor`;
   `condensation_priming_lower_bound` with initial `{VAC,RAW}`, all word
   events admissible, `k>=1` final structure sites -> `k+1<=word.length`;
   nonvacuity/tightness witnesses `cond_rule_examples`, `cond_run_witness`
   (`[RAW,VAC,RAW,VAC,VAC,VAC]` + `[gather_1,condense_1,grow_catalyst_2,
   organize_0]` -> `[ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structures),
   `cond_admissible_witness`, `cond_init_witness`,
   `cond_disrupt_run_witness`, `condensation_witness_lower_bound 3+1<=4`.
2. **Adaptive proof cannot instantiate binary model — RESOLVED (preserved).**
   Site-indexed `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
   `Nnodes`/`Nedges`, initial node-active <=1 and no edge-active, final all
   `Nnodes` and >=`Nnodes.card-1` edge-active in `Nedges` ->
   `2*(Nnodes.card-1)<=length`; binary Bool n=4 10-site witness with `adaInit`
   node0 only, 6-event `adaWord`, decide-proved premises, tight
   `2*(4-1)<=6`, `ada_witness_counts`.
3. **Representation claim contradicted — CORRECTED (preserved).** Site-local
   richer node-colour encoding 4 sites alphabets 2/4/8/16, 22 actions, all
   22,528 state/action pairs match baseline (enabled 12,544/disabled 9,984, 0
   discrepancies, histogram `{0:5888,1:6656}`, max 1, goal discrepancies 0,
   bijection true, encoded intact min 6 same witness). Separate edge-register
   sites not intrinsically necessary; earlier impossibility claim refuted.
   `potential_interaction_structure=all_pairs_complete_supplied` is supplied;
   active links/topology emergent (initial active links `[]`); no claim fixed
   graph topology/rule-index fully absent.
4. **Adaptive recovery boundary — ADDED (preserved; fifth-rework
   interpretation corrected above).** All-reachable C 1024/38/296 histogram
   `{0:84,1:96,2:18,3:60,unrecoverable:38}`, all 38 node-0; A/B cross-family
   comparison; seven-site 16 goals 10 worse/6 equal/0 better; 6 distinct
   endpoint action mappings; no universal repair or not-harsher claim.

## Prior second-auditor rework items (preserved)

- **Orientation — RETAINED with ninth-auditor remediation section.**
  `orientation.md` preserves the rewritten fifth-rework pre-work record citing
  `DIRECTION.md` and retaining the five required points, and adds the
  ninth-auditor remediation orientation/disposition by orientation-compliant
  session `d72eb1e1`.
- **Distinct approaches — RETAINED with representation qualification.** A
  role-catalyzed generational scaffold/role and C adaptive topology-register
  network are distinct candidates from the specific A/B baseline rule families;
  C's substantive structure is causal-accessibility enablement by autonomously
  formed active links, not intrinsic separate-register necessity; B is
  `cost_model_boundary_delayed_projection`
  (`independent_organizational_mechanism=false`), projection evidence
  983/1217/1296/1296 states, 6661/8866/8788/9828 projected edges, extra
  catalyze 623/756/709/733, 28 profiles (27 nonempty) each +1, goal 6 vs 5.
- **Recovery overstated — RESOLVED and corrected.** Selected-witness fields are
  witness-relative; all-reachable fields exact reverse BFS; A <=1 (star
  vacuous), B path6 560/105 (387 cost1, 53 >1 max3, 120 cost0, 0
  unrecoverable; cycle 610/34, star 610/114, grid660/20, max3,
  `all_recover_in_1=false`), C 296/38 with 96 cost1, 18 cost2, 60 cost3, 38
  irrecoverable node-0, selected/all-optimal 3/3/1 counts but 6 distinct
  repair-action mappings, seven-site 10/16 strictly worse; no universal repair
  or not-harsher claim. Verification scopes as above.
- **Formalization gap — RESOLVED for five exact declarations.** Lean file
  unchanged sha256 `9764ee33...`; `theorem_map.tsv` five exact rows unchanged;
  results summary records all five names; fifth-rework final Lean compile and
  axiom probe re-run PASS rc0 (all five theorems and witnesses on allowed
  axioms only; forbidden tokens []).
- **Numerical inconsistency — RESOLVED.** Equal-cost savings A one (4/6 vs
  5/7), B two (4/7 vs 6/9), C one (5/7 vs 6/8); no-op totals 7/9/8 equal
  removed totals.

## Prior first-auditor and reviewer corrections (preserved)

- Checker preservation allowlist strict baseline restored by ninth-auditor
  remediation: baseline `5277dc49` frozen prior trees/root claims remain
  byte-identical. Only the AO Dialectic Stage-1 prefixes
  (`experiments/autonomous_organization/dialectic/`,
  `notes/autonomous_organization/dialectic/`) and the exact mandatory discovery
  note `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
  may be new/changed; any other tracked or `.pi` path (including successor
  paths) is rejected. The `017728eb` successor allowlist extension and its
  notes wording are removed/superseded; no operator acceptance is claimed.
  Final checker runs from repository root and `/tmp`: overall PASS, `errors=[]`
  on both; Lean compile rc0, axioms all five allowed, strict baseline
  preserved.
- Star obstruction retained: no 4-vertex simple path; legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3
  `[1,0,3]`, chain4 None; count-only 5.
- Grid no-catalyze boundary retained: grid2x3 5 events without catalysis
  (`nucleate_1,grow_0,grow_3,role_2,role_4`, chain `[2,1,4,3]`); path6
  no-catalyze 7 vs 5 is separate cost saving.
- Equal-cost controls retained: A 4/6 vs 5/7, B 4/7 vs 6/9, C 5/7 vs 6/8;
  matched budgets 6/7/7 true/false; no-op 7/9/8.
- Condensation organize rule retained: old states 0/1/2, raw 1 permitted,
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, disabled if raw
  organize forbidden, 141/189 schedules use it.
- Corrected generational scale law retained: `max(L,5)`/`n>=max(L,5)`, 24/24
  optimal, exact n6 BFS L4=5/L6=6, counterexamples L6n8/L8n9/L4n5.
- Direct cross-family synthesis retained and refreshed: direct
  `cross_family.build_study()==raw.cross_family`; 12 shared, 11
  counterexamples, 7 tensions; `recovery_verification_method` and
  `carried_question_dispositions` present; corrected `prior_interpretation_
  refuted`/`refuted_prior_interpretations` fields.

## Carried question disposition (explicit)

| source | carried question | disposition | future redirect |
|---|---|---|---|
| `notes/autonomous_organization/discoveries.md:34-36` | Whether local self-assembly + cumulative role/scaffold growth transfers to asynchronous concurrent scheduling, adaptive graph topologies and resource-constrained distributed systems; planned next work under revised agenda. | `dispositioned_boundary_schedule_dependence`: Stage-1 exact results establish existential local formation under some legal schedules, not schedule-independent organization; schedule independence refuted by path6 10/80 length-5 goal-word count and by the exact length-6 enumeration (160/160 terminal without disruption, 125 goal-failing, 35 goal-reaching, 32 endpoints x 5 words, 7 goal endpoints, only 5 all-scaffold dead ends as subset). `schedule_independent_claim_refuted=true`. | Quantify schedule dependence (fractions/conditions of schedules that reach goal; dead-end avoidance; schedule-robust organization), and separately treat adaptive graph topologies and resource-constrained distributed systems as next-stage work. |

The frozen prior `notes/autonomous_organization/discoveries.md` file was not
edited; the disposition is recorded in current Stage-1 code/data/notes.

## Agenda and seed dispositions

- **Autonomous formation without supply/install — QUALIFIED IN DECLARED
  WORLDS.** A starts from raw monomers; C starts with only node 0 active and all
  edge registers off; B data kept as delayed projection boundary. C declares
  all-pairs complete potential interaction index as supplied specialization;
  active links/topology emergent; no claim fixed graph topology/rule-index
  fully absent.
- **Intact/prevented/removed with equal-cost controls — RESOLVED with
  boundaries.** A path/cycle/grid2x3 intact 5, prevented unreachable, removed
  total 7, matched budget 5 fails; C n=4 intact 6, prevented unreachable,
  removed total 8; B intact 6, prevented unreachable, removed 9; equal-cost
  saves 1/2/1, matched-budget true/false, no-op 7/9/8; star generational
  boundary recorded.
- **Cumulative organization (not static/noisy/isolated) — RESOLVED in scope.**
  A path growth 0->5 strictly cumulative ending alternating chain `[1,2,3,4]`;
  C active node+edge counts 1->7 strictly cumulative, final connected spanning
  goal; B data retained as delayed projection. Recovery qualified by exact
  A/B/C all-reachable boundaries (A <=1; B >1; C 38 irrecoverable/60 cost3;
  selected/all-optimal C 3/3/1 counts but 6 distinct repair-action mappings;
  seven-site 10/16 profiles strictly worse than selected; 38-goal set distinct
  with 22 extra-edge goals/84 cost0 cases).
- **Genuinely distinct mechanisms — RESOLVED with qualified representation.**
  A and C independent candidates distinct from specific baseline rule families;
  C node-colour encoding equivalent (22,528 pairs), separate edge registers not
  intrinsically necessary; B not counted as independent mechanism.
- **Rule/topology/representation/scale — PARTIALLY SCOPED.** Generational
  variants/topology/relabeling/max(L,5); condensation variants/topology/189
  k+r+1 schedules/raw-organize; adaptive bond/activate disabled, oriented-bond
  boundary, connectivity counterexample, scale n=4..7 2(n-1), exact n4/n5 BFS,
  node-colour equivalence, supplied potential index vs emergent links; general
  all-rule/infinite/stochastic claims open.
- **Scheduling dependence — FIFTH-REWORK QUALIFIED BOUNDARY.** Path6 10/80
  length-5 goal words; cycle 26/256; star 0/1920; grid2x3 172/1040; exact
  length-6 path6 enumeration 160 total/160 terminal without disruption/125
  goal-failing/35 goal-reaching/32 endpoints x 5 words/7 goal endpoints/5
  all-scaffold dead ends as subset; dead-end witness with enabled
  non-disruption actions `[]`; `existential_local_formation=true`,
  `schedule_independent_organization=false`; carried scheduling question
  dispositioned and redirected to quantification.
- **Lean necessity — RESOLVED for five declarations, SCOPED.** All five
  compile/axiom-check (prior rework; Lean unchanged); condensation concrete
  admissible rules + witnesses; adaptive site-indexed predicates + binary
  witness; family-specific transition rules beyond concrete admissible
  rules/site-indexed spanning remain carried by exact BFS/counterexamples.
- **Counterexamples — RECORDED (11 in cross-family).** Generational star path
  obstruction, grid no-catalyze adjacency, path6 no-catalyze 7, no-grow/role-
  only 5, L6n8/L8n9/L4n5 scale refutations; condensation threshold1/3,
  no-grow, no-organize, raw-organize boundary, preserved parent direct_raw
  cited AA-06/autonomy_worlds.py:275-282; adaptive bond/activate disabled,
  oriented-bond, connectivity counterexample, disruption-erases-edge, separate
  edge registers not intrinsically necessary, adaptive node-0 irrecoverable,
  adaptive bridge-edge cost-3 (with six distinct endpoint action mappings and
  seven-site 10/16 worse); scheduling path6 10/80 and all-scaffold dead end
  (qualified by exact length-6 160/160 terminal, 125 failing).
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, curvature, quantum, gravity, agency or selection claim; finite
  deterministic local-event worlds only; low-diameter topology not equated with
  dimension.
- **No single scalar / success criteria — RESOLVED in scope.** Cumulative
  growth, alternating chain, connected spanning goal, equal-cost structural
  controls, causal accessibility, exact A/B/C recovery boundaries (including
  per-goal seven-site profiles and endpoint-specific repair actions) and
  schedule-dependence boundary prevent static/noisy/prefix-cost/count-only/
  single-schedule/selected-witness proxies; counts of probes/schedules/
  theorems/tests are scaffolding.
- **Final gate state — COMPLETED by ninth-auditor remediation, all PASS.**
  Code/data/visualizations were produced earlier by implementation worker;
  verifier/tests refreshed by verifier worker. Orientation-compliant session
  `d72eb1e1` regenerated `manifest.json` over all 30 required Stage-1
  artifacts with `claim_count=11`, current `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
  theorem names and tamper floor `{"total":1252,"categories":16}`. Current
  gate files: `verifier.py` `266d8840...` (620872), `test_stage1_contract.py`
  `e4ba3410...` (119783), `check_stage1.py` `36706b48...` (25341). Validation:
  `verifier.py --json` PASS rc0 30 checks/0 errors/1252 probes/16 categories/0
  failures; `pytest -q test_stage1_contract.py` 11 passed (425.73s);
  `visualize.py --check --json` ok=true/3 SVGs/errors=[]; `check_stage1.py
  --json` overall PASS `errors=[]` from repository root and `/tmp` (Lean
  compile+axioms rc0, all five theorems allowed axioms only; baseline
  `5277dc49` frozen prior trees/root claims byte-identical, only AO dialectic
  prefixes + exact discovery note allowed). Historical fourth-rework gates
  (verifier 27 checks/0 errors/1080 probes/15 categories; pytest 10 passed;
  checker PASS root and `/tmp`; manifest 30 files) and the fifth-rework
  final-gates output from noncompliant `404df630` are superseded/historical
  only. The strict allowlist rejects successor paths; no successor exemption
  remains.

## Historical branch files written by ninth-auditor remediation (archival only; superseded by replacement)

Orientation-compliant session `d72eb1e1` wrote
`experiments/autonomous_organization/dialectic/stage1/{check_stage1.py,
manifest.json}`, `notes/autonomous_organization/dialectic/stage1/{orientation.md,
ORIENTATION_EVIDENCE.md,report.md,STATUS.md,evidence_record.md,dispositions.md,
discoveries.md,ASSUMPTIONS.md,claims.tsv}` and
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`;
`theorem_map.tsv` (unchanged five rows) was retained unchanged. No code, data,
Lean, visualizations, verifier, tests or prior files were edited. Fresh final
gates PASS from repository root and `/tmp` (verifier 30 checks/1252 probes/16
categories/0 errors/0 failures; pytest 11 passed in 425.73s; visualize ok 3
SVGs; checker PASS `errors=[]` both dirs; Lean compile+axioms rc0); no operator
acceptance is claimed.
