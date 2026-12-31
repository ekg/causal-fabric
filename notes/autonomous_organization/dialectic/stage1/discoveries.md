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

# Stage 1 Discoveries — Autonomous Organization Dialectic (fifth auditor rework)

**Replacement status.** Scientific discoveries below are preserved unchanged;
historical branch provenance/gates in the body are archival only and not relied
upon; replacement final gates, manifest values and provenance are authoritative
in the replacement final-validation section of `STATUS.md`,
`REPLACEMENT_PROVENANCE.md`, and `ORIENTATION_EVIDENCE.md`.

Run `d-20261231T092855-86b69918`, stage 1. Concrete corrected facts,
measurements, files and open questions for the fifth-auditor rework.
Governing vision: `DIRECTION.md`. The mandatory discovery note is
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
Read in full before this rework: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, the
fifth-auditor rejection in run.json, the rewritten fifth-rework
`orientation.md`, and current code/data/Lean/notes.

## Findings

- **Fifth-auditor blockers addressed.** Commit `e8982037` was disapproved at
  `2026-12-31T15:59:54.828Z` (auditId
  `7b75fa8e-5356-4a16-9526-10372bd5f935`). The auditor reproduced both data
  files byte-for-byte, verified the Lean proofs and independent verifier, and
  confirmed baseline preservation, but found three interpretation errors; all
  three are corrected in current code/data/notes.
  - **Adaptive recovery overstated opposite — corrected/refuted.** The prior
    fourth-rework claim that exhaustive recovery is not harsher than the
    selected witness at the per-goal profile level is false and removed/
    refuted; no not-harsher claim remains. `selected_witness_damage_recovery(4)`
    for selected endpoint `[1,1,1,1,1,0,0,1,0,1]`: 7 active structure sites
    (nodes 0-3; edges 01,12,23 at sites 4,7,9), 3 cost-1 repairs
    (`disrupt_node_1` -> `activate_01`, `disrupt_node_2` -> `activate_12`,
    `disrupt_node_3` -> `activate_23`), 3 cost-3 repairs (`disrupt_edge_01` ->
    `disrupt_node_1,bond_01,activate_01`; `disrupt_edge_12` ->
    `disrupt_node_2,bond_02,activate_02`; `disrupt_edge_23` ->
    `disrupt_node_3,bond_03,activate_03`), 1 irrecoverable `disrupt_node_0` ->
    `[0,1,1,1,1,0,0,1,0,1]`; sorted profile
    `[1,1,1,3,3,3,unrecoverable]`; profile `cost1=3,cost3=3,unrecoverable=1`;
    not one-step. **Exact enumeration of all 16 reachable seven-site goals**
    (4 nodes + 3 tree edges) with sorted-cost ordering (finite costs ascending,
    unrecoverable last): selected profile
    `[1,1,1,3,3,3,unrecoverable]`; **10 of 16 strictly worse, 6 equal, 0
    better, 0 incomparable**; **worst `[1,2,2,3,3,3,unrecoverable]` at active
    edges `{03,13,23}`** (goal `[1,1,1,1,0,0,1,0,1,1]`, one such goal);
    sorted-profile histogram `{1,1,1,3,3,3,unrecoverable:6;
    1,1,2,3,3,3,unrecoverable:9; 1,2,2,3,3,3,unrecoverable:1}`; 112 seven-site
    damage cases `{1:37,2:11,3:48,unrecoverable:16}`, 0 cost-0 cases. **The
    38-goal set is distinct:** 22 extra-edge goals (4/5/6 active edges,
    distribution `{3:16,4:15,5:6,6:1}`) account for 184 cases
    `{0:84,1:59,2:7,3:12,unrecoverable:22}`; all 84 cost-0 cases are there,
    0 among the 16 tree goals. All-reachable 296-case histogram preserved:
    `{0:84,1:96,2:18,3:60,unrecoverable:38}`, all 38 unrecoverable node-0; max
    recoverable 3; `all_recover_in_1=false`. **Exhaustive per-goal profiles
    CAN be strictly worse than the selected witness; no not-harsher claim.**
    The 16-row sorted-profile enumeration is recorded in `report.md` and
    `evidence_record.md`.
  - **Identical counts do not imply identical actions — corrected.**
    `all_optimal_goal_endpoints_recovery(4)`: **6 distinct optimal endpoints
    from 142 optimal words** (word counts 1,6,15,15,15,90), all with the same
    **3/3/1 count profile** (`profile_deviations=0`), **but 6 distinct
    repair-action mappings** (`all_endpoints_share_identical_repair_actions=
    false`, `repair_actions_depend_on_active_edge_topology=true`,
    `distinct_repair_action_mapping_count=6`). Endpoint active edge sets:
    `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
    `{01,02,03}`. For active edges `{01,02,03}`, `disrupt_node_2` repairs in 1
    event with **`activate_02`** while **`activate_12` is disabled** (`e12`
    off); selected path `{01,12,23}` uses **`activate_12`**. Per-endpoint
    records hold active edge set, full sorted profile/cost histogram,
    `repair_actions_by_damage_event`, `explicit_repair_actions` and
    `node2_disruption_repair_evidence`. The prior `cross_family.py:1053-1056`
    generalization is removed/refuted; do not generalize selected-witness
    repair actions.
  - **Dead-end counts qualified — corrected.** Exact path6 length-6
    enumeration: **160 total enabled disruption-free words**; **all 160
    terminal without any enabled non-disruption action** (nonterminal 0);
    **125 goal-failing**; **35 goal-reaching**; **32 endpoints x 5 words**;
    **7 goal endpoints**; **only 5 end entirely in scaffolds** (subset of the
    125 failing / 160 terminal). Structure histogram: `scaffold=6,role=0:5`;
    `5/1:25`; `4/2:50`; `3/3:50`; `2/4:25`; `1/5:5`. Prior length-5 counts
    preserved: path6 80 total/10 goal/70 fail; cycle6 26/256; star6 0/1920;
    grid2x3 172/1040. Legal six-event dead-end witness
    `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]` with
    `enabled_non_disruption_actions=[]` and `enabled_all_actions=
    [disrupt_0..disrupt_5]` remains valid; its five all-scaffold words are the
    qualified subset. `existence_vs_schedule_independence`:
    `existential_local_formation=true`,
    `schedule_independent_organization=false`,
    `schedule_independence_claim_refuted=true`; carried question
    `dispositioned_boundary_schedule_dependence` (frozen prior file
    untouched).
- **Prior third/fourth-rework corrections preserved.** Admissible concrete
  condensation Lean semantics: `CondRuleTag` (`gather (threshold)`,
  `condense (threshold)`, `growCatalyst`, `organize`, `disrupt`), exact
  `condRule` matching `resource_condensation.py`, `CondAdmissible e := exists
  tag, e.rule = condRule tag`, `constantCatEvent_not_admissible` excluding the
  constant no-read `CAT` writer, `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`,
  `condensation_priming_lower_bound` (initial `{VAC,RAW}`, every word event
  admissible, `k>=1` final structure sites -> `k+1<=word.length`), witnesses
  `cond_rule_examples`, `cond_run_witness` path6
  `[RAW,VAC,RAW,VAC,VAC,VAC]` + `[gather_1,condense_1,grow_catalyst_2,
  organize_0]` -> `[ROLE,CAT,CAT,VAC,VAC,VAC]` (3 structures),
  `cond_admissible_witness`, `cond_init_witness`,
  `cond_disrupt_run_witness`, tight `condensation_witness_lower_bound
  (3+1<=4)`. Site-indexed adaptive theorem/binary witness:
  `adaptive_topology_spanning_lower_bound` with `nodeActive edgeActive : Fin
  nsites -> Q -> Bool`, disjoint `Nnodes`/`Nedges`, initial node-active<=1 and
  no edge-active, final all `Nnodes` and >=`Nnodes.card-1` edge-active ->
  `2*(Nnodes.card-1)<=word.length`; binary n=4 10-site witness `adaInit` node0
  only, `adaWord` `bond_01,activate_01,bond_12,activate_12,bond_23,
  activate_23`, decide premises, tight `2*(4-1)<=6`, `ada_witness_counts` 4
  nodes/3 edges/6 events. Richer node-colour encoding equivalence: 4
  node-colour sites alphabets 2/4/8/16, 22 actions, all
  `1024*22=22,528` state/action pairs match (enabled 12,544/disabled 9,984, 0
  discrepancies, changed histogram `{0:5888,1:6656}`, max1, goal discrepancies
  0, bijection true, encoded intact min6 same witness); separate edge-register
  sites not intrinsically necessary; earlier impossibility claim refuted.
  Supplied all-pairs potential interaction (`all_pairs_complete_supplied`)
  vs emergent active links (initial active links `[]`); no claim fixed graph
  topology/rule-index fully absent. Condensation cost boundary: classified
  `cost_model_boundary_delayed_projection` (independent false), projection
  VAC0->0, RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3; projected reachable states
  983/1217/1296/1296 path/cycle/star/grid, projected edges equal generational
  no-catalyze exactly 6661/8866/8788/9828, full generational extra catalyze
  edges 623/756/709/733, 28 profiles (27 nonempty) each +1, goal6 vs count-only
  5. Equal-cost savings A one (4/6 vs 5/7, matched6, no-op7), B two (4/7 vs
  6/9, matched7, no-op9), C one (5/7 vs 6/8, matched7, no-op8). Star6 no
  4-vertex simple path (count-only5; legal role-scaffold adjacency witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3
  `[1,0,3]`, chain4 None); grid2x3 no-catalyze 5 (`nucleate_1,grow_0,grow_3,
  role_2,role_4`, chain `[2,1,4,3]`); path6 no_catalyze7/no_grow5/
  role_scaffold_only5; symbolic relabeling invariant; scale `max(L,5)`/
  `n>=max(L,5)` 24/24 optimal, exact n6 BFS L4=5/L6=6, refutations
  L6n8/L8n9/L4n5; condensation organize old `[0,1,2]` raw permitted witness
  `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189 schedules use
  it, 189/189 optimal `k+r+1`, exact n6 BFS 2,3,4,5,6. Family C core: n=4
  1024 reachable states, intact6 witness, growth counts 1..7, prevented
  unreachable states1, removed8, bond_disabled2, activate_disabled16, initial
  node3 states2, causal accessibility initial activates [], bonds 01,02,03,
  no-bond states2 max1 node, zero-edge states16 no activate, connectivity
  counterexample `[1,1,1,1,1,1,0,1,0,0]`, scale n4..7 6/8/10/12, exact BFS n4
  min6 (155 explored)/n5 min8 (2048 explored), lower bound 2(n-1). Recovery
  A/B/C boundaries as above (A <=1, B >1 max3, C selected/all-optimal 3/3/1
  counts with 6 distinct repair-action mappings, seven-site 10/16 strictly
  worse, exhaustive 38 goals/296 cases with 38 irrecoverable/60 cost3).
  Verification-method honesty preserved: A/B reverse-BFS all cases plus
  forward-BFS selected examples only (A 0, B 5, `exhaustive_forward_bfs_all_
  cases=false`), C reverse-BFS all 296 plus exhaustive forward-BFS all 296
  (258+38, 0 discrepancies, `exhaustive_forward_bfs_all_cases=true`).
- **Data/verification observed in this fifth rework.** raw sha256
  `152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018`
  (1279451 bytes), results sha256
  `dcfb7d10c851b7d588d5990d02a21f1dbf4ff3caa9c4aabc3b8d7dde70198d84`
  (895474 bytes); `results.data_files.raw.json` matches raw; summary records
  all five Lean names and 12 shared/11 counterexamples/7 tensions fields.
  Direct recomputations all equal raw: selected recovery (0.27s), all optimal
  endpoints (8.57s), all reachable (0.26s), scheduling (0.05s), cross_family
  build (12.34s). `visualize.py --check --json` rc0 `ok=true`, 3 SVGs,
  `errors=[]`, raw sha `152adab0...`, semantics `361c74f1...`, metadata
  `58f5ba3f...`. Lean source unchanged (`9764ee33...`); fifth-rework final
  re-run PASS rc0 (Lean compile and axiom probe): `first_writer_necessity` on
  `[propext, Quot.sound]`; other four on `[propext, Classical.choice,
  Quot.sound]`; forbidden tokens `[]`; all witnesses allowed axioms only.
  **Ninth-auditor remediation final gates all PASS (observed by
  orientation-compliant session `d72eb1e1`):** `verifier.py --json` rc0 status
  PASS, 30 checks, 0 errors, 1252 tamper probes across 16 categories, 0
  failures; `pytest -q test_stage1_contract.py` 11 passed in 425.73s;
  `visualize.py --check --json` rc0 `ok=true`, 3 SVGs, `errors=[]`;
  `check_stage1.py --json` overall PASS `errors=[]` from repository root and
  `/tmp` (Lean compile rc0, axiom probe rc0, preservation baseline `5277dc49`
  prior trees/root claims byte-identical, only AO dialectic prefixes + exact
  discovery note allowed); `manifest.json` regenerated over 30 required
  Stage-1 artifacts with exact sha256, `claim_count=11`, current
  `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
  Lean theorem names and tamper floor `{"total":1252,"categories":16}`.
  Historical fourth-rework gates (verifier PASS 27 checks/1080 probes/15
  categories; pytest 10 passed; checker PASS root and `/tmp`) are lineage
  only; the fifth-rework final-gates output from noncompliant `404df630` is
  superseded and not relied upon.
- **Ninth-auditor remediation of preservation and orientation compliance.**
  `check_stage1.py` was reverted to the strict baseline allowlist (only AO
  Dialectic Stage-1 prefixes `experiments/autonomous_organization/dialectic/`
  and `notes/autonomous_organization/dialectic/`, plus the exact mandatory
  discovery note `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`);
  baseline `5277dc49` frozen prior trees/root claims remain byte-identical and
  every other tracked or `.pi` path (including successor paths) is rejected.
  The retained `017728eb` successor allowlist/notes wording and `404df630`
  manifest/note sync are removed/superseded by the orientation-compliant
  session `d72eb1e1` (mandatory reads completed 20:18:03Z before prior notes);
  no operator acceptance is claimed. Helper checks: `_path_allowed` false for
  `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, `manuscript_spontaneous_organization.md`,
  `notes/spontaneous_organization/...`, `experiments/spontaneous_organization/...`
  and prior tracked paths; actual `_preservation_errors` `[]`; `py_compile`
  passed. Orientation evidence (including the historical initial-pass timing
  and removal of noncompliant work) is recorded in `ORIENTATION_EVIDENCE.md`
  and `orientation.md`; all fifth-rework scientific counts and claims are
  unchanged, and the `{n-2,n-1}` adaptive schedule and 741-word discovery note
  are preserved.
- **Prior art (context only; no novelty claim).** Hordijk/Hein/Steel (2010,
  *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F/RAF
  definitions (necessary not sufficient for life); Gravner/Griffeath (1998,
  *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq.
  (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6). Primary sources
  fetched/read directly in earlier rework; no direct prior art matching this
  finite construction found.

## Surprises

- **The exhaustive per-goal adaptive profiles can be strictly worse than the
  selected witness, reversing the fourth-rework claim.** The selected optimal
  endpoint has 3 cost-1, 3 cost-3 and 1 irrecoverable node-0 disruption
  (3/3/1), but among the 16 reachable seven-site goals 10 have strictly worse
  sorted profiles (6 equal, 0 better), with worst
  `[1,2,2,3,3,3,unrecoverable]` at edges `{03,13,23}`. The all-reachable
  38-goal set is a different scope containing 22 extra-edge goals and all 84
  cost-0 cases; there are 0 cost-0 cases among the 16 tree goals. Selected-
  witness counts cannot bound other goals.
- **Identical 3/3/1 counts across all 6 optimal endpoints do not imply
  identical repair actions.** The endpoints have 6 distinct repair-action
  mappings; active edges `{01,02,03}` need `activate_02` for node-2 disruption
  while `activate_12` is disabled (`e12` off), whereas selected path edges
  `{01,12,23}` use `activate_12`. Selected-witness repair actions do not
  generalize.
- **The five all-scaffold dead-end words are a small subset of the exact
  length-6 terminal/failing words.** All 160 enabled disruption-free six-event
  path6 words are terminal without any enabled non-disruption action; 125 fail
  the organization goal, 35 reach it, with 32 endpoints x 5 words, 7 goal
  endpoints and only 5 all-scaffold dead ends. Length-5 path6 counts remain
  10/80 goal words (70 fail); cycle 26/256, star 0/1920, grid2x3 172/1040.
- **Existential formation did not give schedule independence.** Only 10 of 80
  fully enabled disruption-free length-5 path6 schedules reach the alternating
  goal (70 fail), and the exact length-6 enumeration shows all 160 words
  terminal without disruption and 125 failing the goal. The results establish
  existential local formation under chosen schedules, not schedule-independent
  organization; the carried scheduling question is dispositioned as a boundary
  and future work should quantify schedule dependence.
- **The earlier impossibility representation claim was simply false.** A
  site-local richer node-colour encoding packing own activity plus incoming
  edge bits at target endpoints reproduces all 22,528 state/action pairs with
  0 discrepancies and max 1 node colour changed; separate edge-register sites
  are not intrinsically necessary. Its all-pairs potential interaction index is
  supplied; only active links/topology emerge.
- **Both new Lean theorems needed non-vacuous semantics.** The universal
  every-`LocalEvent` condensation premise admitted a constant no-read
  structure writer and became inconsistent; the value-only adaptive predicates
  could not distinguish binary node vs edge activity in a state containing both
  0 and 1. Concrete admissible rules and site-indexed predicates plus positive
  witnesses (`cond_run_witness`, `ada_witness_counts`) repair both (preserved).
- **Condensation is a delayed projection of the non-catalyze generational core**
  (one extra priming event per non-empty profile, exact transition relation
  after hiding unchanged transitions), not a second independent mechanism; the
  adaptive topology-register world is the distinct second mechanism candidate
  with explicit supplied-potential/emergent-link and representation scope.
- **Equal-cost effects differ across families (A one, B two, C one); star6 has
  role0 adjacent to newly catalyzed scaffold3 yet no 4-vertex alternating chain
  (no 4-vertex simple path); grid2x3 reaches alternating goal in 5 without
  catalysis; condensation raw-organize transition is pervasive (141/189
  schedules); old `L+1` scale law failed at L>=6, corrected to `max(L,5)`.**

## Open questions

- **Schedule-dependence quantification (redirect from carried scheduling
  question):** what fractions/conditions of legal schedules reach organized
  goals, how to avoid all-scaffold dead ends, and what makes organization
  robust to scheduling? Stage 1 establishes only existential local formation
  and refutes schedule-independent organization for these finite worlds
  (path6 length-5 10/80; length-6 160/160 terminal, 125 fail, 35 goal, 5
  all-scaffold subset).
- **Per-goal and per-endpoint recovery heterogeneity:** how general is the
  selected-witness vs exhaustive per-goal gap (10/16 seven-site profiles
  strictly worse; worst `[1,2,2,3,3,3,unrecoverable]`) and endpoint-specific
  repair-action dependence (6 distinct mappings despite identical 3/3/1
  counts)? What general conditions make recovery counts or actions uniform
  across optimal endpoints and reachable goals?
- Which structural necessities survive arbitrary local rule classes beyond the
  five Lean theorems (one-site-write first-writer/accumulation, two-value-
  predicate union, concrete admissible-rule condensation priming, site-indexed
  adaptive spanning)? General arbitrary-rule characterization remains open.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is there a general representation-invariance theorem for edge-register vs
  node-colour encodings? This encoding refutes intrinsic separate-register
  necessity for the declared adaptive world, but the general characterization
  is open.
- Are there universal repair rates? Explicitly no for studied B/C all-reachable
  cases and A star is vacuous; C's 38 irrecoverable node-0 disruptions, 60
  cost-3 bridge-edge repairs, 10/16 strictly worse seven-site per-goal
  profiles and 6 distinct endpoint action mappings remain rule-specific;
  general repair-law characterization open.
- Is alternation/generation (not merely counts or final adjacency) required for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar or count target?
- What other topology-register mechanisms and observer-relative discovery
  experiments test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All general/stochastic/infinite/
  physical lifts remain unclaimed.
