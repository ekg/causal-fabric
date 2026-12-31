# Stage 1 Report — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing vision: `DIRECTION.md`
(read in full with `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`). Pre-work orientation record:
`notes/autonomous_organization/dialectic/stage1/orientation.md`, written at the
start of this second rework before substantive code, data or documentation
changes in the rework; its five points are retained.

## Rework basis and second-auditor corrections

Commit `77d76113` was disapproved by the independent auditor at
`2026-12-31T11:27:30.917Z` (audit `5f14297d-f5b4-4f57-a2fe-cde658fa612c`;
report in `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). All five blockers are addressed in the current
artifacts:

1. **Mandatory orientation (RESOLVED).** `orientation.md` is a pre-work record
   for this substantive second rework: it cites `DIRECTION.md` and records the
   five required points, including the conceptual question, alternative
   explanations, advance/boundary/failure criteria, anti-checklist stance, and
   unresolved items. It explicitly precedes the second-rework code/data/
   documentation changes and states that the earlier first-pass orientation
   process defect is historical, not repeated here. It no longer says the
   orientation precedes only documentation work.
2. **Genuinely distinct approaches (RESOLVED with explicit reclassification).**
   - **Family A (generational scaffold/role)** remains an independent
     role-catalyzed site-colour organization mechanism.
   - **Family C (adaptive topology-register network)** is the second independent
     mechanism: node-activity sites and edge-register sites, with uniform
     one-site-write `bond`/`activate`/`disrupt` events. Edge registers alter
     which node-activation events are causally enabled; they are not site-colour
     relabelings.
   - **Family B (resource condensation)** is explicitly reclassified as
     `cost_model_boundary_delayed_projection`, **not** an independent mechanism.
     Projection evidence (all four graphs path/cycle/star/grid2x3):
     - Projection map: condensation `VAC(0)->VAC(0)`, `RAW(1)->RAW(1)`,
       `DOUBLE(2)->VAC(0)` (vacant), `CAT(3)->SCAF(2)`, `ROLE(4)->ROLE(3)`.
     - Projected condensation reachable states equal the generational
       reachable states and the generational-no-catalyze reachable states on
       all four graphs (path 983, cycle 1217, star 1296, grid2x3 1296 states).
     - After hiding projected-unchanged transitions, the projected
       condensation transition relation equals the generational no-catalyze
       transition relation exactly on all four graphs
       (6661/8866/8788/9828 edges on path/cycle/star/grid2x3 respectively).
     - The full generational family has extra catalyze transitions that
       condensation cannot reproduce: 623/756/709/733 on
       path/cycle/star/grid2x3 respectively.
     - On each graph there are 28 organization count profiles (scaffold/catalyst
       count, role count), 27 non-empty; every non-empty profile has
       condensation minimum events equal to generational count-only minimum
       events + 1 (empty profile 0 vs 0). Condensation goal minimum is 6 vs
       generational count-only goal minimum 5 (extra +1).
     Condensation's exact data are retained as a cost-model boundary/delayed
     projection, not as independent-mechanism evidence.
3. **Recovery is witness-relative and honest about its boundary (RESOLVED).**
   The old selected-witness recovery fields are renamed explicitly:
   `witness_final_state_recovery`, `witness_all_single_site_recoverable`,
   `witness_max_repair_cost`; `all_reachable_goal_damage_recovery` is a separate
   exhaustive analysis. Full numbers are in the recovery boundary section below.
   Selected-witness 1-event recovery is no longer generalized; condensation
   path6 has 53 of 560 all-reachable damage cases requiring >1 event (max 3),
   with example goal `[3,4,3,3,4,0]`, disrupt site 0, 3 events
   `disrupt_1,grow_catalyst_1,organize_0`. No universal one-step recovery claim
   is made.
4. **Formalization gap (RESOLVED).** `AutonomousDialecticStage1.lean` now
   declares five theorems: the three shared one-site-write bounds plus
   `condensation_priming_lower_bound` (disjoint structure/primed predicates;
   initially no structure/primed; new structure requires a structure neighbor
   or a primed old write-site value; with `k>=1` final structure sites, word
   length `>= k+1`, matching `CAT|ROLE` structure/`DOUBLE` primed and the
   `k+r+1` condensation lower bound) and
   `adaptive_topology_spanning_lower_bound` (disjoint node/edge site sets and
   predicates; initially at most one active node and no active edge; final all
   `Nnodes` active and at least `Nnodes.card - 1` edge-active sites in `Nedges`
   => word length `>= 2*(Nnodes.card - 1)`, matching the adaptive n-node
   node+edge spanning lower bound `2(n-1)`). All five compile rc0 and use only
   standard axioms. `theorem_map.tsv` has one row for each theorem with
   statement, assumptions, operational correspondence and axioms.
5. **Numerical inconsistency corrected (RESOLVED).** The generational
   equal-cost comparison saves **one** event (removed post-prefix remaining 5
   vs retained 4; total minimum 7 vs 6), not two. Condensation saves two
   events (removed post 6 vs retained 4; total 9 vs 7); the adaptive topology
   comparison saves one event (removed post 6 vs retained 5; total 8 vs 7).
   All Stage-1 notes now use these values; no document claims that both
   families save two events.

## Evidence base (current artifacts)

- `generational_organization.py` sha256
  `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700`
  (44025 bytes).
- `resource_condensation.py` sha256
  `2dba873c0e1974cecff2d38bd36afa15454ea40d92501f9a4be001eb0bf78922`
  (27131 bytes); classified in `cross_family.py` as
  `cost_model_boundary_delayed_projection` (module-local rules remain
  token-staging gather/condense/grow/organize).
- `adaptive_topology_organization.py` sha256
  `63c19997c6939cdb06fb792dcfb0919b92e0dab93c35a43c63b6b952391327f5`
  (41435 bytes).
- `cross_family.py` sha256
  `82f2df5e8fa6d07caaa679434eca3328e650b6ae0c198a8943bad14cb34a4e03`
  (42669 bytes); `run_all.py` sha256
  `0bd589852651fa0a169b963ac4c2b7a5ae1d1c35f35c40d652d85ebbe06b1f0e`
  (19206 bytes).
- `AutonomousDialecticStage1.lean` sha256
  `eb039f3c9bb3ec0d1d6c85b3118e5b7cd36d1bbcc9edeb5711b47acbaa1a8948`
  (20902 bytes).
- Stored `data/raw.json` schema `autonomous_dialectic_stage1_v1`, 404983 bytes,
  sha256 `7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`, 75576
  bytes, sha256
  `01478a800306628225164e808dd8bdc42afd613ff616ae4b980782e8d0c39bc7`.
  `results.data_files.raw.json` equals the raw hash. Direct
  `generational_organization.build_study()`,
  `resource_condensation.build_study()`,
  `adaptive_topology_organization.build_study()`,
  `cross_family.build_study()`, and `run_all.build_raw()` all equal stored
  `data/raw.json`; `run_all.build_summary(...)` equals stored
  `results.json["summary"]`.
- Visualizations: 3 SVGs, `visualize.py --check --json` reports `ok=true`,
  `checked_svg_count=3`, `errors=[]`,
  `raw_sha256=7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f`,
  `semantics_sha256=31304fb0522901a0e9fd64e9cd9dec9cee1982aec6d67988c79bcdbfef837604`,
  `metadata_sha256=1b55d62018edbf2b33f13a0193d73307377f3232bef92987d8289a5c16df2fe7`.
  SVG hashes: `generational_growth.svg`
  `fca46b3e8052b7bda7b8df6111ddd3930bff68264f2ca185bb648d6f5809ce99`,
  `family_comparison.svg`
  `7ec4b79f771c23191e4d6b1140d64df12c5747e0a69a79202ff43aaff260b580`,
  `rule_scale_boundaries.svg`
  `bbe53bb5f35b42f1e71c8ab5276bcf95c30caa6f2a5be0a9d38dadbdd6fb3bc4`.
- Current gate-file hashes/timestamps and exact command outputs are recorded in
  `evidence_record.md`; `manifest.json` is regenerated over every required
  Stage-1 artifact after all notes are finalized, and the final
  `check_stage1.py --json` run passes from repository root and `/tmp`.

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

| topology | intact min | count-only | prevented | removed total | first role intact / removed | witness recovery |
|---|---:|---:|---|---:|---|---|
| path6 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, max 1 |
| cycle6 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, max 1 |
| grid2x3 | 5 | 5 | unreachable | 7 | 2 / 4 | 5 sites, max 1 |
| star6 | unreachable (1296 states) | 5 | unreachable | null (alternating goal unreachable) | 2 / 4 | no goal state |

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
  structure therefore saves **one** event in the generational comparison
  (post 5 vs 4; total 7 vs 6), not two. On star6 the alternating-goal values
  are null; retained idle no-op and removed return-to-initial still hold.
- **Rule/representation variants:** path6 `no_catalyze` min 7 (count-only 5;
  witness uses `disrupt_2`), `no_grow` min 5, `role_scaffold_only` min 5;
  symbolic relabeling preserves min 5 and the same witness
  (`representation_invariant=true`, `witnesses_equal=true`). Grid2x3 with
  `catalyze` disabled reaches alternating goal in 5 via
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final chain `[2,1,4,3]`, zero
  catalyze events. Thus final adjacency does not establish causal generation by
  catalysis; catalysis saves two events on path6 (7 vs 5) but is not a
  universal necessity for final adjacency.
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

## Family C — adaptive topology-register network (distinct mechanism)

`adaptive_topology_organization.py`: n=4 default world with node-activity sites
0..3 and edge-register sites 4..9 for pairs
`{01:4,02:5,03:6,12:7,13:8,23:9}` (pair order 01,02,03,12,13,23). Binary state
space has `10` sites => `2^10 = 1024` states (all 1024 reached from initial in
the accessibility enumeration). Initial state: only node 0 active, all edge
registers off; no supplied active topology. Uniform one-site-write local
events:

- `bond_ij` (i<j): reads node i, node j and old edge register e_ij; if node i
  active, node j inactive and e_ij off -> e_ij=1;
- `activate_ij` (i<j): reads node i and edge e_ij; if node i active and e_ij
  on -> node j=1;
- `disrupt_edge_ij`: writes e_ij=0; `disrupt_node_i`: writes node i=0.

Goal: all n nodes active, at least n-1 active edge registers, and the active
edge graph (undirected connectivity over active edge registers) is connected
spanning all n nodes. This is structurally distinct from site-colour
scaffold/catalyst/role: edge registers are topology-register sites read by
activation events, not node colour values.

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
  requiring a distinct one-site write, so `>=2(n-1)` events.
- **Classification:** `distinct_autonomous_topology_register_mechanism`,
  `independent_organizational_mechanism=true`,
  `isomorphic_to_site_color_baselines=false`.

## Recovery boundary (all-reachable versus selected-witness)

Selected-witness recovery is measured only from the final goal state of the
selected optimal witness and is explicitly named
`witness_final_state_recovery`/`witness_all_single_site_recoverable`/
`witness_max_repair_cost`. `all_reachable_goal_damage_recovery` separately
enumerates every state reachable from initial, every reachable goal state, and
every active structure site in each goal state; it applies `disrupt_i` and
computes exact minimum local events to any goal state via multi-source reverse
BFS over the full finite product state space.

- **Generational (Family A):** all-reachable goal-damage cases all recover
  within one event (max repair cost 1; 0 cases >1; 0 unrecoverable):
  `path` 137 cases (117 at cost 1, 20 already satisfy goal at cost 0; 25
  reachable goal states); `cycle` 240 (204/36; 44 goal states); `grid2x3` 294
  (250/44; 54 goal states); `star` 0 cases (`all_recover_in_1=null`, vacuous
  because no reachable alternating-chain goal exists). These are exact
  exhaustive statements for those finite graphs and goal predicates, not a
  universal claim.
- **Condensation (Family B):** all-reachable recovery has >1-event cases on
  every graph: `path` 560 cases across 105 reachable goal states, 387 at cost
  1, 53 requiring >1 (max 3), 120 cost 0 (disrupted state already satisfies
  goal), 0 unrecoverable; example reachable goal state `[3,4,3,3,4,0]`,
  disrupting site 0 needs 3 events `disrupt_1,grow_catalyst_1,organize_0`.
  `cycle` 610 cases, 34 >1; `star` 610, 114 >1; `grid2x3` 660, 20 >1; all four
  have max repair cost 3 and `all_recover_in_1=false`.
- Accordingly, no universal one-step recovery claim is made; the selected
  witness final state happens to recover every active structure site in 1
  event for Family A path/cycle/grid2x3 and Family B all four graphs, but this
  is witness-relative.

## Cross-family synthesis

Direct `cross_family.build_study()` runs without compatibility wrappers,
reading `first_role_removed_total` directly (4 generational, 6 condensation);
`cross_family_module_note` is absent. `run_all.build_raw()` equals stored
`data/raw.json` and `run_all.build_summary(...)` equals stored
`results.json["summary"]`. The synthesis records 10 shared principles, 6
tension keys (`autonomous_vs_supplied`, `cumulative_not_isolated`,
`intact_prevented_removed`, `physical_lifts`,
`rules_topology_representation_scale`, `universal_necessity`) and 6
counterexamples (condensation delayed projection, recovery selected-witness
non-generalization, adaptive bond-disabled, adaptive activate-disabled,
adaptive edge-count/connectivity, adaptive oriented-bond boundary).

Mechanism classification is explicit: Family A role-catalyzed generational
scaffold/role (`independent_role_catalyzed_generational_scaffold_mechanism`)
and Family C adaptive topology-register network
(`distinct_autonomous_topology_register_mechanism`) are the two independent
mechanisms; Family B is `cost_model_boundary_delayed_projection`
(`independent_organizational_mechanism=false`). Matched controls with idle
site/register cost hold prefix cost fixed: Family A retained post 4/total 6 vs
removed 5/7 (matched budget 6 true/false; no-op 7); Family B retained 4/7 vs
removed 6/9 (matched 7 true/false; no-op 9); Family C retained 5/7 vs removed
6/8 (matched 7 true/false; no-op 8). Shared principles are scoped to the
declared finite worlds and boundary cases; no universal necessity claim is
made.

## Formalization (Lean; five theorems)

`experiments/autonomous_organization/dialectic/stage1/
AutonomousDialecticStage1.lean` compiles rc0, has no forbidden tokens
(`sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`), and was checked by
`#print axioms` in a read-only probe with these results:

- `first_writer_necessity`: axioms `propext, Quot.sound`. Statement: for finite
  `n`, any `Q`, deterministic one-site-write `LocalEvent`s, successful word
  `runLocal x word = some y`, if `active (x i)=false` and `active (y i)=true`,
  then `∃ e ∈ word, e.write = i`. Assumptions: single write site per event;
  `runLocal` stops at first disabled event. Correspondence: local-event core
  `apply_event`/`run_word` one-site writes in `autonomy_core.py`.
- `autonomous_accumulation_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: `(activeSites active y \ activeSites active x).card ≤
  word.length`. Assumptions: same local-event semantics; distinct newly active
  sites need distinct write-event occurrences. Correspondence: cumulative
  structure counts for all families (e.g. 5 generational, 5 condensation, 7
  adaptive active sites).
- `combined_structure_growth_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement:
  `((structureSites p q y) \ (structureSites p q x)).card ≤ word.length` for
  arbitrary predicates `p,q`. Correspondence: `SCAF ∨ ROLE` in Family A and
  `CAT ∨ ROLE` in Family B structure-site lower bounds.
- `condensation_priming_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: with `isStruct`/`primed` disjoint predicates, no
  initially structure/primed sites, and every rule output that is structure
  requiring either a read neighbour already structure or the old write site
  primed, any successful word ending with `k≥1` structure sites has
  `k+1 ≤ word.length`. Correspondence: Family B `structure = CAT∨ROLE`,
  `primed = DOUBLE`; the initial `gather` write primes `DOUBLE` before the
  first `condense`/`grow_catalyst` structure event, yielding `k+r+1`
  condensation lower bound (matches exact n6 BFS 2,3,4,5,6 and 189 schedules).
- `adaptive_topology_spanning_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement: with disjoint node/edge site sets
  and disjoint predicates, initial node-active sites `≤1` and no edge-active
  sites, and final state activating all `Nnodes` and at least
  `Nnodes.card-1` edge-active sites in `Nedges`, `2*(Nnodes.card-1) ≤
  word.length`. Correspondence: Family C node-activity sites 0..n-1 and edge
  registers, giving `2(n-1)` lower bound (n=4 min 6, n=5 min 8, n=6/7
  schedules 10/12); graph connectivity remains a separate goal clause.

`theorem_map.tsv` contains all five rows with statement, assumptions,
correspondence and axiom columns. `check_stage1.py` checks all five theorem
names and statement tokens; `verifier.py` declares five source theorems, and
`results.summary.lean_theorems` now records all five (verifier
`lean_recorded_discrepancies=[]`).

## Verification status (observed during this rework)

- `verifier.py --json`: **PASS**, rc0, **19 checks**, `errors=[]`,
  **768 tamper probes** across **13 categories**, `tamper_failures=[]`;
  `lean_source_declared_theorems` all five, `lean_source_forbidden_tokens=[]`.
  Check categories: `adaptive_topology`, `auditor_rework`, `auditor_rework2`,
  `condensation_projection`, `condensation_rule_scale`,
  `condensation_topology`, `cross_family`, `generational_rule_scale`,
  `generational_topology`, `lean_theorems`, `recovery_boundary`, `results`,
  `results_hash`.
- `pytest -q .../test_stage1_contract.py`: **8 passed** (8 contract test
  functions, no cache/bytecode writes by this run).
- `visualize.py --check --json`: **ok=true**, 3 SVGs, `errors=[]`, raw hash
  `7302ed6d...`, semantics hash `31304fb0...`, metadata hash `1b55d620...`.
- Lean: compile rc0; five-theorem axiom probe rc0 with axiom sets listed above.
- `check_stage1.py --json`: **overall PASS**, `errors=[]`, from repository
  root and from `/tmp`; all five Lean theorems compile rc0 with standard
  axioms only. `manifest.json` is regenerated over all required Stage-1
  artifacts (all nine notes, root governance docs and agenda, code/Lean
  including `adaptive_topology_organization.py`, data, visualizations, and
  the mandatory discovery note) with `claim_count=11`, current
  `claim_sha256`, the exact five-theorem list, and verifier tamper floor 768
  probes / 13 categories. No stale pre-rework manifest remains.

## Prior-art context (context only; no novelty claim)

Primary sources were fetched and read directly (search results used only as
leads):

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010). Section 2
  defines reflexively autocatalytic (RA), F-generated (F), and RAF sets and
  states RAF is necessary but not sufficient for life/heredity. Used as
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

## Scope, open questions, no overclaims

Finite deterministic exact local-event worlds; event count is the cost, not a
clock; no primitive global clock, metric, lattice, physical substrate,
curvature, quantum, gravity, agency, evolutionary-selection or spatial-dimension
claim. Low-diameter star/grid topologies are not equated with dimension. Open:
general arbitrary-rule/stochastic/continuous/infinite-state/asymptotic
organization theory, universal scaffold/catalyst/topology necessity, observer-
relative discovery, shared universal fabric-response laws, and all
physical/quantum/gravity lifts (requiring explicit additional axioms). Counts
of checks, probes, schedules, theorems and tests are validation scaffolding,
not conceptual progress measures.
