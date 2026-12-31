# Stage 1 Assumptions — Autonomous Organization Dialectic (third auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Assumptions below match the current
reworked code, data, Lean file, verifier, tests, checker, visualizations and
documentation. The rework addresses the independent auditor's third disapproval
of commit `0305b9a0` (auditId `eb287de8-666e-4886-8feb-4d41c247c53f`).

- **Local-event semantics.** Finite deterministic asynchronous local-event
  worlds from `experiments/autonomous_organization/autonomy_core.py`: an event
  reads its declared local sites plus its write site and writes exactly one
  site; a disabled event returns `None`; histories are finite event words; cost
  is event count (1 per successful event), not a clock. No primitive global
  clock, foliation, spatial lattice, metric, dimension or physical substrate is
  assumed.
- **Family A generational** (vacant0, raw1, scaffold2, role3). Initial states
  contain raw monomers only (path/cycle/grid: raw at sites 0 and 2; star: raw
  at sites 1 and 2); no scaffold or role is supplied or installed. Uniform
  per-site rules: `nucleate_i` (vacant with >=2 raw neighbors -> scaffold),
  `grow_i` (vacant/raw with adjacent scaffold -> scaffold), `role_i`
  (vacant/raw with adjacent scaffold/role -> role), `catalyze_i` (vacant with
  adjacent role -> scaffold), `disrupt_i` (site -> vacant). Goal: `scaffold>=3`,
  `role>=2` **and** a simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of
  length 4. Matched budget is 5; removed prefix is `nucleate_seed`,
  `disrupt_seed` (cost 2).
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
  monomers; goal reachability and minimum cost are recomputed by exact BFS.
  It reaches the alternating-chain goal in 5 events via
  `nucleate_1,grow_0,grow_3,role_2,role_4` (final state `[2,2,3,2,3,0]`,
  final chain `[2,1,4,3]`, zero catalyze events). Final adjacency is therefore
  not assumed to establish causal generation by catalysis; on path6 disabling
  catalysis raises cost from 5 to 7, so catalysis is a cost-saving route there.
- **Equal-cost intervention controls.** Each family compares a retained
  structure prefix and a removed-structure prefix of equal cost, using an idle
  site (`disrupt_5` on initially vacant site 5; `disrupt_edge_23` on initially
  off edge register 23 for Family C), while disrupting the formed seed returns
  to the initial state. For Family A path/cycle/grid2x3: retained
  `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (both cost 2); for
  Family B all four graphs: retained `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3; star uses seed site 0 instead
  of 1); for Family C n=4: retained `bond_01,disrupt_edge_23` vs removed
  `bond_01,disrupt_edge_01` (both cost 2). No-op initial controls use repeated
  idle disruptions of the same cost and leave the initial state unchanged.
  This holds elapsed prefix cost and event type fixed so retained-versus-removed
  differences are attributable to the causal intervention on the formed
  structure, not to prefix cost. The measured savings are: Family A **one**
  event (retained post 4/total 6 vs removed post 5/total 7; matched budget 6
  true/false; no-op 7), Family B **two** events (4/7 vs 6/9; matched budget 7
  true/false; no-op 9), Family C **one** event (5/7 vs 6/8; matched budget 7
  true/false; no-op 8). On generational star6 the remaining/total/matched
  values are `null` because the alternating-chain goal is unreachable (the
  no-op/removed post-checks still hold).
- **Family B resource condensation and its classification** (vacant0, raw1,
  double2, catalyst3, role4). Same initial raw configurations as Family A
  (path/cycle/grid2x3 `[1,0,1,0,0,0]`, raw at sites 0 and 2; star
  `[0,1,1,0,0,0]`, raw at sites 1 and 2); the chosen removal-control seed site
  is 1 on path/cycle/grid2x3 and 0 on star. No catalyst/role supplied or
  installed. Uniform rules:
  `gather_i` (vacant with >=2 raw neighbors -> double), `condense_i` (double
  with >=2 raw neighbors -> catalyst), `grow_catalyst_i` (vacant/raw/double with
  adjacent catalyst -> catalyst), `organize_i` (vacant/raw/double with adjacent
  catalyst/role -> role; old states 0/1/2, raw 1 explicitly permitted),
  `disrupt_i` (-> vacant). Explicit metadata
  `organize_allowed_old_states=[0,1,2]`; witness
  `gather_1,condense_1,organize_0` acts on old raw state 1 and yields
  `[4,3,1,0,0,0]`; 141/189 explicit scale schedules use the raw-site organize
  transition. Goal: `catalyst>=3` and `role>=2`. Matched budget is 7; removed
  prefix is `gather_seed`, `condense_seed`, `disrupt_seed` (cost 3).
  **Classification assumption:** although Family B has its own token-staging
  rules, cross-family analysis classifies it as
  `cost_model_boundary_delayed_projection`
  (`independent_organizational_mechanism=false`), not as an independent
  organizational mechanism: the projection VAC0->0, RAW1->1, DOUBLE2->0
  (vacant), CAT3->2 (scaffold), ROLE4->3 (role) maps its reachable states to
  the generational/generational-no-catalyze states and its projected transition
  relation (after hiding projected-unchanged transitions) exactly to the
  generational no-catalyze relation on all four graphs; every non-empty
  organization count profile costs exactly +1 (28 profiles, 27 non-empty per
  graph; goal 6 vs count-only 5). Full generational adds extra catalyze
  transitions (623/756/709/733 path/cycle/star/grid2x3) that condensation cannot
  reproduce.
- **Admissible condensation Lean semantics (third-rework fix).** The Lean
  condensation theorem no longer quantifies over arbitrary `LocalEvent`s with
  an abstract sufficient condition. It assumes concrete token values
  `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4`; `CondRuleTag` constructors
  `gather (threshold)`, `condense (threshold)`, `growCatalyst`, `organize`,
  `disrupt`; and exact `condRule` semantics matching
  `resource_condensation.py`: `gather` (old `VAC` and raw count >= threshold ->
  `DOUBLE`), `condense` (old `DOUBLE` and raw count >= threshold -> `CAT`),
  `growCatalyst` (old `VAC`/`RAW`/`DOUBLE` and read `CAT` -> `CAT`), `organize`
  (old `VAC`/`RAW`/`DOUBLE` and read `CAT` or `ROLE` -> `ROLE`), `disrupt`
  (-> `VAC`); Stage-1 thresholds are 2. `CondAdmissible e := ∃ tag,
  e.rule = condRule tag` excludes arbitrary constant structure-writing events;
  `constantCatEvent_not_admissible` proves the no-read constant-`CAT` event is
  not admissible. `condRule_structure_write` and its event-level form prove
  every admissible structure output either reads an already-structure neighbor
  or overwrites old `DOUBLE`. The initial state has all tokens in `{VAC, RAW}`
  (so no structure and no primed site), every word event is `CondAdmissible`,
  and `k >= 1` final structure sites (`CAT` or `ROLE`) imply `k + 1 <=
  word.length`. Nonvacuity/correspondence witnesses are
  `cond_rule_examples` (all five tags), `cond_run_witness` (path6
  `condInit = [RAW,VAC,RAW,VAC,VAC,VAC]`, `condWord = [gather_1,condense_1,
  grow_catalyst_2,organize_0]`, `condFinal = [ROLE,CAT,CAT,VAC,VAC,VAC]`,
  3 structure sites), `cond_admissible_witness`, `cond_init_witness`,
  `cond_disrupt_run_witness`, and tight `condensation_witness_lower_bound
  (3 + 1 <= 4)`.
- **Family C adaptive topology-register world**
  (`adaptive_topology_organization.py`). n=4 default: binary node-activity
  sites 0..3 and binary edge-register sites 4..9 in pair order
  01,02,03,12,13,23 (01=4, 02=5, 03=6, 12=7, 13=8, 23=9), so 10 binary sites
  and `2^10=1024` states. Initial condition has only node 0 active and all edge
  registers off; no active links are supplied/installed. Uniform one-site-write
  events: `bond_ij` (i<j) reads nodes i,j and edge e_ij, writing e_ij=1 iff
  node i active, node j inactive and e_ij off; `activate_ij` reads node i and
  edge e_ij, writing node j=1 iff node i active and e_ij on; `disrupt_edge_ij`
  writes e_ij=0; `disrupt_node_i` writes node i=0. Declared orientation is
  i<j (lower active source to higher inactive target), a scope boundary:
  initial only node 3 active has no enabled bond and is unreachable. Goal: all
  n nodes active, at least n-1 active edge registers, and the active-edge graph
  (undirected connectivity over active edge registers) connected spanning all
  n nodes.
- **Family C representation and supplied interaction structure assumptions
  (third-rework corrections).**
  - The baseline presentation stores edge bits in separate edge-register sites,
    but this is NOT assumed intrinsically necessary. A site-local richer
    node-colour encoding exists: 4 node-colour sites with alphabet sizes
    2/4/8/16; node `j` colour packs own activity (bit0) plus incoming edge bits
    `e_{ij}` at target endpoint j (node0: activity; node1: activity/e01;
    node2: activity/e02/e12; node3: activity/e03/e13/e23); 22 actions (6 bond,
    6 activate, 6 disrupt_edge, 4 disrupt_node), one write per event. All
    1024 states x 22 actions = 22,528 pairs are exhaustively checked: enabled
    12,544, disabled 9,984, zero enabled/disabled/transition discrepancies,
    changed-node-colour histogram `{0:5888, 1:6656}`, max 1 node colour changed,
    goal-predicate discrepancies 0, bijection verified, encoded intact minimum
    6 with the same witness `bond_01,activate_01,bond_12,activate_12,bond_23,
    activate_23`. Therefore the earlier claim that node-colour updates cannot
    reproduce activation enablement is refuted; separate edge-register sites
    are NOT intrinsically necessary. The adaptive rule family remains distinct
    from the specific family A/B baseline rule families (different rule table,
    causal role and goal); that distinction is plausible but not an intrinsic
    separate-register claim.
  - `potential_interaction_structure = all_pairs_complete_supplied`: one binary
    edge register and `bond`/`activate`/`disrupt_edge` events indexed over
    every unordered pair `i<j`, plus the declared read-index/action structure,
    are a declared supplied specialization, not emergent. What is emergent is
    which edge registers become active links during a run (initial active links
    `[]`) and thereby alter causal accessibility. Active links/topology are
    emergent; the world does NOT assume or claim that fixed graph topology or
    all interaction structure is absent.
- **Family C all-reachable recovery assumptions (third-rework addition).**
  `all_reachable_goal_damage_recovery` enumerates all states reachable from
  initial, all reachable goal states, and every active node-activity or
  edge-register site in each goal state; it applies the site's local disruption
  (`disrupt_node_i` or `disrupt_edge_{ij}`) and computes exact minimum local
  events to ANY goal-predicate state via multi-source reverse BFS over the
  full finite product state space, independently checked by forward BFS. For
  n=4: 1024 reachable states (full 1024), 38 reachable goal states (full goal
  states 38; goal edge-count distribution `{3:16,4:15,5:6,6:1}`), 296 damage
  cases, histogram `{cost0:84, cost1:96, cost2:18, cost3:60,
  unrecoverable:38}`; all 38 unrecoverable are `disrupt_node_0`; max recoverable
  repair cost 3; `all_recover_in_1=false`; forward BFS check passed 258
  recoverable + 38 unrecoverable with 0 discrepancies. Recovery is to any goal
  predicate, not necessarily exact restoration of the original state (the
  cost-3 example restores a connected spanning goal with a different edge set).
  Cross-family all-reachable recovery: Family A all cases recover within <=1
  event (path 137/25 goals, cycle 240/44, grid2x3 294/54, star 0/vacuous; 0
  unrecoverable); Family B path6 560/105 goals (387 cost1, 53 >1 max 3, 120
  cost0, 0 unrecoverable; example `[3,4,3,3,4,0]` disrupt_0 -> 3 events
  `disrupt_1,grow_catalyst_1,organize_0`), cycle 610/34 >1, star 610/114,
  grid2x3 660/20, all max 3, `all_recover_in_1=false`; Family C as above. No
  universal one-step/universal-repair assumption is made.
- **Rule variants.** Declared per-family only: generational `allow_catalyze`,
  `allow_grow`, `role_rule="scaffold_only"` on path6 plus the separate grid2x3
  `allow_catalyze=False` control; condensation `gather_threshold`/
  `condense_threshold`, `allow_grow`, `allow_organize` on path6; adaptive
  `allow_bond=False`, `allow_activate=False` on n=4 plus the
  `initial_active_node=3` orientation boundary. The preserved `direct_raw`
  role-rule counterexample is cited from the prior refocus study
  (`notes/autonomous_organization/claims.tsv` AA-06 and
  `experiments/autonomous_organization/autonomy_worlds.py:275-282`), not
  re-run in this stage's modules.
- **Representation variant.** Family A relabels integer states to strings on
  path6 with the same event rules/neighbors; invariance is tested at the
  achieved min-cost witness level on that world only. Family C has the separate
  explicit site-local richer node-colour encoding verification described above
  (22,528 state/action pairs).
- **Scale studies.** Explicit local-rule schedules (not BFS) over:
  - generational path/cycle n in {5,6,8,10,12} and even chain lengths L in
    {4,6,8} with capacity `n>=max(L,5)` (24 rows); minimum events `max(L,5)`
    (each of L chain sites needs a write, and goal counts need >=5 distinct
    structure sites), exact n6 path BFS checks L4=5 and L6=6;
  - condensation path/cycle/star n in {6,8,10,12}, k in 1..4, r in 0..3 with
    capacity `k+r<=n` (189 rows), minimum `k+r+1` with exact n6 path BFS five
    rows matching 2,3,4,5,6;
  - adaptive n=4,5,6,7 path-chain schedules with `2(n-1)` events = 6/8/10/12,
    all 4 optimally achieving the connected spanning goal; exact BFS for n=4
    and n=5 (both match), lower bound from site-indexed n-1 node writes + n-1
    edge-register writes.
  Infinite/asymptotic/stochastic/continuous extensions remain open/scoped.
- **Recovery definitions (witness-relative and all-reachable).** The selected
  optimal-witness final goal state is measured by `witness_final_state_recovery`
  (per-site `disrupt_i` then BFS back to goal), summarized by
  `witness_all_single_site_recoverable` and `witness_max_repair_cost`; these
  fields are explicitly witness-relative. Separately,
  `all_reachable_goal_damage_recovery` enumerates all states reachable from
  initial, all reachable goal states, and every active structure site in each
  goal state; it disrupts one site and computes exact minimum local events to
  any goal-predicate state via multi-source reverse BFS over the full finite
  product state space. The exact A/B/C numbers and no-universal-repair
  qualification are given above.
- **Lean (third-rework exact statements).**
  `experiments/autonomous_organization/dialectic/stage1/
  AutonomousDialecticStage1.lean` (sha256
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`) defines
  finite `LocalState n Q = Fin n -> Q` and one-site-write `LocalEvent`
  (correspondence to `autonomy_core.py` documented in the file). It declares
  five theorems, all checked in `theorem_map.tsv`: `first_writer_necessity` and
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` (shared one-site-write/two-value-
  predicate bounds); `condensation_priming_lower_bound` (concrete
  `CondRuleTag`/`condRule`/`CondAdmissible`, initial `{VAC,RAW}`, all word
  events admissible, `k>=1` final structure sites -> `k+1 <= word.length`, with
  `constantCatEvent_not_admissible`, `condRule_structure_write`, and the path6
  nonvacuity/tightness witnesses); and `adaptive_topology_spanning_lower_bound`
  (site-indexed `nodeActive edgeActive : Fin nsites -> Q -> Bool`, disjoint
  `Nnodes`/`Nedges`, initial node-active `<=1` and no edge-active site, final
  all `Nnodes` active and `>=Nnodes.card-1` edge-active in `Nedges` ->
  `2*(Nnodes.card-1) <= word.length` via site-indexed accumulation lemmas, plus
  the binary `Bool` n=4 witness with `decide`-proved premises and tight
  `adaptive_witness_lower_bound`). Helper lemmas include
  `new_active_mem_writes`, `site_new_active_mem_writes`,
  `site_indexed_accumulation_lower_bound`,
  `site_indexed_combined_structure_growth_lower_bound`,
  `exists_first_structure_event`,
  `finset_card_succ_le_length_of_second_occurrence`. Axiom probe: all five use
  standard axioms only (`propext, Quot.sound` for `first_writer_necessity`;
  `propext, Classical.choice, Quot.sound` for the other four); no forbidden
  tokens. No universal every-`LocalEvent` hstep and no value-only adaptive
  predicate description remains.
- **Cross-family synthesis.** `cross_family.build_study()` works directly,
  reading `first_role_removed_total` from both families (4 generational / 6
  condensation) with no compatibility wrapper; `cross_family_module_note` is
  absent. `run_all.py` calls the four module studies directly. Current
  synthesis counts: **11 shared principles, 6 tension keys, 9 cross
  counterexamples**. Shared principles record the two distinct mechanism
  candidates A/C (C distinct from specific A/B baselines; supplied all-pairs
  potential interaction index vs emergent active links; separate edge registers
  not intrinsically necessary), condensation delayed-projection classification,
  star path obstruction, grid no-catalyze boundary, equal-cost controls (A one,
  B two, C one), all-reachable recovery boundaries A/B/C, and preserved parent
  direct-role boundary; no universal necessity is claimed.
- **Manifest and gates.** The concurrent verifier worker finalized
  `verifier.py` (`8cc630ad4a06fc7d37eca6e9d0938b629162f163235059e3296c8e90ad7b937b`),
  `test_stage1_contract.py`
  (`7dc248ec41d07803427cc149c9c58c7976405652b47dc94003e4446a27d61495`), and
  `check_stage1.py`
  (`438519d224085b3d355213d9ac33629c360e3412dd8446854ea0dbc4487e9ef5`).
  Observed direct runs: `verifier.py --json` PASS rc0, 23 checks, 0 errors, 940
  tamper probes across 14 categories, `tamper_failures=[]`, five Lean theorems
  declared/recorded with no discrepancies and no forbidden tokens; `pytest -q
  test_stage1_contract.py` 9 passed (88.72s); `visualize.py --check --json`
  ok=true/3 SVGs/errors=[]; Lean compile/`#print axioms` rc0 with standard
  axioms only (witnesses standard axioms or none) and no forbidden tokens.
  The final-gates worker regenerated `manifest.json` over all required Stage-1
  artifacts (all nine notes, root governance docs and agenda, 10 code/Lean
  files including `adaptive_topology_organization.py`, 2 data files, 4
  visualization files, mandatory discovery note) with exact current sha256
  hashes, `claim_count=11`,
  `claim_sha256=1a71a9e3f3ffc401e1c43d6879ddef67e93c76e85a70f38c7dfd8b3c96753876`,
  the five-theorem list and verifier tamper floor 940 probes/14 categories.
  Final `check_stage1.py --json` from repository root and `/tmp` reports overall
  **PASS**, `errors=[]` (verifier PASS 23 checks/0 errors/940 probes/14
  categories/0 failures, pytest 9 passed, visualize ok=true/3 SVGs/errors=[],
  Lean compile rc0 and all five theorem axioms standard only with no forbidden
  tokens). An earlier pre-refresh run had failed only on then-stale manifest
  fields. Gate and probe counts are validation scaffolding, not progress
  measures.
- **Scope exclusions.** No physical curvature, relativity, quantum, gravity,
  agency, evolutionary-selection or spatial-dimension claim is made;
  low-diameter star/grid topologies are not equated with dimension. Prior local
  threshold growth and RAF/autocatalytic closure literature is acknowledged; no
  novelty claim is made over those general concepts.
