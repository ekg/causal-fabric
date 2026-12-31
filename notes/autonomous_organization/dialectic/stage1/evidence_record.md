# Stage 1 Evidence Record — Autonomous Organization Dialectic (third auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing reads performed first:
`AGENTS.md`, `DIRECTION.md` (in full), `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, the third-auditor report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`, the Stage-1
orientation and current code/data/Lean/verifier/tests/checker/visualizations/
notes.

**Audit source note.** The third disapproval is in `run.json`
(`stages[0].audit`): verdict `disapproved`,
`at=2026-12-31T12:47:25.735Z`, auditId
`eb287de8-666e-4886-8feb-4d41c247c53f`, provider `openai-codex/gpt-6.3-astra`,
on commit `0305b9a0`. Earlier disapprovals are the second at
`2026-12-31T11:27:30.917Z` (auditId
`5f14297d-f5b4-4f57-a2fe-cde658fa612c`, commit `77d76113`) and first at
`2026-12-31T10:47:53.728Z` (auditId
`07812db8-fb5e-49a4-92e8-479ecd88be03`, commit `6aa4133b`). The documentation
worker wrote only the permitted Stage-1 notes (orientation retained unchanged
as the already-compliant third-rework pre-work record; report, STATUS,
ASSUMPTIONS, dispositions, evidence_record, claims, theorem_map, discoveries
updated) and the mandatory discovery note. The final-gates rework then
regenerated `manifest.json` and updated the permitted Stage-1 notes and
discovery note; no code, data, Lean, visualizations, verifier, tests, checker or
prior files were edited. A concurrent verifier worker finalized gate
files/tests/checker, and final gates passed after manifest refresh.

## Artifacts inspected (current hashes at documentation time)

| path | sha256 | size / notes |
|---|---|---|
| `experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py` | `9ad501a67af2bf94293bb6937d77a5246d9f6d0127d319979026ce6e2267f67d` | 78139 bytes; Family C + site-local node-colour encoding + all-reachable recovery |
| `experiments/autonomous_organization/dialectic/stage1/cross_family.py` | `af358593fff0965546ab1d2306050dea84ac5e10fe007afb50bb18888fc83dfc` | 56025 bytes; 11 shared principles, 6 tension keys, 9 counterexamples, recovery comparison, representation/potential scoping |
| `experiments/autonomous_organization/dialectic/stage1/generational_organization.py` | `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700` | 44025 bytes; unchanged family A |
| `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py` | `2dba873c0e1974cecff2d38bd36afa15454ea40d92501f9a4be001eb0bf78922` | 27131 bytes; unchanged family B, classified as cost-model boundary |
| `experiments/autonomous_organization/dialectic/stage1/run_all.py` | `7d575490c6e58e0fb4fb287e563d38f4542908921eaa7aa33e64e905784b7fde` | 22323 bytes; adds adaptive encoding/recovery/potential fields to summaries |
| `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean` | `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0` | 39410 bytes; five theorems with concrete admissible condensation rules and site-indexed adaptive predicates + witnesses |
| `experiments/autonomous_organization/dialectic/stage1/visualize.py` | `aadc8708ca9712a817e19c81cb64e6c8ca4738799445385a82a9a31b6d8c51b0` | 104684 bytes; 3 SVGs/metadata semantics |
| `experiments/autonomous_organization/dialectic/stage1/data/raw.json` | `ebf33f303df927116a39fe266e05e3c804d5206df4136a33c51ec6d0cf189188` | 484978 bytes; schema `autonomous_dialectic_stage1_v1` |
| `experiments/autonomous_organization/dialectic/stage1/data/results.json` | `32d37fb427bf391ed624921951915a45175d7eb2ec8aa7f314cf0c0013152b6a` | 158471 bytes; schema `autonomous_dialectic_stage1_results_v1`; `data_files.raw.json` equals raw; summary records all five Lean names |
| `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json` | `7dbd14405262b60489cc2f19376d286e1b06e03888c3bb28df5ff9a5f5c551e6` | 1250027 bytes; raw_sha256 equals current raw; 3 SVGs |
| `notes/autonomous_organization/dialectic/stage1/visualizations/generational_growth.svg` | `fca46b3e8052b7bda7b8df6111ddd3930bff68264f2ca185bb648d6f5809ce99` | 59898 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/family_comparison.svg` | `598b59238560cc0778b19840c8326f039c06c3b4d794c2f8a2fdf035cfa4dac3` | 249290 bytes |
| `notes/autonomous_organization/dialectic/stage1/visualizations/rule_scale_boundaries.svg` | `a1e6b89b572cd6c1b9b439a4a91ea28a5beb8d7dd78b99e75563172fec40cf03` | 85686 bytes |

Gate files observed after the concurrent verifier worker finalized them:
`verifier.py` sha256
`8cc630ad4a06fc7d37eca6e9d0938b629162f163235059e3296c8e90ad7b937b`
(371676 bytes), `check_stage1.py`
`438519d224085b3d355213d9ac33629c360e3412dd8446854ea0dbc4487e9ef5`
(25036 bytes), `test_stage1_contract.py`
`7dc248ec41d07803427cc149c9c58c7976405652b47dc94003e4446a27d61495`
(88524 bytes); after notes finalized, the final-gates worker regenerated
`manifest.json` over all required Stage-1 artifacts with exact current hashes,
`claim_count=11`, `claim_sha256=1a71a9e3...`, five theorem names and tamper
floor 940/14 (item 11 below). Root docs at inspection: `AGENTS.md`
`8569c5da...`, `DIRECTION.md` `7f096e18...`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`
`93997464...`, `manuscript_necessary_fabric.md` `c2507d07...`.

## Evidence for every third-auditor blocker

### 1. Vacuous condensation proof fixed

Current Lean locations (`AutonomousDialecticStage1.lean`):
- `inductive CondRuleTag` line 418: constructors `gather (threshold : Nat)`,
  `condense (threshold : Nat)`, `growCatalyst`, `organize`, `disrupt`,
  `deriving DecidableEq, Repr`.
- `def condRule` line 431: exact Lean rules:
  `gather threshold => if old = VAC ∧ threshold ≤ rawCount reads then some DOUBLE else none`;
  `condense threshold => if old = DOUBLE ∧ threshold ≤ rawCount reads then some CAT else none`;
  `growCatalyst => if isPreCursorVal old && readsHasCat reads then some CAT else none`;
  `organize => if isPreCursorVal old && readsHasStructure reads then some ROLE else none`;
  `disrupt => some VAC`.
  Token/helper definitions: `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4`;
  `isPreCursorVal v = (v==VAC)||(v==RAW)||(v==DOUBLE)`;
  `isStructureVal v = (v==CAT)||(v==ROLE)`;
  `isPrimedVal v = (v==DOUBLE)`;
  `rawCount` filters `RAW`; `readsHasCat` any `CAT`; `readsHasStructure` any
  structure value.
- `def CondAdmissible` line 446: `∃ tag : CondRuleTag, e.rule = condRule tag`.
- `lemma constantCatEvent_not_admissible` line 542:
  `∀ {n} (w : Fin n), ¬ CondAdmissible ({read := [], write := w, rule := fun _ _ => some CAT} : LocalEvent n Nat)`.
- `lemma condRule_nil_vac_ne_cat` line 528: for all tags,
  `condRule tag [] VAC ≠ some CAT`.
- `lemma condRule_structure_write` line 457: if `condRule tag reads old = some q`
  and `isStructureVal q = true`, then
  `(∃ v ∈ reads, isStructureVal v = true) ∨ isPrimedVal old = true`.
- `lemma admissible_structure_write_primed_or_neighbor` line 503: event-level
  form; with `CondAdmissible e`, rule output `q` structure implies either a
  read neighbor in state `s` is structure or
  `isPrimedVal (s e.write) = true`.
- `lemma isStructureVal_primed_false` line 520: structure and primed predicates
  disjoint.
- `theorem condensation_priming_lower_bound` line 559:
  ```
  {n : Nat} (x y : LocalState n Nat) (word : List (LocalEvent n Nat))
  (h : runLocal x word = some y)
  (hinit : ∀ i, x i = VAC ∨ x i = RAW)
  (hadm : ∀ e ∈ word, CondAdmissible e)
  (k : Nat) (hk : 1 ≤ k)
  (hcount : k ≤ (activeSites isStructureVal y).card) :
  k + 1 ≤ word.length
  ```
  The `hadm` hypothesis ranges over events in the word only, each required to
  be exactly one of the five concrete `condRule` functions; there is no
  universal quantification over every `LocalEvent` and no abstract
  `isStruct`/`primed` hstep premise.

Nonvacuity/correspondence witnesses:
- `cond_rule_examples` line 686 is proved by `decide` and conjoins:
  `condRule .disrupt [RAW, CAT] DOUBLE = some VAC`;
  `condRule (.gather 2) [RAW, RAW] VAC = some DOUBLE`;
  `condRule (.condense 2) [RAW, RAW] DOUBLE = some CAT`;
  `condRule .growCatalyst [RAW, CAT] RAW = some CAT`;
  `condRule .organize [ROLE, VAC] DOUBLE = some ROLE`.
- `condInit` line 644: `LocalState 6 Nat` with values
  `[RAW, VAC, RAW, VAC, VAC, VAC]` (`cx0=0, cx2=2` are `RAW`, rest `VAC`).
- Events: `g1 = condEvent (.gather 2) [cx0,cx2] cx1`,
  `c1 = condEvent (.condense 2) [cx0,cx2] cx1`,
  `g2 = condEvent .growCatalyst [cx1,cx3] cx2`,
  `o0 = condEvent .organize [cx1] cx0`, `d5 = condEvent .disrupt [] cx5`.
- `condWord = [g1,c1,g2,o0]` line 655;
  `condFinal = [ROLE,CAT,CAT,VAC,VAC,VAC]` line 657.
- `cond_run_witness` line 660: `runLocal condInit condWord = some condFinal`
  (`by decide`).
- `cond_disrupt_run_witness` line 662: `runLocal condInit [d5] = some condInit`
  (`by decide`), showing a valid admissible disrupt no-op.
- `cond_admissible_witness` line 664: all four events in `condWord` are
  `CondAdmissible` with tags `gather 2`, `condense 2`, `growCatalyst`,
  `organize`.
- `cond_init_witness` line 673: all `condInit i` are `VAC` or `RAW`.
- `cond_structure_count` line 681:
  `(activeSites isStructureVal condFinal).card = 3` (`by decide`).
- `condensation_witness_lower_bound` line 696:
  `3 + 1 ≤ condWord.length` (`condWord.length = 4`), the tight witness for the
  general `k+1` theorem.
- Axiom probe: `condensation_priming_lower_bound` depends on
  `[propext, Classical.choice, Quot.sound]`; compile rc0 and axiom probe rc0
  (see observed command below).

### 2. Adaptive proof site-indexed and binary witness

Current Lean locations:
- `def activeSitesIdx` line 233: `(active : Fin n → Q → Bool) (x) :=
  Finset.univ.filter (fun i => active i (x i) = true)`.
- `def siteStructureSites` line 238 for `p q : Fin n → Q → Bool`.
- `theorem site_new_active_mem_writes` line 244 and
  `theorem site_indexed_accumulation_lower_bound` line 272:
  `((activeSitesIdx active y) \ (activeSitesIdx active x)).card ≤ word.length`.
- `theorem site_indexed_combined_structure_growth_lower_bound` line 300:
  `((siteStructureSites p q y) \ (siteStructureSites p q x)).card ≤ word.length`.
- `theorem adaptive_topology_spanning_lower_bound` line 710:
  ```
  {nsites : Nat} {Q : Type}
  (nodeActive edgeActive : Fin nsites → Q → Bool)
  (x y : LocalState nsites Q) (word : List (LocalEvent nsites Q))
  (h : runLocal x word = some y)
  (Nnodes Nedges : Finset (Fin nsites))
  (hpartition : Disjoint Nnodes Nedges)
  (hinitNode : (activeSitesIdx nodeActive x).card ≤ 1)
  (hinitEdge : ∀ i, edgeActive i (x i) = false)
  (hfinalNodes : ∀ i ∈ Nnodes, nodeActive i (y i) = true)
  (hfinalEdges : Nnodes.card - 1 ≤
    (Nedges.filter (fun i => edgeActive i (y i) = true)).card) :
  2 * (Nnodes.card - 1) ≤ word.length
  ```
  The proof sets `Eact = Nedges.filter (edgeActive i (y i)=true)`,
  `U = Nnodes ∪ Eact`, `Sx = siteStructureSites nodeActive edgeActive x`,
  `Sy = siteStructureSites nodeActive edgeActive y`; uses disjointness to get
  `U.card = Nnodes.card + Eact.card`, `hinitEdge` to get
  `Sx = activeSitesIdx nodeActive x` with card ≤1, and the site-indexed
  combined accumulation lemma. Note there is no value-only predicate and no
  value-predicate disjointness premise; the same binary `true` can be node
  activity at a node site and edge activity at an edge site.

Concrete binary `Bool` witness:
- `abbrev AdaState := LocalState 10 Bool` (line 781), sites `0..9`.
- `def adaNodeActive i v := decide (i.val < 4) && v` (line 785).
- `def adaEdgeActive i v := decide (4 ≤ i.val) && v` (line 790).
- `def adaBondRule` (line 795): reads `a :: b :: _e :: _`, returns
  `some true` iff `a && (!b) && (!old)`, else `none`.
- `def adaActivateRule` (line 802): reads `a :: e :: _`, returns `some true`
  iff `a && e`, else `none`.
- `def adaBondEvent ri rj re wi := {read := [ri,rj,re], write := wi, rule := adaBondRule}`;
  `def adaActivateEvent ri re wi := {read := [ri,re], write := wi, rule := adaActivateRule}`.
- Sites: `a0=0,a1=1,a2=2,a3=3,a4=4,a7=7,a9=9`; edge site mapping 01=4, 02=5,
  03=6, 12=7, 13=8, 23=9.
- `def adaInit` line 821: `fun i => i == a0` (only node 0 true).
- `def adaFinal` line 823: `a0 || a1 || a2 || a3 || a4 || a7 || a9` (nodes
  0..3 active and edges e01/e12/e23 active).
- `def adaWord` line 829:
  ```
  [ adaBondEvent a0 a1 a4 a4,
    adaActivateEvent a0 a4 a1,
    adaBondEvent a1 a2 a7 a7,
    adaActivateEvent a1 a7 a2,
    adaBondEvent a2 a3 a9 a9,
    adaActivateEvent a2 a9 a3 ]
  ```
  exactly the Python `PATH_WITNESS`
  `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`.
- `adaNnodes` line 837: filter `i.val < 4`; `adaNedges` line 840: filter
  `4 ≤ i.val`.
- Premises proved by `decide`: `ada_run_witness` line 843
  (`runLocal adaInit adaWord = some adaFinal`), `ada_hpartition` line 845
  (`Disjoint adaNnodes adaNedges`), `ada_hinitNode` line 851
  (`(activeSitesIdx adaNodeActive adaInit).card ≤ 1`), `ada_hinitEdge` line 853
  (`∀ i, adaEdgeActive i (adaInit i) = false`), `ada_hfinalNodes` line 855,
  `ada_hfinalEdges` line 858.
- `adaptive_witness_lower_bound` line 864: `2 * (adaNnodes.card - 1) ≤
  adaWord.length` (the tight `2*(4-1) = 6` application).
- `ada_witness_counts` line 869: `adaNnodes.card = 4 ∧ (adaNedges.filter (fun i
  => adaEdgeActive i (adaFinal i) = true)).card = 3 ∧ adaWord.length = 6`
  (`by decide`).
- Axiom probe: `adaptive_topology_spanning_lower_bound` depends on
  `[propext, Classical.choice, Quot.sound]`; compile rc0 and axiom probe rc0.

### 3. Representation claim corrected; supplied potential index vs emergent links

- `adaptive_topology_organization.py` implements
  `_encode_state_node_colours`, `_decode_state_node_colours`,
  `_encoded_goal`, `_build_node_colour_encoded_world`, and
  `site_local_node_colour_encoding`.
- Encoding layout (`site_local_node_colour_encoding` raw fields):
  - `sites = 4` node-colour sites `0..3`;
  - `site_alphabet_sizes = {"0":2,"1":4,"2":8,"3":16}`;
  - `bit_layout`: node 0 `["bit0: node activity"]`; node 1
    `["bit0: node activity","bit1: incoming edge e01"]`; node 2
    `["bit0: node activity","bit1: incoming edge e02","bit2: incoming edge e12"]`;
    node 3 `["bit0: node activity","bit1: incoming edge e03","bit2: incoming edge e13","bit3: incoming edge e23"]`;
  - `edge_bit_storage = "edge e_{ij} (i<j) is stored in target node j's colour"`;
  - `encoded_state_space_size = 1024`, `state_space_bits = 10`.
- Actions: `count = 22`, `counts_by_kind = {"activate":6,"bond":6,"disrupt_edge":6,"disrupt_node":4}`,
  `writes_per_event = 1`, `site_local = true`,
  `action_names_match_original = true`.
- State/action verification (`state_action_verification`):
  `states_checked = 1024`, `actions_checked = 22`,
  `total_state_action_pairs = 22528`,
  `expected_pairs_states_times_actions = 22528`, `bijection_verified = true`,
  `enabled_pairs = 12544`, `disabled_pairs = 9984`,
  `enabled_discrepancies = 0`, `disabled_discrepancies = 0`,
  `transition_discrepancies = 0`, `discrepancies = 0`,
  `changed_node_colours_histogram = {"0":5888,"1":6656}`,
  `max_changed_node_colours = 1`,
  `max_changed_node_colours_le_1 = true`,
  `goal_predicate_discrepancies = 0`,
  `enabled_semantics_preserved = true`,
  `transition_semantics_preserved = true`.
  Enabled pairs per action: each activate 256; each bond 128; each
  disrupt_edge 1024; each disrupt_node 1024 (sum 12544); disabled = 22528 -
  12544 = 9984. Changed histogram sums 5888 + 6656 = 12544 enabled
  transitions, max 1 node colour changed.
- Goal equivalence: `original_intact_min_events = 6`,
  `encoded_intact_min_events = 6`, both witnesses
  `["bond_01","activate_01","bond_12","activate_12","bond_23","activate_23"]`,
  `encoded_intact_min_events_matches_original = true`,
  `encoded_intact_witness_matches_original = true`,
  `goal_predicate_discrepancies = 0`.
- Explicit fields: `separate_edge_register_sites_intrinsically_necessary =
  false`, `site_local_richer_node_colour_encoding_equivalent = true`;
  `claim` states separate edge-register sites are NOT intrinsically necessary;
  `refuted_claim` states the earlier claim that no colour update on nodes alone
  reproduces activation enablement is refuted; `baseline_distinction_note`
  says the adaptive mechanism remains distinct from specific generational/
  condensation baseline rule families but its activation-enablement semantics
  can be represented site-locally by richer node colours packing activity and
  incoming edge bits.
- Cross-family fields:
  `family_C_adaptive_topology_network.separate_edge_register_sites_intrinsically_necessary
  = false`,
  `site_local_richer_node_colour_encoding_equivalent = true`,
  `representation_claim` / `representation_refuted_claim` present,
  `potential_interaction_structure = "all_pairs_complete_supplied"`,
  `potential_interaction_structure_lesson` states the all-pairs potential
  interaction index (edge registers/events for every pair i<j plus declared
  read-index/action structure) is a supplied specialization, active links are
  emergent, and no claim is made that fixed graph topology or all interaction
  structure is absent; `emergent_active_links = {"defined_as": "which edge
  registers become active (on) during a run via local bond events and thereby
  enable activate events", "initial_active_links": [], "emergent": true,
  "no_activation_before_edge_formation": true,
  "each_new_persistent_edge_enables_activation": true, ...}`.
- Shared principles (11) and counterexamples (9) explicitly include this
  correction; the counterexample
  `separate_edge_register_sites_not_intrinsically_necessary` records the exact
  22,528-pair verification and the refuted earlier claim. No current
  code/data/note claims separate edge registers are intrinsically necessary or
  that node-colour updates cannot reproduce activation enablement.

### 4. Adaptive recovery boundary added and cross-family recovery integrated

`adaptive_topology_organization.all_reachable_goal_damage_recovery` (raw
`adaptive_topology_organization.all_reachable_goal_damage_recovery` and
compact `cross_family.family_C_adaptive_topology_network.all_reachable_goal_damage_recovery`
plus `cross_family.recovery_boundary_comparison.family_C_adaptive_topology_n4`):
- Definition: enumerate all states reachable from initial; identify all
  reachable goal states; for every active node-activity or edge-register site
  in each reachable goal state apply its local disruption (`disrupt_node_i` or
  `disrupt_edge_{ij}`) and compute exact minimum local events to any
  goal-predicate state via multi-source reverse BFS over the full finite
  product state space from all goal-predicate states; independently confirm
  each case by forward BFS from the damaged state.
- `reachable_states_from_initial = 1024`, `full_state_space_size = 1024`,
  `reachable_goal_states = 38`, `full_state_space_goal_states = 38`,
  `goal_edge_count_distribution = {"3":16,"4":15,"5":6,"6":1}`,
  `combinatorial_cross_check` matches goal state count 38 and total cases 296.
- `total_cases = 296`, `cost0_cases = 84`, `cost1_cases = 96`,
  `cost2_cases = 18`, `cost3_cases = 60`,
  `cost_histogram = {"0":84,"1":96,"2":18,"3":60,"unrecoverable":38}`,
  `recoverable_cases = 258`, `more_than_1_cases = 78`,
  `unrecoverable_cases = 38`, `irrecoverable_node_0_disruptions = 38`,
  `irrecoverable_by_site = {"node_0": 38}`,
  `all_unrecoverable_are_node_0_disruptions = true`,
  `max_repair_cost = 3`, `all_recover_in_1 = false`.
- `cost_counts_by_site`: each of `edge_01..edge_23` `{"0":14,"3":10}`
  (6*24 = 144 edge cases); `node_0 {"unrecoverable":38}`; `node_1
  {"1":24,"2":14}`; `node_2 {"1":34,"2":4}`; `node_3 {"1":38}` (node cases
  38*4 = 152; total 296; cost0 6*14=84, cost3 6*10=60, cost1 24+34+38=96,
  cost2 14+4=18).
- `events_writing_node_0 = ["disrupt_node_0"]`,
  `activate_events_writing_node_0 = []`,
  `node0_activation_exhaustive_witnesses = []`,
  `node0_irrecoverability_exhaustive_check_passed = true`.
- `forward_bfs_independent_check`: `recoverable_cases_checked = 258`,
  `unrecoverable_cases_checked = 38`, `distance_discrepancies = 0`,
  `reachability_discrepancies = 0`, `passed = true`.
- `example_gt1_witnesses` (first = cost3): goal
  `[1,1,1,1,0,0,1,0,1,1]`, `disrupted_site = 6` (`edge_03`),
  `damage_event = "disrupt_edge_03"`, `damaged_state =
  [1,1,1,1,0,0,0,0,1,1]`, `min_repair_events = 3`, `repair_witness =
  ["disrupt_node_1","bond_01","activate_01"]`,
  `repair_witness_reaches_goal = true`. Second (cost2): same goal,
  `disrupted_site = 1` (`node_1`), `damaged_state =
  [1,0,1,1,0,0,1,0,1,1]`, `min_repair_events = 2`, `repair_witness =
  ["bond_01","activate_01"]`. `irrecoverable_examples` first: same goal,
  `damage_event = "disrupt_node_0"`, `damaged_state =
  [0,1,1,1,0,0,1,0,1,1]`, `min_repair_events = null`,
  `reverse_bfs_reachable = false`, `forward_bfs_reachable = false`, reason
  node 0 has no lower-index source / only `disrupt_node_0` writes node 0 /
  every goal requires node 0 active.
- Cross-family recovery comparison in raw
  `cross_family.recovery_boundary_comparison` and shared principle 7:
  Family A path/cycle/grid2x3 all-reachable cases all recover ≤1 event (path
  137 total/25 goals [117 cost1,20 cost0], cycle 240/44 [204/36], grid2x3
  294/54 [250/44], star 0/vacuous), 0 >1, 0 unrecoverable; Family B path 560
  cases/105 goals (387 cost1, 53 >1, max 3, 120 cost0, 0 unrecoverable;
  example goal `[3,4,3,3,4,0]`, disrupt_0 -> 3 events
  `disrupt_1,grow_catalyst_1,organize_0`), cycle 610/34 >1, star 610/114,
  grid2x3 660/20, all max 3 and all_recover_in_1 false; Family C as above.
  The shared principle qualification states "One-step selected-witness
  recovery does NOT generalize"; no universal repair claim remains.

## Preserved earlier rework facts (verified in current raw)

- Family A: path/cycle/grid intact 5, star alternating unreachable (1296
  states) with legal role-scaffold adjacency witness final
  `[3,2,1,2,0,0]` and chain3 `[1,0,3]`; count-only 5; prevented unreachable;
  removed total 7; first role 2/4/unreachable; equal-cost retained 4/6 vs
  removed 5/7, matched 6 true/false, no-op 7; grid no-catalyze 5 witness
  `nucleate_1,grow_0,grow_3,role_2,role_4`; path6 no_catalyze 7, no_grow 5,
  role_scaffold_only 5; symbolic relabeling invariant; scale 24/24 optimal
  `max(L,5)`, exact n6 BFS L4=5/L6=6; old-scale counterexamples L6n8, L8n9,
  L4n5.
- Family B: intact 6 all four, prevented unreachable, removed total 9, first
  catalyst 2, first role 3/6, equal-cost retained 4/7 vs removed 6/9, matched
  7 true/false, no-op 9, threshold1 prevented 6, threshold3/no-grow/no-organize
  unreachable, organize allowed `[0,1,2]` with raw witness
  `gather_1,condense_1,organize_0 -> [4,3,1,0,0,0]`, 141/189 scale rows use
  raw-site organize, 189/189 schedules optimal `k+r+1`, exact n6 BFS
  2,3,4,5,6; projection boundary all four graphs: projected reachable states
  equal generational/no-catalyze (983/1217/1296/1296 path/cycle/star/grid),
  projected transition edge sets equal no-catalyze exactly
  (6661/8866/8788/9828), full generational extra catalyze edges
  623/756/709/733, 28 profiles (27 nonempty) each +1, goal 6 vs 5.
- Family C: n=4 sites 0..9, all 1024 reachable; intact min 6 witness
  `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`, growth counts
  1..7 strictly cumulative; prevented unreachable states 1; removed
  `bond_01,disrupt_edge_01` cost2 returns initial total 8; equal-cost retained
  `bond_01,disrupt_edge_23` post5/total7 vs removed post6/total8, matched 7
  true/false, no-op 8; bond_disabled states 2, activate_disabled states 16,
  initial-only-node3 states 2; causal accessibility initial activates [],
  initial bonds `bond_01,bond_02,bond_03`, no-bond states 2 max active nodes 1,
  zero-edge states 16 no enabled activate, each persistent bond enables new
  node; connectivity counterexample word yields
  `[1,1,1,1,1,1,0,1,0,0]` all 4 nodes active and 3 edges `01,02,12` but
  connected false/goal false; scale n=4..7 events 6/8/10/12 all 4/4 optimal,
  exact BFS n4 min6 (155 explored), n5 min8 (2048 explored), site-indexed lower
  bound 2(n-1).
- Cross-family: 11 shared principles, 6 tension keys, 9 counterexamples;
  direct `cross_family.build_study()`; mechanism classifications as above;
  raw/results current hashes match `results.data_files.raw.json`.

## Commands run and exact outputs (this documentation worker, read-only)

1. `sha256sum` + `stat` on current code/data/Lean/visualizations/gate files
   - produced the artifact table above; confirmed current raw `ebf33f30...`,
     results `32d37fb4...`, Lean `9764ee33...`, adaptive code `9ad501a6...`,
     cross_family `af358593...`, run_all `7d575490...`, visualize `aadc8708...`,
     metadata `7dbd1440...`, SVGs `fca46b3e...` / `598b5923...` / `a1e6b89b...`;
     after the concurrent verifier worker finished, gate files are verifier
     `8cc630ad...`, tests `7dc248ec...`, checker `438519d2...`; the final-gates
     worker regenerated `manifest.json` after notes finalized (item 11).
2. Read-only Python extraction from `data/raw.json` and `data/results.json`
   - confirmed raw study keys, adaptive encoding fields and counts
     (22,528 pairs, 12,544/9,984 enabled/disabled, 0 discrepancies, histogram
     `{0:5888,1:6656}`, max 1, goal discrepancies 0, bijection true, encoded
     min 6 same witness), recovery fields (1024 states, 38 goals, 296 cases,
     histogram `{0:84,1:96,2:18,3:60,unrecoverable:38}`, node_0 38,
     max 3, all_recover_in_1 false, forward check passed), cross-family counts
     (11 shared principles, 9 counterexamples), equal-cost values (A 4/6 vs
     5/7; B 4/7 vs 6/9; C 5/7 vs 6/8), and `results.data_files.raw.json` equals
     current raw hash.
3. Early pre-refresh checker snapshot (historical only; superseded by items
   9-11): Lean compile rc0 and axioms rc0 with
   `first_writer_necessity: [Quot.sound, propext]` and other four
   `[Classical.choice, Quot.sound, propext]`, `forbidden_tokens=[]`;
   `visualize.py --check --json` `ok=true`, `checked_svg_count=3`,
   `errors=[]`; that older snapshot predated the finalized gate files and
   manifest refresh and is not part of the current evidence.
4. `grep`/`sed`/read-only inspection of `AutonomousDialecticStage1.lean`,
   `adaptive_topology_organization.py`, `cross_family.py`, `run_all.py`,
   `visualize.py`, `test_stage1_contract.py` and notes — documented line
   numbers and exact field values above.
5. Direct read-only recomputation of the two new adaptive verification studies
   (`PYTHONDONTWRITEBYTECODE=1 python3` script importing
   `adaptive_topology_organization`):
   - `site_local_node_colour_encoding(4)` elapsed 0.1s, `enc == raw` True;
     reported 22,528 pairs, enabled 12,544, disabled 9,984, discrepancies 0,
     histogram `{'0':5888,'1':6656}`, max changed 1, goal discrepancies 0,
     bijection True, encoded intact min 6 and same witness.
   - `all_reachable_goal_damage_recovery(4)` elapsed 0.26s, `rec == raw` True;
     reported 1024 reachable states, 38 reachable goals, 296 total cases,
     cost0 84, cost1 96, cost2 18, cost3 60, unrecoverable 38, all 38 node-0,
     max recoverable 3, all_recover_in_1 False, forward check passed 258+38
     with 0 distance/reachability discrepancies.
6. Read-only Lean compile + `#print axioms` probe (temp copy of
   `AutonomousDialecticStage1.lean` under `proofs/lean_mathlib`, `lake env
   lean`): rc0; output
   `first_writer_necessity` depends on `[propext, Quot.sound]`;
   `autonomous_accumulation_lower_bound`,
   `combined_structure_growth_lower_bound`,
   `condensation_priming_lower_bound` and
   `adaptive_topology_spanning_lower_bound` each depend on `[propext,
   Classical.choice, Quot.sound]`; no forbidden tokens.
7. `PYTHONDONTWRITEBYTECODE=1 python3 experiments/autonomous_organization/dialectic/stage1/visualize.py --check --json`:
   rc0; `ok=true`, `checked_svg_count=3`, `errors=[]`,
   `raw_sha256=ebf33f303df927116a39fe266e05e3c804d5206df4136a33c51ec6d0cf189188`,
   `semantics_sha256=9d5883c4da44dae3f4d5c865c77fe8cdcb5c16cad6393aa5bd4a751ab2859a23`,
   `metadata_sha256=7dbd14405262b60489cc2f19376d286e1b06e03888c3bb28df5ff9a5f5c551e6`,
   SVG hashes `598b5923...`/`fca46b3e...`/`a1e6b89b...` matching the table.
8. External literature: `web_search` for Hordijk/Hein/Steel 2010, Gravner/
   Griffeath 1998 and alternative terminology (adaptive topology local events/
   edge registers/node colours/distributed self-assembly); primary sources
   fetched and read via `fetch_content` (MDPI article and UC Davis 59-page
   PDF). Exact evidence below.
9. After concurrent verifier worker finalized gate files,
   `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
   --basetemp=/tmp/ad_stage1_pytest_final3
   experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`:
   rc0, `9 passed in 88.72s`.
10. `PYTHONDONTWRITEBYTECODE=1 python3
   experiments/autonomous_organization/dialectic/stage1/verifier.py --json`
   (verifier sha256 `8cc630ad...`): rc0, `status=PASS`, `errors=[]`, 23 checks
   (including `site_local_node_colour_encoding_recomputed`,
   `adaptive_all_reachable_goal_damage_recovery_recomputed`,
   `potential_interaction_structure_qualifications_checked`,
   `recovery_boundary_comparison_checked`), 940 tamper probes, 14 categories
   (including `auditor_rework3`), `tamper_failures=[]`,
   `lean_source_declared_theorems` all five, `lean_recorded_discrepancies=[]`,
   `lean_source_forbidden_tokens=[]`.
11. Final `check_stage1.py --json` from repository root and `/tmp` after
   `manifest.json` refresh: overall **PASS**, `errors=[]`; verifier PASS
   (23 checks, 0 errors, 940 probes/14 categories, `tamper_failures=[]`);
   pytest 9 passed; visualizations `ok=true`/3 SVGs/`errors=[]`; Lean compile
   and axiom probe rc0 with standard axioms only and no forbidden tokens. (An
   earlier pre-refresh run had failed only on the then-stale manifest fields;
   the regenerated manifest resolves all manifest errors.)

## Prior-art verification (external; context only, no novelty claim)

Primary sources fetched and read directly in this rework (search results used
only as leads):

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010; 10 pages;
  full HTML fetched/read). Section 2 "Autocatalytic Sets" defines:
  reflexively autocatalytic (RA): every reaction in R is catalyzed by at least
  one molecule involved in any reaction in R; F-generated (F): every reactant
  in R can be constructed from food set F by successive applications of
  reactions from R; RAF: both RA and F. It states an RAF is necessary although
  not sufficient for life (ignores concentration/stoichiometry, containment and
  heredity/selection). Used only as neighboring prior art for catalytic
  closure; no novelty claim.
- Gravner, J., Griffeath, D. (1998), "Cellular Automaton Growth on Z²:
  Theorems, Examples, and Problems", *Advances in Applied Mathematics*
  21(2):241-304, DOI `10.1006/aama.1998.0599`,
  https://www.math.ucdavis.edu/~gravner/papers/cagrowth.pdf (59-page PDF fetched
  and read). Section 2 eq. (2.1) defines Threshold Growth; Theorem 1 (PDF p. 6)
  states the Shape Theorem: linear spread, limiting shape, seed independence,
  convexity and polygon. Synchronous 2D CA lattice context only; Stage 1 uses
  finite asynchronous one-site-write local-event worlds with event-count
  budgets and makes no theorem-number/priority claim.
- Alternative-terminology web search returned graph-rewriting,
  distributed-self-assembly and dynamic-network literature as broad neighboring
  context; no direct prior art matching this finite operational construction
  found; no novelty or priority claim made.

## Residual risks and open verification gaps

1. **Final gate refresh completed (manifest).** Concurrent verifier worker
   finalized `verifier.py` (`8cc630ad...`, 23 checks),
   `test_stage1_contract.py` (`7dc248ec...`), and `check_stage1.py`
   (`438519d2...`). The final-gates worker regenerated `manifest.json` over all
   required Stage-1 artifacts with `claim_count=11`, current `claim_sha256`,
   exact five theorem names and verifier tamper floor 940 probes/14 categories.
   Direct verifier PASS (0 errors, 940 probes/14 categories), pytest 9 passed,
   visualize ok=true/3 SVGs/errors=[], Lean compile/axioms rc0 with standard
   axioms only, and final `check_stage1.py --json` from repository root and
   `/tmp` overall PASS with `errors=[]`.
2. **Finite deterministic scope.** Exact BFS/schedules only; stochastic/
   continuous/infinite-state/asymptotic organization theory, family-specific
   transition-rule Lean formalization beyond the concrete admissible
   condensation rules and site-indexed spanning predicates, universal
   scaffold/catalyst/topology necessity, intrinsic separate-register necessity
   characterization, observer-relative discovery, shared universal
   fabric-response laws and all physical/quantum/gravity lifts remain
   open/unclaimed.
3. **Concurrent worker updates.** Code/data/Lean/visualizations were produced
   by concurrent implementation/verifier workers; the documentation and
   final-gates workers inspected them read-only at current hashes above and did
   not edit them. Manifest hashes and exact gate counts were refreshed after
   notes finalized.
