# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic,
fifth auditor rework. Notes:
`notes/autonomous_organization/dialectic/stage1/`. The independent auditor
disapproved commit `e8982037` at `2026-12-31T15:59:54.828Z` (auditId
`7b75fa8e-5356-4a16-9526-10372bd5f935`); the auditor reproduced both data files
byte-for-byte, verified the Lean proofs and independent verifier, and
confirmed baseline preservation, but found three interpretation errors, all
addressed in the current fifth-rework artifacts. Implementation worker updated
code/data/visualizations; the documentation worker wrote the permitted Stage-1
notes and this discovery note; the verifier worker refreshed `verifier.py` and
`test_stage1_contract.py`; the final-gates worker regenerated `manifest.json`
over all 30 required Stage-1 artifacts and ran the fifth-rework final gates
from repository root and `/tmp` (all PASS; exact counts below). No code, data,
Lean, visualizations, verifier, tests, checker or prior files were edited by
the final-gates worker; a follow-up checker/notes preservation update
(operator redirection 2026-12-31) updated `check_stage1.py` and permitted
preservation wording to allow additive Spontaneous Organization successor
paths without changing any Stage-1 scientific counts or claims.

## Findings

- **Adaptive recovery overstated opposite — corrected/refuted.** The previous
  fourth-rework claim that exhaustive recovery is not harsher than the selected
  witness at the per-goal level is deleted and explicitly refuted; no
  not-harsher claim remains. `selected_witness_damage_recovery(4)` for selected
  optimal endpoint `[1,1,1,1,1,0,0,1,0,1]`: 7 active structure sites (nodes
  0-3; edges 01,12,23 at sites 4,7,9), 3 cost-1 repairs (`disrupt_node_1` ->
  `activate_01`, `disrupt_node_2` -> `activate_12`, `disrupt_node_3` ->
  `activate_23`), 3 cost-3 repairs (`disrupt_edge_01` ->
  `disrupt_node_1,bond_01,activate_01`; `disrupt_edge_12` ->
  `disrupt_node_2,bond_02,activate_02`; `disrupt_edge_23` ->
  `disrupt_node_3,bond_03,activate_03`), 1 irrecoverable `disrupt_node_0` ->
  `[0,1,1,1,1,0,0,1,0,1]`; sorted profile
  `[1,1,1,3,3,3,unrecoverable]`; profile `cost1=3,cost3=3,unrecoverable=1`;
  not one-step. **Exact enumeration of all 16 reachable seven-site goals**
  (4 nodes + 3 tree edges) with sorted-cost ordering (finite costs ascending,
  unrecoverable last): selected witness profile
  `[1,1,1,3,3,3,unrecoverable]`; **10 of 16 strictly worse, 6 equal, 0 better,
  0 incomparable**; **worst `[1,2,2,3,3,3,unrecoverable]` at active edges
  `{03,13,23}`** (goal `[1,1,1,1,0,0,1,0,1,1]`); sorted-profile histogram
  `{1,1,1,3,3,3,unrecoverable:6; 1,1,2,3,3,3,unrecoverable:9;
  1,2,2,3,3,3,unrecoverable:1}`; 16 seven-site goals = 112 damage cases
  `{1:37,2:11,3:48,unrecoverable:16}`, 0 cost-0 cases. **38-goal set
  distinct:** 22 extra-edge goals (4/5/6 active edges, distribution
  `{3:16,4:15,5:6,6:1}`) account for 184 cases
  `{0:84,1:59,2:7,3:12,unrecoverable:22}`; all **84 cost-0 cases** are there
  and **0 cost-0 cases** occur among the 16 tree goals. All-reachable
  296-case histogram preserved: `{0:84,1:96,2:18,3:60,unrecoverable:38}` over
  38 goals; all 38 unrecoverable are `disrupt_node_0`; max recoverable 3;
  `all_recover_in_1=false`. **Exhaustive per-goal profiles CAN be strictly
  worse than the selected witness; no not-harsher claim.**
- **Identical counts do not imply identical actions — corrected.** The prior
  `cross_family.py:1053-1056` text generalized selected path repair actions to
  all optimal endpoints; that generalization is removed/refuted.
  `all_optimal_goal_endpoints_recovery(4)`: **6 distinct optimal endpoints
  from 142 optimal words** (counts 1,6,15,15,15,90), all with the same
  **3/3/1 count profile** (`profile_deviations=0`), **but 6 distinct
  repair-action mappings** (`all_endpoints_share_identical_repair_actions=
  false`, `repair_actions_depend_on_active_edge_topology=true`,
  `distinct_repair_action_mapping_count=6`). Endpoint active edge sets:
  `{01,12,23}`, `{01,12,13}`, `{01,03,12}`, `{01,02,23}`, `{01,02,13}`,
  `{01,02,03}`. For active edges `{01,02,03}`, `disrupt_node_2` repairs via
  **`activate_02`** while **`activate_12` is disabled** (`e12` off; enabled
  activates after disruption `[activate_01, activate_02, activate_03]`);
  selected path `{01,12,23}` uses **`activate_12`**. Per-endpoint records hold
  active edge set, full sorted profile/cost histogram,
  `repair_actions_by_damage_event`, `explicit_repair_actions` and
  `node2_disruption_repair_evidence`. Do not generalize selected-witness
  actions.
- **Dead-end counts qualified — corrected.** Prior fourth-rework `report.md:636`
  reported five same-length dead-end words unqualified. Exact path6 length-6
  enumeration: **160 total enabled disruption-free words**; **all 160
  terminal without any enabled non-disruption action** (nonterminal 0);
  **125 goal-failing**; **35 goal-reaching**; **32 endpoints x 5 words**;
  **7 goal endpoints**; **only 5 end entirely in scaffolds** (subset of the
  125 failing / 160 terminal). Structure histogram: `scaffold=6,role=0:5`;
  `5/1:25`; `4/2:50`; `3/3:50`; `2/4:25`; `1/5:5`. Prior length-5 counts
  preserved: path6 80 total/10 goal/70 fail; cycle6 26/256; star6 0/1920;
  grid2x3 172/1040. Legal six-event dead-end witness
  `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]`,
  `enabled_non_disruption_actions=[]`, `enabled_all_actions=
  [disrupt_0..disrupt_5]`, remains valid; its 5 all-scaffold words are the
  qualified subset. `existence_vs_schedule_independence`:
  `existential_local_formation=true`,
  `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`; carried question
  `dispositioned_boundary_schedule_dependence` (frozen prior file untouched).
- **Prior third/fourth corrections preserved.** Concrete admissible
  condensation Lean rules/witnesses (`CondRuleTag` gather/condense/growCatalyst/
  organize/disrupt; exact `condRule`; `CondAdmissible`;
  `constantCatEvent_not_admissible`; `condRule_structure_write`/
  `admissible_structure_write_primed_or_neighbor`;
  `condensation_priming_lower_bound` initial `{VAC,RAW}`, admissible events,
  `k>=1` final structures -> `k+1<=length`; `cond_rule_examples`,
  `cond_run_witness` path6 `[RAW,VAC,RAW,VAC,VAC,VAC]` +
  `[gather_1,condense_1,grow_catalyst_2,organize_0]` ->
  `[ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structures; `cond_admissible_witness`,
  `cond_init_witness`, `cond_disrupt_run_witness`, tight
  `condensation_witness_lower_bound 3+1<=4`); site-indexed adaptive theorem and
  binary witness (`adaptive_topology_spanning_lower_bound`; 10-site n=4 Bool
  `adaInit`/`adaWord`; decide premises; tight `2*(4-1)<=6`;
  `ada_witness_counts`); richer node-colour encoding equivalence (4 sites
  alphabets 2/4/8/16, 22 actions, 22,528 pairs, enabled 12,544/disabled 9,984,
  0 discrepancies, histogram `{0:5888,1:6656}`, max 1, goal discrepancies 0,
  bijection true, encoded intact min 6 same witness; separate edge registers
  not intrinsically necessary; earlier impossibility claim refuted); supplied
  all-pairs potential interaction (`all_pairs_complete_supplied`) vs emergent
  active links (initial `[]`); condensation cost boundary
  (`cost_model_boundary_delayed_projection`, projection 983/1217/1296/1296
  states, projected edges 6661/8866/8788/9828, extra catalyze 623/756/709/733,
  28 profiles/27 nonempty each +1, goal 6 vs 5); equal-cost A 1/B 2/C 1;
  star/grid/scale/organize and recovery A/B/C core boundaries; verification
  methods honest (A/B reverse BFS all cases + selected forward examples only,
  A 0/B 5; C reverse BFS all 296 + exhaustive forward BFS all 296, 258+38, 0
  discrepancies); scheduling disposition preserved with length-6
  qualification.
- **Data/verification observed read-only.** Current raw sha256
  `152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018`
  (1279451 bytes), results sha256
  `dcfb7d10c851b7d588d5990d02a21f1dbf4ff3caa9c4aabc3b8d7dde70198d84`
  (895474 bytes); `results.data_files.raw.json` equals raw; summary records all
  five Lean theorem names and 12 shared/11 counterexamples/7 tensions fields.
  Direct recomputations equal raw: selected recovery (0.27s), all optimal
  endpoints (8.57s), all reachable (0.26s), scheduling (0.05s), cross_family
  build (12.34s). `visualize.py --check --json` rc0 ok=true/3 SVGs/errors=[]
  (raw sha `152adab0...`, semantics `361c74f1...`, metadata `58f5ba3f...`).
  Lean source unchanged (`9764ee33...`); fifth-rework final re-run PASS rc0
  (Lean compile and axiom probe): `first_writer_necessity` on `[propext,
  Quot.sound]`, other four on `[propext, Classical.choice, Quot.sound]`,
  forbidden tokens `[]`; all witnesses allowed axioms only. **Final gates all
  PASS (observed in final-gates step):** `verifier.py --json` rc0 status PASS,
  30 checks, 0 errors, 1252 tamper probes across 16 categories, 0 failures;
  `pytest -q test_stage1_contract.py` 11 passed in 508.43s; `visualize.py
  --check --json` rc0 `ok=true`, 3 SVGs, `errors=[]`; `check_stage1.py --json`
  overall PASS `errors=[]` from repository root and `/tmp` (Lean compile rc0,
  axiom probe rc0, preservation baseline `5277dc49` prior trees/root claims
  byte-identical, only AO dialectic prefixes + exact discovery note + additive
  successor paths allowed); `manifest.json` regenerated over 30 required
  Stage-1 artifacts with exact sha256, `claim_count=11`, current
  `claim_sha256`
  `a0014526d4eaf21ffab19b78afce41df5e51203850d1d1b014d1034080b9bf25`, five
  Lean theorem names and tamper floor `{"total":1252,"categories":16}`.
  Historical fourth-rework gates (verifier PASS 27 checks/1080 probes/15
  categories; pytest 10 passed; checker PASS root and `/tmp`) are lineage
  only, not fifth-rework results.
- **Preservation allowlist transparently extended for additive successor
  program (operator redirection 2026-12-31).** Baseline `5277dc49` frozen prior
  trees/root claims remain byte-identical. `check_stage1.py` now allows
  additive Spontaneous Organization successor paths
  (`experiments/spontaneous_organization/`, `notes/spontaneous_organization/`,
  exact `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, optional future exact
  `manuscript_spontaneous_organization.md`) in addition to AO Dialectic
  Stage-1 prefixes and the exact discovery note; additive successor files are
  not part of the Stage-1 manifest/results and any prior tracked change remains
  rejected. Helper checks: `_path_allowed` true for
  `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
  `notes/spontaneous_organization/orientation.md`,
  `experiments/spontaneous_organization/...`, false for prior tracked paths;
  actual `_preservation_errors` `[]`; quick `py_compile`/import passed. Final
  `check_stage1.py --json` runs from repository root and `/tmp` returned
  overall PASS `errors=[]` under this allowlist; all fifth-rework scientific
  counts and claims are unchanged.
- **Prior art (context only; no novelty claim).** Hordijk/Hein/Steel (2010,
  *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F/RAF
  definitions (necessary not sufficient for life); Gravner/Griffeath (1998,
  *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq.
  (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6); primary sources
  read directly; no direct prior art matching this finite construction.

## Surprises

- Exhaustive adaptive per-goal profiles can be strictly worse than the selected
  witness: selected 7-site endpoint is 3/3/1, but 10 of 16 reachable seven-site
  goals have strictly worse sorted profiles (6 equal, 0 better), worst
  `[1,2,2,3,3,3,unrecoverable]` at `{03,13,23}`; the 38-goal set is distinct
  with 22 extra-edge goals and all 84 cost-0 cases; the earlier not-harsher
  claim was false.
- Identical 3/3/1 counts across all 6 optimal endpoints (142 words) do not
  imply identical repair actions: 6 distinct action mappings; edges
  `{01,02,03}` node-2 repair is `activate_02` while `activate_12` is disabled,
  selected `{01,12,23}` uses `activate_12`.
- The five all-scaffold dead-end words are only a subset: all 160 enabled
  disruption-free six-event path6 words are terminal without disruption, 125
  fail the goal, 35 reach it, 32 endpoints x 5 words, 7 goal endpoints, only 5
  end entirely in scaffolds.
- Existential local formation does not give schedule-independent organization:
  only 10/80 path6 enabled disruption-free length-5 schedules reach the
  alternating goal (70 fail); exact length-6 enumeration reinforces the
  boundary (160/160 terminal, 125 failing).
- The earlier node-colour impossibility claim was false: a site-local richer
  node-colour encoding packing activity plus incoming edge bits at target
  endpoints reproduces all 22,528 state/action pairs with 0 discrepancies and
  max 1 node colour changed; separate edge-register sites are not intrinsically
  necessary, and its all-pairs potential interaction index is supplied while
  active links emerge.
- Both Lean theorems required semantic repair before they said anything about
  their models: concrete admissible condensation rules and site-indexed
  adaptive predicates plus positive witnesses (`cond_run_witness`,
  `ada_witness_counts`) avoid vacuous/inconsistent premises (preserved).
- Condensation is a delayed projection of the non-catalyze generational core
  (one extra priming event per non-empty profile; exact transition relation
  after hiding unchanged transitions), not an independent second mechanism;
  the adaptive topology-register world is the distinct second candidate with
  explicit supplied-potential/emergent-link and representation scope.
- Equal-cost effects differ (A one, B two, C one); star6 has role0 adjacent to
  newly catalyzed scaffold3 but no 4-vertex simple path; grid2x3 reaches
  alternating goal in 5 without catalysis; condensation raw-organize is
  pervasive (141/189 schedules); old `L+1` law failed at L>=6, corrected to
  `max(L,5)`.

## Open questions

- Schedule-dependence quantification: what fractions/conditions of legal
  schedules reach organized goals, how to avoid all-scaffold dead ends, and
  what makes organization robust to scheduling? Stage 1 establishes only
  existential local formation and refutes schedule-independent organization
  for these finite worlds (path6 length-5 10/80; exact length-6 160/160
  terminal, 125 fail, 35 goal, 5 all-scaffold subset); future stage should
  quantify this.
- Per-goal/endpoint recovery heterogeneity: how general are the selected-witness
  vs exhaustive per-goal gap (10/16 seven-site goals strictly worse; worst
  `[1,2,2,3,3,3,unrecoverable]`) and endpoint-specific repair-action
  dependence (6 distinct mappings despite identical 3/3/1 counts)? What
  conditions enforce uniform recovery counts or actions across optimal
  endpoints and reachable goals?
- Which structural necessities survive arbitrary local rule classes beyond the
  five Lean theorems (one-site-write first-writer/accumulation, two-value-
  predicate union, concrete admissible-rule condensation priming, site-indexed
  adaptive spanning)? General rule-class characterization open.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- General representation-invariance characterization of edge-register vs
  node-colour encodings remains open (this encoding refutes intrinsic
  separate-register necessity for the declared adaptive world).
- Are there universal repair rates? Explicitly no for studied B/C all-reachable
  cases and A star vacuous; C's 38 irrecoverable node-0 disruptions, 60 cost-3
  bridge-edge repairs, 10/16 strictly worse seven-site profiles and 6 distinct
  endpoint action mappings remain rule-specific; general repair-law
  characterization open.
- Is alternation/generation (not merely counts or final adjacency) required for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar or count target?
- What other topology-register mechanisms and observer-relative discovery
  experiments test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All general/stochastic/infinite/
  physical lifts remain unclaimed.
