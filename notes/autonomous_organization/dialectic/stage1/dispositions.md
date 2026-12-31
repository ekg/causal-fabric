# Stage 1 Dispositions — Autonomous Organization Dialectic (third auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. The independent auditor disapproved
commit `0305b9a0` (verdict `disapproved`,
`at=2026-12-31T12:47:25.735Z`, auditId
`eb287de8-666e-4886-8feb-4d41c247c53f`; report in
`.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). Each third-auditor blocker, prior second/first
auditor rework item, prior-reviewer correction and agenda/seed item is disposed
below with measured evidence. Validation counts are scaffolding, not conceptual
progress.

## Third-auditor rejection findings (all addressed)

1. **Vacuous condensation proof — RESOLVED.** The prior Lean theorem at
   `AutonomousDialecticStage1.lean:303–307` quantified over every
   `LocalEvent` and an abstract structural premise, admitting an unrestricted
   constant structure-writing event with no reads; that contradicted the
   initial priming conditions and was independently proved inconsistent. The
   current Lean file defines the concrete admissible resource-condensation
   semantics matching `resource_condensation.py`:
   - token values `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4`;
   - `CondRuleTag` constructors `gather (threshold)`, `condense (threshold)`,
     `growCatalyst`, `organize`, `disrupt`
     (`derive DecidableEq, Repr`);
   - `condRule`: `gather` -> `DOUBLE` iff old `VAC` and raw count >= threshold;
     `condense` -> `CAT` iff old `DOUBLE` and raw count >= threshold;
     `growCatalyst` -> `CAT` iff old in `{VAC,RAW,DOUBLE}` and reads a `CAT`;
     `organize` -> `ROLE` iff old in `{VAC,RAW,DOUBLE}` and reads a `CAT` or
     `ROLE`; `disrupt` -> `VAC`;
   - `CondAdmissible e := ∃ tag : CondRuleTag, e.rule = condRule tag`;
   - `constantCatEvent_not_admissible : ∀ n w, ¬ CondAdmissible
     {read := [], write := w, rule := fun _ _ => some CAT}` proves the
     arbitrary constant structure writer is excluded;
   - `condRule_structure_write` and
     `admissible_structure_write_primed_or_neighbor` prove every admissible
     structure write (`CAT` or `ROLE`) either reads an already-structure
     neighbor or overwrites old `DOUBLE`; `isStructureVal_primed_false` records
     structure/primed disjointness; `condRule_nil_vac_ne_cat` records that no
     admissible rule writes `CAT` from `[]` and `VAC`;
   - `condensation_priming_lower_bound` assumes `runLocal x word = some y`,
     initial tokens all in `{VAC,RAW}`, every event in `word` `CondAdmissible`,
     `k >= 1` and `k <= (activeSites isStructureVal y).card`, and proves
     `k + 1 <= word.length`. There is no universal every-`LocalEvent`
     premise and no abstract `isStruct`/`primed` hstep.
   Nonvacuity and correspondence witnesses: `cond_rule_examples` evaluates all
   five rule tags (`disrupt [RAW,CAT] DOUBLE = VAC`; `gather 2 [RAW,RAW] VAC =
   DOUBLE`; `condense 2 [RAW,RAW] DOUBLE = CAT`; `growCatalyst [RAW,CAT] RAW =
   CAT`; `organize [ROLE,VAC] DOUBLE = ROLE`); `cond_run_witness` runs path6
   `condInit = [RAW,VAC,RAW,VAC,VAC,VAC]` under
   `condWord = [gather_1,condense_1,grow_catalyst_2,organize_0]` to
   `condFinal = [ROLE,CAT,CAT,VAC,VAC,VAC]` with `cond_structure_count`
   `= 3`; `cond_admissible_witness` proves all four events admissible,
   `cond_init_witness` proves initial `{VAC,RAW}`, `cond_disrupt_run_witness`
   is a valid `disrupt` no-op, and `condensation_witness_lower_bound` proves
   tight `3 + 1 <= 4`. Compile rc0; `#print axioms` gives standard axioms
   `propext, Classical.choice, Quot.sound`; `theorem_map.tsv` updated to the
   exact new statement, assumptions, correspondence, witnesses and axioms.
2. **Adaptive proof cannot instantiate binary model — RESOLVED.** The prior
   lines required value-only predicates and no initially edge-active value;
   because the binary initial state contains both `0` and `1`, neither value
   could represent an active edge, and the premises were inconsistent for the
   binary model. The current Lean file uses site-indexed predicates
   `nodeActive edgeActive : Fin nsites → Q → Bool`, defines
   `activeSitesIdx`, `siteStructureSites`, `site_new_active_mem_writes`,
   `site_indexed_accumulation_lower_bound` and
   `site_indexed_combined_structure_growth_lower_bound`.
   `adaptive_topology_spanning_lower_bound` has premises: disjoint
   `Nnodes`/`Nedges`; initial `(activeSitesIdx nodeActive x).card <= 1`; no
   edge-active site `∀ i, edgeActive i (x i) = false`; final
   `∀ i ∈ Nnodes, nodeActive i (y i) = true`; and
   `Nnodes.card - 1 <= (Nedges.filter (fun i => edgeActive i (y i) = true)).card`;
   conclusion `2 * (Nnodes.card - 1) <= word.length`. Connectivity is NOT
   assumed. The concrete binary `Bool` witness uses 10 sites `0..9` (nodes
   `0..3`, edge registers `4..9` in order 01,02,03,12,13,23):
   `adaNodeActive i v = decide(i.val < 4) && v`,
   `adaEdgeActive i v = decide(4 <= i.val) && v`; `adaInit` only site 0
   `true`; `adaFinal` sites 0,1,2,3,4,7,9 `true`; `adaWord` =
   `[bond_01,activate_01,bond_12,activate_12,bond_23,activate_23]` via
   `adaBondEvent`/`adaActivateEvent` with exact `adaBondRule`/`adaActivateRule`.
   All premises are proved by `decide`: `ada_run_witness`,
   `ada_hpartition`, `ada_hinitNode`, `ada_hinitEdge`, `ada_hfinalNodes`,
   `ada_hfinalEdges`. `adaptive_witness_lower_bound` gives tight
   `2*(4-1) <= 6`; `ada_witness_counts` proves 4 node sites, 3 active edge
   sites, word length 6. No value-only predicate claim remains; the theorem and
   correspondence are exact in `theorem_map.tsv`; axioms are
   `propext, Classical.choice, Quot.sound`.
3. **Representation claim contradicted — CORRECTED.** The earlier claim in
   `cross_family.py` that node-colour updates cannot reproduce activation
   enablement is deleted/refuted. `adaptive_topology_organization.py` now
   implements `_build_node_colour_encoded_world` and
   `site_local_node_colour_encoding`: 4 node-colour sites with alphabet sizes
   2/4/8/16; each node colour `j` packs own activity (bit0) plus incoming edge
   bits `e_{ij}` at target endpoint `j` (node0: activity; node1:
   activity/e01; node2: activity/e02/e12; node3: activity/e03/e13/e23); 22
   actions (6 `bond`, 6 `activate`, 6 `disrupt_edge`, 4 `disrupt_node`), one
   write per event, site-local. Exhaustive verification over all
   `1024 states * 22 actions = 22,528` state/action pairs: enabled 12,544,
   disabled 9,984, enabled discrepancies 0, disabled discrepancies 0,
   transition discrepancies 0, changed-node-colour histogram
   `{0: 5888, 1: 6656}`, max changed node colours 1, goal-predicate
   discrepancies 0, bijection verified, encoded intact minimum 6 with the same
   witness `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`;
   `separate_edge_register_sites_intrinsically_necessary = false`,
   `site_local_richer_node_colour_encoding_equivalent = true`. The distinction
   from the specific family A/B baseline rule families remains plausible
   (different rule table, causal role and goal) but does NOT rest on separate
   edge registers being intrinsically necessary. The supplied-vs-emergent
   structure is also made explicit:
   `potential_interaction_structure = all_pairs_complete_supplied` (one binary
   edge register and bond/activate/disrupt_edge events indexed over every
   unordered pair `i<j` plus the declared read-index/action structure) is a
   declared supplied specialization; active links/topology (which edge
   registers turn on during a run and alter causal accessibility; initial
   active links `[]`) are emergent. No claim is made that fixed graph topology
   or rule-index/interaction structure is fully absent. Report, ASSUMPTIONS,
   shared principles and counterexamples updated; the
   `separate_edge_register_sites_not_intrinsically_necessary` counterexample is
   recorded.
4. **Adaptive recovery boundary missing — ADDED.** `adaptive_topology_
   organization.all_reachable_goal_damage_recovery` now enumerates all 1024
   reachable states, all 38 reachable goal states (goal edge-count distribution
   `{3:16,4:15,5:6,6:1}`), and all 296 active node/edge-site damage cases;
   multi-source reverse BFS gives histogram `{cost0:84, cost1:96, cost2:18,
   cost3:60, unrecoverable:38}`; all 38 unrecoverable are `disrupt_node_0`;
   max recoverable repair cost 3; `all_recover_in_1 = false`; forward-BFS
   independent check passed 258 recoverable + 38 unrecoverable with 0
   discrepancies. Cost-3 example goal `[1,1,1,1,0,0,1,0,1,1]`,
   `disrupt_edge_03` -> `[1,1,1,1,0,0,0,0,1,1]`, repair `[disrupt_node_1,
   bond_01,activate_01]`; cost-2 example same goal `disrupt_node_1` ->
   `[1,0,1,1,0,0,1,0,1,1]`, repair `[bond_01,activate_01]`; irrecoverable
   example `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`. Cross-family recovery
   comparison now integrated in `cross_family.recovery_boundary_comparison`:
   Family A all cases recover <=1 (path 137/25, cycle 240/44, grid2x3 294/54,
   star 0/vacuous); Family B path6 560/105 goals with 387 cost1, 53 >1 max 3
   (`[3,4,3,3,4,0]` disrupt_0 -> `disrupt_1,grow_catalyst_1,organize_0`),
   cycle 610/34 >1, star 610/114, grid2x3 660/20; Family C only 96/296 cost1,
   60 cost3, 38 irrecoverable node-0 disruptions. This materially qualifies the
   sustained-organization synthesis: selected-witness recovery does not
   generalize and no universal repair claim is made. Recovery is to any
   goal-predicate state, not exact state restoration.

## Prior second-auditor rework items (retained and updated for third rework)

- **Mandatory orientation — RETAINED.** `orientation.md` is the already
  compliant third-rework pre-work orientation citing `DIRECTION.md` and
  retaining the five AGENTS/DIRECTION points; it explicitly records the
  alternatives (richer node colours; supplied potential read index; condensation
  projection boundary; possible multi-event/irrecoverable recovery; consistent
  admissible/site-indexed Lean premises), the anti-checklist criterion and the
  unresolved items. It was retained unaltered by this documentation worker.
- **Distinct approaches — RETAINED with representation qualification.**
  Family A role-catalyzed generational scaffold/role is the first distinct
  mechanism. Family C adaptive topology-register network is a second distinct
  mechanism from the specific A/B baseline rule families (different rule table,
  causal role and goal), with exact causal accessibility and scale results; its
  substantive structure is causal-accessibility enablement by autonomously
  formed active links, not an intrinsic separate-register claim (site-local
  richer node-colour encoding reproduces all 22,528 pairs). Family B resource
  condensation is explicitly `cost_model_boundary_delayed_projection`
  (`independent_organizational_mechanism=false`), not independent mechanism
  evidence: projection VAC0->0, RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3 makes
  projected reachable states equal on all four graphs and projected edge sets
  equal the generational no-catalyze relation (6661/8866/8788/9828 edges); full
  generational adds extra catalyze edges 623/756/709/733; 28 profiles (27
  nonempty) each cost +1, goal 6 vs 5.
- **Recovery overstated — RESOLVED and extended to C.** Selected-witness fields
  are witness-relative; `all_reachable_goal_damage_recovery` is separate exact
  multi-source reverse BFS. Family A all-reachable <=1 (max 1, 0 >1, 0
  unrecoverable; star vacuous); Family B path6 560 cases/105 goals (387 cost1,
  53 >1 max 3, 120 cost0, 0 unrecoverable; cycle 610/34, star 610/114,
  grid2x3 660/20, all max 3, all_recover_in_1 false); Family C 296 cases/38
  goals (histogram above; 38 irrecoverable node-0; 60 cost3; 96 cost1; max
  recoverable 3; all_recover_in_1 false). No universal one-step/repair claim.
- **Formalization gap — RESOLVED for current exact statements.** Five Lean
  theorems compile rc0 with standard axioms only; `theorem_map.tsv` has all
  five exact rows; `results.summary.lean_theorems` records all five names;
  source/checker audit all five (`first_writer_necessity`,
  `autonomous_accumulation_lower_bound`,
  `combined_structure_growth_lower_bound`,
  `condensation_priming_lower_bound`,
  `adaptive_topology_spanning_lower_bound`). The condensation and adaptive
  statements were further revised in this third rework (admissible concrete
  rules/site-indexed predicates/witnesses) as detailed above. Concurrent
  verifier worker finalized gate files (verifier 23 checks/940 probes/14
  categories, tests 9 passed); the final-gates worker completed the
  `manifest.json` refresh and final checker PASS from repository root and
  `/tmp`.
- **Numerical inconsistency — RESOLVED.** Generational equal-cost saves **one**
  event (retained post 4/total 6 vs removed 5/7), condensation saves two
  (4/7 vs 6/9), adaptive saves one (5/7 vs 6/8); no-op totals 7/9/8 equal
  removed totals; no stale generic "two events" claim remains.

## Prior first-auditor and reviewer corrections (retained)

- **Checker preservation allowlist — RETAINED.** `check_stage1.py` allows only
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` in
  preservation checks; contract test covers allowlist/cwd independence; final
  checker run is owned by final-gates worker.
- **Star obstruction — RETAINED.** Star6 max simple path 3 vertices (no 4-vertex
  simple path); legal witness `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3`
  -> `[3,2,1,2,0,0]`, role0 adjacent newly catalyzed scaffold3, chain3
  `[1,0,3]`, chain4 `None`; count-only goal 5; not role adjacency inability.
- **Grid no-catalyze final-adjacency boundary — RETAINED.** Grid2x3 reaches
  alternating goal in 5 with catalyze disabled
  `nucleate_1,grow_0,grow_3,role_2,role_4`, final chain `[2,1,4,3]`; final
  adjacency is not causal generation by catalysis (path6 no-catalyze 7 vs 5 is
  a separate cost-saving effect).
- **Equal-cost controls — RETAINED and includes C.** Idle site/register
  retained/removed/no-op controls hold prefix cost fixed; values A 4/6 vs 5/7,
  B 4/7 vs 6/9, C 5/7 vs 6/8; matched budgets 6/7/7 true/false; no-op 7/9/8.
- **Condensation organize rule — RETAINED.** `organize 0/1/2 -> 4` if adjacent
  catalyst or role with raw 1 permitted (`organize_allowed_old_states=[0,1,2]`);
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`; disabled if raw
  organize forbidden; 141/189 scale schedules use raw-site organize.
- **P0 corrected generational scale law — RETAINED.** Minimum events `max(L,5)`,
  capacity `n>=max(L,5)` on path/cycle for even `L>=4`; 24/24 schedules optimal
  over n in {5,6,8,10,12}, L in {4,6,8}; exact n6 path BFS L4=5/L6=6;
  counterexamples L6 n8 (6 events, old predicted 7), L8 n9 (8 events, old
  predicted 9 and n>=10 false), L4 n5 (5 events, old n>=6 false).
- **P1 direct cross-family — RETAINED and counts refreshed.** Direct
  `cross_family.build_study()`, no compatibility wrapper;
  `first_role_removed_total` 4/6 direct; `cross_family_module_note` absent;
  current counts 11 shared principles, 6 tension keys, 9 cross counterexamples
  (including separate-edge-register non-necessity, adaptive node-0
  irrecoverability, adaptive bridge-edge cost-3); `run_all.build_raw()` and
  `build_summary()` are rebuilt against current raw/results; exact equality
  check is part of verifier/gate refresh.
- **P2 documentation/manifest — UPDATED; final sync complete.** All Stage-1
  notes describe current code/data/Lean, adaptive topology, representation
  correction, supplied potential interaction index, projection reclassification,
  recovery boundary A/B/C, and the exact new Lean theorems. The final-gates
  worker regenerated `manifest.json` with exact current hashes,
  `claim_count=11`, `claim_sha256=1a71a9e3...`, the five theorem names and
  tamper floor 940/14; final checker PASS from repository root and `/tmp`.

## Agenda and seed dispositions

- **Autonomous formation without supply/install — QUALIFIED IN DECLARED
  WORLDS.** Family A starts from raw monomers; Family C starts with only node 0
  active and all edge registers off. Family B data are kept as delayed
  projection boundary. Family C declares its all-pairs complete potential
  interaction index (edge registers/events for every unordered pair i<j plus
  declared read-index/action structure) as a supplied specialization; active
  links/topology are emergent; no claim fixed graph topology/rule-index is fully
  absent.
- **Intact/prevented/removed with equal-cost controls — RESOLVED with
  boundaries.** Family A path/cycle/grid2x3 intact 5, prevented unreachable,
  removed total 7, matched budget 5 fails; Family C n=4 intact 6, prevented
  unreachable, removed total 8; Family B (boundary data) intact 6, prevented
  unreachable, removed 9; equal-cost controls save 1/2/1 with matched-budget
  true/false and no-op totals 7/9/8; star generational alternating-chain
  boundary recorded.
- **Cumulative organization (not static/noisy/isolated) — RESOLVED in scope.**
  Family A path growth counts 0->5 strictly cumulative and ends in alternating
  chain `[1,2,3,4]`; Family C active node+edge counts 1->7 strictly cumulative,
  final connected spanning goal; Family B structure counts 0->5 across 6 events
  retained as delayed projection data. Recovery/persistence is qualified by all
  all-reachable boundaries (A <=1, B >1 boundary, C 38 irrecoverable/60 cost3).
- **Genuinely distinct mechanisms — RESOLVED with qualified representation.**
  Family A generational site-colour and Family C adaptive link-formation
  mechanisms are independent candidates distinct from the specific baseline rule
  families; Family C has a verified site-local richer node-colour encoding
  equivalent for all 22,528 pairs, so separate edge registers are not
  intrinsically necessary; Family B not counted as independent mechanism.
- **Rule/topology/representation/scale — PARTIALLY SCOPED.** Generational
  variants/topology/relabeling/max(L,5) schedules; condensation variants/
  topology/189 k+r+1 schedules and raw-organize rule; adaptive bond/activate
  disabled, oriented-bond boundary, connectivity counterexample, scale n=4..7
  2(n-1) with exact n4/n5 BFS, site-local richer node-colour encoding
  equivalence, all-pairs potential index vs emergent active links. General
  all-rule/infinite/stochastic claims remain open.
- **Lean necessity — RESOLVED for five current declarations, SCOPED.** All five
  compile/axiom-check; condensation concrete admissible rules + witnesses;
  adaptive site-indexed predicates + binary witness; family-specific transition
  rules beyond these concrete admissible rules and site-indexed spanning
  conditions remain carried by exact BFS/counterexamples.
- **Counterexamples — RECORDED.** Generational star path obstruction, grid
  no-catalyze adjacency, path6 no-catalyze 7, no-grow/role-only 5, L6n8/L8n9/
  L4n5 scale refutations; condensation threshold1/3, no-grow, no-organize,
  raw-organize boundary, preserved parent direct_raw cited AA-06/autonomy_worlds
  lines 275-282; adaptive bond-disabled, activate-disabled, oriented-bond,
  connectivity counterexample, disruption-erases-edge, separate edge registers
  not intrinsically necessary, adaptive node-0 irrecoverable, adaptive
  bridge-edge cost-3. These delimit assumptions; no universal necessity claim.
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, curvature, quantum, gravity, agency or selection claim; finite
  deterministic local-event worlds only; low-diameter topology not equated with
  dimension.
- **No single scalar / success criteria — RESOLVED in scope.** Cumulative
  growth, alternating chain, connected spanning goal, equal-cost structural
  controls, causal accessibility and all-reachable recovery boundaries prevent
  static/noisy/prefix-cost/count-only proxies; counts of probes/schedules/
  theorems/tests are scaffolding.
- **Final gate state — COMPLETE.** Concurrent verifier worker finalized
  `verifier.py`
  (`8cc630ad4a06fc7d37eca6e9d0938b629162f163235059e3296c8e90ad7b937b`, 23
  checks), `test_stage1_contract.py`
  (`7dc248ec41d07803427cc149c9c58c7976405652b47dc94003e4446a27d61495`), and
  `check_stage1.py`
  (`438519d224085b3d355213d9ac33629c360e3412dd8446854ea0dbc4487e9ef5`).
  Observed direct runs: verifier PASS rc0, 0 errors, 940 probes/14 categories,
  `tamper_failures=[]`, all five Lean names declared/recorded, forbidden tokens
  empty; pytest 9 passed; visualize ok=true/3 SVGs/errors=[]; Lean
  compile/axioms rc0 with standard axioms only (witness axioms standard/none).
  The final-gates worker regenerated `manifest.json` with `claim_count=11`,
  `claim_sha256=1a71a9e3...`, exact five theorem names and tamper floor
  940 probes/14 categories; final `check_stage1.py --json` from repository root
  and `/tmp` reports overall **PASS**, `errors=[]` (verifier PASS 23 checks/
  0 errors/940 probes/14 categories/0 failures, pytest 9 passed, visualize
  ok=true/3 SVGs, Lean compile rc0 and all five theorem axioms standard only).
  An earlier pre-refresh run had failed only on then-stale manifest fields.
