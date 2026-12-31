# Stage 1 Dispositions — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. The independent auditor disapproved
commit `77d76113` (verdict `disapproved`, `at=2026-12-31T11:27:30.917Z`,
auditId `5f14297d-f5b4-4f57-a2fe-cde658fa612c`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). Each second-auditor blocker, prior first-auditor
rework item, prior-reviewer correction and agenda/seed item is disposed below
with measured evidence. Validation counts are scaffolding, not conceptual
progress.

## Second-auditor rejection findings (all resolved)

1. **Mandatory orientation — RESOLVED.** `orientation.md` is now a pre-work
   record for this substantive second rework. It cites `DIRECTION.md` and
   states the five AGENTS/DIRECTION points: conceptual question; alternative
   explanations/competing formulations/assumptions; conceptual advance,
   boundary result or failure; avoidance of theorem/tamper/certificate/
   checklist count progress; unresolved questions and possible redirection. It
   explicitly says it precedes any substantive code, data or documentation
   edits in this rework and no longer says it precedes only documentation work.
   The earlier first-pass orientation process defect is recorded as history,
   not repeated.
2. **Insufficiently distinct approaches — RESOLVED with two independent
   mechanisms and one reclassified cost boundary.**
   - **Family C adaptive topology-register network is the second independent
     mechanism** (`adaptive_topology_organization.py`; classification
     `distinct_autonomous_topology_register_mechanism`,
     `independent_organizational_mechanism=true`,
     `isomorphic_to_site_color_baselines=false`). n=4 world has node-activity
     sites 0..3 plus edge-register sites 4..9 (01,02,03,12,13,23), 10 binary
     sites => `2^10=1024` states, initial only node 0 active and all edges off.
     Uniform one-site-write events `bond_ij` (edge off -> on when lower node
     active, higher node inactive), `activate_ij` (reads node i and edge e_ij;
     writes node j active), `disrupt_edge_ij`, `disrupt_node_i`. Goal: all 4
     nodes active, >=3 active edges, connected spanning. Edge registers are
     topology registers altering causal enablement, not site-colour relabeling.
     Exact results: intact min 6 witness
     `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23` (active
     site counts 1..7 strictly cumulative); prevented all-inactive unreachable
     (states 1); removed `bond_01,disrupt_edge_01` cost 2 returns initial and
     total 8; equal-cost idle edge23 retained `bond_01,disrupt_edge_23` vs
     removed `bond_01,disrupt_edge_01` (cost 2) gives retained post 5/total 7
     (active edge `01`, node0) vs removed post 6/total 8, matched budget 7
     retained true/removed false, no-op `disrupt_edge_23,disrupt_edge_23`
     total 8 equals removed; `bond_disabled` unreachable (states 2),
     `activate_disabled` unreachable (states 16); causal accessibility: initial
     enabled activates `[]`, initial bonds `[bond_01,bond_02,bond_03]`,
     no-bond reachable states 2 with max active nodes 1 and no enabled
     activate, zero-edge reachable states 16 with no enabled activate, each
     persistent bond enables activation of a new node and persists to goal;
     connectivity counterexample word
     `bond_01,activate_01,bond_12,bond_02,activate_02,bond_03,activate_03,
     disrupt_edge_03` yields state `[1,1,1,1,1,1,0,1,0,0]` (all 4 nodes active,
     3 active edges `01,02,12` but disconnected triangle on 0,1,2, node3
     isolated: connected=false, goal=false); scale n=4..7 schedules 6/8/10/12
     all 4/4 optimal, exact BFS n4 min 6 (155 states explored; 1024-state
     space) and n5 min 8 (2048 explored), lower bound `2(n-1)` node+edge
     writes; oriented-bond boundary with only node3 initial unreachable
     (states 2).
   - **Family B resource condensation is explicitly reclassified** as
     `cost_model_boundary_delayed_projection` with
     `independent_organizational_mechanism=false`, NOT independent mechanism
     evidence. Projection map VAC0->0, RAW1->1, DOUBLE2->0 (vacant),
     CAT3->2 (scaffold), ROLE4->3 (role). On all four graphs
     path/cycle/star/grid2x3: projected condensation reachable states equal
     generational and generational-no-catalyze reachable states
     (983/1217/1296/1296); after hiding projected-unchanged transitions the
     projected condensation transition edge set equals the generational
     no-catalyze relation exactly (6661/8866/8788/9828 edges); full
     generational adds extra catalyze edges 623/756/709/733 that condensation
     cannot reproduce; on each graph 28 organization count profiles exist (27
     non-empty) and every non-empty profile costs exactly +1 condensation event
     (empty profile 0 vs 0); goal min 6 vs generational count-only 5.
     Condensation's own measured results are retained as this cost-model
     boundary (intact 6 all four, prevented unreachable, removed total 9,
     first catalyst 2, first role 3/6, 189/189 schedules optimal, exact n6 BFS
     2,3,4,5,6, raw-organize permitted 141/189 schedules).
   - **Family A role-catalyzed generational scaffold/role** remains the first
     independent mechanism (`independent_role_catalyzed_generational_scaffold_mechanism`).
3. **Recovery overstated — RESOLVED.** Old selected-witness recovery fields
   are renamed `witness_final_state_recovery`,
   `witness_all_single_site_recoverable`, `witness_max_repair_cost`; they are
   explicitly witness-relative. Separate exact
   `all_reachable_goal_damage_recovery` enumerates all reachable goal states and
   all their active structure sites with multi-source reverse-BFS distances.
   - Generational all-reachable: every case recovers within one event (max
     repair cost 1; 0 >1, 0 unrecoverable): path 137 cases across 25 reachable
     goal states (117 cost1, 20 cost0), cycle 240 across 44 (204/36), grid2x3
     294 across 54 (250/44), star 0 cases (`all_recover_in_1=null`, vacuous).
   - Condensation path6: 560 cases across 105 reachable goal states; 387 cost
     1, 53 require >1 (max 3), 120 cost0, 0 unrecoverable; example reachable
     goal state `[3,4,3,3,4,0]`, disrupting site 0 requires 3 events
     `disrupt_1,grow_catalyst_1,organize_0`; cycle 610 cases/34 >1; star 610/
     114 >1; grid2x3 660/20 >1; all max 3, `all_recover_in_1=false`.
   - No universal one-step recovery claim remains; selected-witness 1-event
     recovery is not generalized.
4. **Formalization gap — RESOLVED.** `AutonomousDialecticStage1.lean` now has
   five theorems, all in `theorem_map.tsv` with statements, assumptions,
   operational correspondence and axioms:
   - `first_writer_necessity` (axioms `propext, Quot.sound`);
   - `autonomous_accumulation_lower_bound` (`propext, Classical.choice,
     Quot.sound`);
   - `combined_structure_growth_lower_bound` (same);
   - `condensation_priming_lower_bound` (same): disjoint structure/primed
     predicates, initially no structure/primed, every new structure output
     requires a structure read neighbour or primed old write-site value, `k>=1`
     final structure sites => `k+1 <= word.length`; matches condensation
     `CAT∨ROLE` structure / `DOUBLE` primed and the `k+r+1` law;
   - `adaptive_topology_spanning_lower_bound` (same): disjoint node/edge
     predicate/site sets, initially node-active `<=1` and no edge-active,
     final all `Nnodes` active and `>=Nnodes.card-1` edge-active sites =>
     `2*(Nnodes.card-1) <= word.length`; matches adaptive node+edge lower bound
     `2(n-1)`.
   Compile rc0, no forbidden tokens; axiom probe rc0. Source declares all five,
   `check_stage1.py` audits all five, and `results.summary.lean_theorems`
   records all five (`lean_recorded_discrepancies=[]`).
5. **Numerical inconsistency — RESOLVED.** The generational equal-cost
   comparison saves **one** event (removed post-prefix remaining 5 vs retained
   4; total minimum 7 vs 6), not two. Condensation saves two (post 6 vs 4;
   total 9 vs 7); adaptive saves one (post 6 vs 5; total 8 vs 7). All Stage-1
   notes were audited; no document says both families save two events or
   claims a generic two-event remaining-goal reduction for generational.

## Prior first-auditor rework items (retained, re-verified in current data)

- **Checker preservation allows the exact discovery note — RETAINED.**
  `check_stage1.py` allows only
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` in
  preservation checks; contract test covers allowlist/cwd independence. The
  final checker run passes from repository root and `/tmp`.
- **Star obstruction correction — RETAINED.** Star6 max simple path 3 vertices
  (no 4-vertex simple path); legal witness `nucleate_0,grow_1,disrupt_0,
  role_0,catalyze_3` -> `[3,2,1,2,0,0]`, role0 adjacent newly catalyzed
  scaffold3, chain3 `[1,0,3]`, chain4 `None`; count-only goal 5. Not role
  adjacency inability.
- **Grid no-catalyze final-adjacency boundary — RETAINED.** Grid2x3 reaches
  alternating goal in 5 with catalyze disabled
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final chain `[2,1,4,3]`; final
  adjacency is not causal generation by catalysis (path6 no-catalyze 7 vs 5 is
  a separate cost-saving effect).
- **Equal-cost controls — RETAINED and extended to Family C.** Idle site 5
  retained/removed/no-op controls hold prefix cost fixed in Families A/B; Family
  C uses idle off edge register 23. Absolute values and the one-vs-two event
  correction are above.
- **Condensation organize rule — RETAINED.** `organize 0/1/2 -> 4` if adjacent
  catalyst or role with raw 1 permitted (`organize_allowed_old_states=[0,1,2]`);
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`; disabled if raw
  organize forbidden; 141/189 scale schedules use raw-site organize.

## Prior reviewer P0/P1/P2 corrections (retained)

- **P0 corrected generational scale law — RETAINED.** Minimum events
  `max(L,5)`, capacity `n>=max(L,5)` on path/cycle for even `L>=4`; 24/24
  schedules optimal over n in {5,6,8,10,12}, L in {4,6,8}; exact n6 path BFS
  L4=5/L6=6; counterexamples L6 n8 (6 events, old predicted 7), L8 n9 (8 events,
  old predicted 9 and n>=10 false), L4 n5 (5 events, old n>=6 false).
- **P1 direct cross-family — RETAINED.** Direct `cross_family.build_study()`,
  no compatibility wrapper; `first_role_removed_total` 4/6 direct;
  `cross_family_module_note` absent; 10 shared principles, 6 tension keys, 6
  counterexamples; `run_all.build_raw()` and `build_summary()` equal stored
  data.
- **P2 documentation/manifest — UPDATED FOR CURRENT STATE.** All Stage-1 notes
  now describe current code/data/Lean, adaptive topology, projection
  reclassification and recovery boundary; hashes and claims match current
  artifacts. The manifest is regenerated for all required artifacts
  (`claim_count=11`, current `claim_sha256`, five theorem names, 768 tamper
  probes/13 categories) and the final checker passes from repository root and
  `/tmp`.

## Agenda and seed dispositions

- **Autonomous formation without supply/install — RESOLVED in declared
  worlds.** Family A and Family C start from raw monomers/only node0 active
  with no supplied scaffold/catalyst/role/active topology; Family B data are
  kept as a delayed projection boundary. Family C forms edge registers and
  activates nodes solely via uniform local bond/activate events.
- **Intact/prevented/removed with equal-cost controls — RESOLVED with
  boundaries.** Family A path/cycle/grid2x3 intact 5, prevented unreachable,
  removed total 7, matched budget 5 fails; Family C n=4 intact 6, prevented
  unreachable, removed total 8; Family B (boundary data) intact 6, prevented
  unreachable, removed 9. Equal-cost controls hold prefix cost fixed and show
  structural contributions: A retained 4/6 vs removed 5/7 (saves 1), B 4/7 vs
  6/9 (saves 2), C 5/7 vs 6/8 (saves 1), matched-budget true/false and no-op
  totals equal removed. Star generational alternating-chain boundary recorded.
- **Cumulative organization (not static/noisy/isolated) — RESOLVED in scope.**
  Family A path growth counts 0->5 strictly cumulative and ends in alternating
  chain `[1,2,3,4]`; Family C active node+edge sites 1->7 strictly cumulative,
  final connected spanning goal; Family B structure counts 0->5 across 6
  events retained as delayed projection data. Selected-witness recovery is
  witness-relative; all-reachable recovery boundary recorded honestly.
- **Genuinely distinct mechanisms — RESOLVED.** Family A role-catalyzed
  site-colour generational organization and Family C adaptive topology-register
  edge-formation network are independent mechanisms with different causal
  accessibility structure; Family B is not counted as independent mechanism
  evidence.
- **Rule/topology/representation/scale — PARTIALLY SCOPED.** Generational
  variants/topology/relabeling/`max(L,5)` schedules; condensation variants/
  topology/189 `k+r+1` schedules and raw-organize rule; adaptive bond/activate
  disabled, oriented-bond boundary, connectivity counterexample, scale
  n=4..7 `2(n-1)` with exact n4/n5 BFS. General all-rule/infinite/stochastic
  claims remain open.
- **Lean necessity — RESOLVED for five declarations, SCOPED.** All five
  compiled and axiom-checked; family-specific transition rules other than the
  abstract priming/spanning conditions carried by exact BFS/counterexamples.
- **Counterexamples — RECORDED.** Generational star path obstruction, grid
  no-catalyze adjacency, path6 no-catalyze 7, no-grow/role-only 5, L6n8/L8n9/
  L4n5 scale refutations; condensation threshold1/3, no-grow, no-organize,
  raw-organize boundary, preserved parent direct_raw cited AA-06/autonomy_worlds
  lines 275-282; adaptive bond-disabled, activate-disabled, oriented-bond,
  connectivity counterexample, disruption-erases-edge. These delimit
  assumptions; no universal necessity claim.
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, curvature, quantum, gravity, agency or selection claim; finite
  deterministic local-event worlds only; low-diameter topology not equated with
  dimension.
- **No single scalar / success criteria — RESOLVED in scope.** Cumulative
  growth, alternating chain, connected spanning goal, equal-cost structural
  controls, causal accessibility and all-reachable recovery boundary prevent
  static/noisy/prefix-cost/count-only proxies; counts of probes/schedules/
  theorems/tests are scaffolding.
- **Final gate state — VALIDATED.** `verifier.py --json` PASS 19 checks/0
  errors/768 tamper probes/13 categories/0 failures; pytest 8 passed;
  visualize ok=true 3 SVGs; Lean direct compile/axioms rc0; direct build/data
  consistency matches. `manifest.json` is regenerated over all required
  Stage-1 artifacts (claim_count=11, current `claim_sha256`, five theorem
  names, tamper floor 768 probes/13 categories) and final
  `check_stage1.py --json` passes from repository root and `/tmp` with
  `overall=PASS` and `errors=[]`.
