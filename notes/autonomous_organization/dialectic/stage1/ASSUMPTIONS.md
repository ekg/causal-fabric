# Stage 1 Assumptions — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Assumptions below match the current
reworked code, data, Lean file, verifier and documentation. The rework addresses
the independent auditor's second disapproval of commit `77d76113` (auditId
`5f14297d-f5b4-4f57-a2fe-cde658fa612c`).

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
  structure, not to prefix cost. On generational star6 the remaining/total/
  matched values are `null` because the alternating-chain goal is unreachable
  (the no-op/removed post-checks still hold).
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
  `cost_model_boundary_delayed_projection` (`independent_organizational_mechanism
  =false`), not as an independent organizational mechanism: the projection
  VAC0->0, RAW1->1, DOUBLE2->0 (vacant), CAT3->2 (scaffold), ROLE4->3 (role)
  maps its reachable states to the generational/generational-no-catalyze states
  and its projected transition relation (after hiding projected-unchanged
  transitions) exactly to the generational no-catalyze relation on all four
  graphs; every non-empty organization count profile costs exactly +1 (28
  profiles, 27 non-empty per graph; goal 6 vs count-only 5). Full generational
  adds extra catalyze transitions (623/756/709/733 path/cycle/star/grid2x3)
  that condensation cannot reproduce.
- **Family C adaptive topology-register world** (`adaptive_topology_organization.py`).
  n=4 default: binary node-activity sites 0..3 and binary edge-register sites
  4..9 in pair order 01,02,03,12,13,23 (01=4, 02=5, 03=6, 12=7, 13=8, 23=9),
  so 10 binary sites and `2^10=1024` states. Initial condition has only node 0
  active and all edge registers off; no active topology is supplied/installed.
  Uniform one-site-write events: `bond_ij` (i<j) reads nodes i,j and edge e_ij,
  writing e_ij=1 iff node i active, node j inactive and e_ij off;
  `activate_ij` reads node i and edge e_ij, writing node j=1 iff node i active
  and e_ij on; `disrupt_edge_ij` writes e_ij=0; `disrupt_node_i` writes node
  i=0. Declared orientation is i<j (lower active source to higher inactive
  target), a scope boundary: initial only node 3 active has no enabled bond and
  is unreachable. Goal: all n nodes active, at least n-1 active edge registers,
  and the active-edge graph (undirected connectivity over active edge registers)
  connected spanning all n nodes. Edge registers are topology-register sites,
  not site-colour labels; `activate` reads a separate edge register.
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
- **Representation variant.** Relabels integer states to strings on path6 with
  the same event rules/neighbors; invariance is tested at the achieved min-cost
  witness level on that world only.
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
    and n=5 (both match), lower bound from n-1 node writes + n-1 edge-register
    writes.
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
  product state space. Generational all-reachable cases all recover within one
  event (max 1; path 137 [117 cost1, 20 cost0], cycle 240 [204/36], grid2x3 294
  [250/44], star 0 cases where the predicate is vacuous and `all_recover_in_1`
  is `null`; 0 >1, 0 unrecoverable). Condensation path has 560 cases (387 cost1,
  53 >1, 120 cost0, max 3; example goal `[3,4,3,3,4,0]`, disrupt site 0 needs
  `disrupt_1,grow_catalyst_1,organize_0`); cycle 610/34, star 610/114, grid2x3
  660/20 >1, all max 3, `all_recover_in_1=false`. No universal one-step
  recovery claim is made.
- **Lean.** `experiments/autonomous_organization/dialectic/stage1/
  AutonomousDialecticStage1.lean` (sha256
  `eb039f3c9bb3ec0d1d6c85b3118e5b7cd36d1bbcc9edeb5711b47acbaa1a8948`) defines
  finite `LocalState n Q = Fin n -> Q` and one-site-write `LocalEvent`
  (correspondence to `autonomy_core.py` documented in the file). It declares
  five theorems, all checked in `theorem_map.tsv`: `first_writer_necessity` and
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` (shared one-site-write and two-
  predicate bounds); `condensation_priming_lower_bound` (abstract `k+1` bound
  under disjoint structure/primed predicates, no initial structure/primed,
  every new structure output requiring a structure read neighbor or a primed
  old write-site value, `k>=1` structure sites; corresponds to
  `CAT∨ROLE` structure and `DOUBLE` primed); and
  `adaptive_topology_spanning_lower_bound` (disjoint node/edge predicates and
  site sets, initially <=1 active node and no active edge, final all `Nnodes`
  active and >= `Nnodes.card-1` edge-active sites in `Nedges` => word length
  >= `2*(Nnodes.card-1)`). Helper lemmas include `new_active_mem_writes`,
  `newly_active_sites_lower_bound`, `applyEvent_eq_of_ne`,
  `exists_first_structure_event` and
  `finset_card_succ_le_length_of_second_occurrence`. Axiom probe: all five use
  standard axioms only (`propext, Quot.sound` for first_writer; `propext,
  Classical.choice, Quot.sound` for the other four); no forbidden tokens.
- **Cross-family synthesis.** `cross_family.build_study()` works directly,
  reading `first_role_removed_total` from both families (4 generational / 6
  condensation) with no compatibility wrapper; `cross_family_module_note` is
  absent. `run_all.py` calls the four module studies directly. Shared
  principles (10) and tension keys (6) are scoped to the declared finite
  families; they record the adaptive topology mechanism, condensation
  delayed-projection classification, star path obstruction, grid no-catalyze
  boundary, equal-cost controls, recovery boundary and preserved parent
  direct-role boundary; no universal necessity is claimed.
- **Manifest and gates.** Final gate outputs:
  `verifier.py --json` PASS, 19 checks, 0 errors, 768 tamper probes across 13
  categories, 0 tamper failures; `pytest -q .../test_stage1_contract.py` 8
  passed; `visualize.py --check --json` ok=true for 3 SVGs; Lean direct
  compile/axioms rc0; direct build/data consistency checks pass.
  `manifest.json` is regenerated over all required Stage-1 artifacts (all
  nine notes, root governance docs and agenda, code/Lean including
  `adaptive_topology_organization.py`, data, visualizations, and the
  mandatory discovery note) with `claim_count=11`, current `claim_sha256`,
  the five-theorem list and tamper floor 768 probes / 13 categories. The
  final `check_stage1.py --json` run from repository root and `/tmp` reports
  `overall=PASS` and `errors=[]` (verifier PASS 0 errors/768 probes/13
  categories, pytest 8 passed, visualize ok=true 3 SVGs, five Lean theorems
  compile rc0 with standard axioms only). Gate and probe counts are validation
  scaffolding, not progress measures.
- **Scope exclusions.** No physical curvature, relativity, quantum, gravity,
  agency, evolutionary-selection or spatial-dimension claim is made;
  low-diameter star/grid topologies are not equated with dimension. Prior
  local threshold growth and RAF/autocatalytic closure literature is
  acknowledged; no novelty claim is made over those general concepts.
