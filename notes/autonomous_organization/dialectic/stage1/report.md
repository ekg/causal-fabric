# Stage 1 Report — Autonomous Organization Dialectic (third auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Governing vision: `DIRECTION.md`
(read in full with `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md` and
`manuscript_necessary_fabric.md`). Pre-work orientation record:
`notes/autonomous_organization/dialectic/stage1/orientation.md`, the already
compliant third-rework pre-work orientation retaining the five required points.

## Rework basis and third-auditor corrections

Commit `0305b9a0` was disapproved by the independent auditor at
`2026-12-31T12:47:25.735Z` (auditId `eb287de8-666e-4886-8feb-4d41c247c53f`;
report in `.pi/dialectic/runs/d-20261231T092855-86b69918/run.json`,
`stages[0].audit.report`). All four third-auditor blockers are addressed in the
current artifacts:

1. **Vacuous condensation proof fixed (RESOLVED).** The prior
   `condensation_priming_lower_bound` quantified over every `LocalEvent` and
   abstract predicates, which admitted an unrestricted constant
   structure-writing event with no reads and made the premises inconsistent
   with initial priming conditions. The Lean file now defines the concrete
   admissible resource-condensation semantics matching
   `resource_condensation.py`: token values `VAC=0`, `RAW=1`, `DOUBLE=2`,
   `CAT=3`, `ROLE=4`; `CondRuleTag` with constructors `gather (threshold)`,
   `condense (threshold)`, `growCatalyst`, `organize`, `disrupt`; and exact
   `condRule` rules: `gather` (old `VAC` and raw count >= threshold ->
   `DOUBLE`), `condense` (old `DOUBLE` and raw count >= threshold -> `CAT`),
   `growCatalyst` (old in `{VAC,RAW,DOUBLE}` and read `CAT` -> `CAT`),
   `organize` (old in `{VAC,RAW,DOUBLE}` and read `CAT` or `ROLE` -> `ROLE`),
   `disrupt` (-> `VAC`). `CondAdmissible e := ∃ tag, e.rule = condRule tag`
   excludes arbitrary constant structure writers;
   `constantCatEvent_not_admissible` proves the no-read constant-`CAT` event is
   not admissible. `condRule_structure_write` and its event-level form prove
   every admissible structure output either reads an already-structure neighbor
   or overwrites old `DOUBLE` (primed). The new
   `condensation_priming_lower_bound` requires every event in the word to be
   `CondAdmissible`, initial tokens in `{VAC, RAW}` (so no initial structure or
   primed site), `k >= 1` final structure sites (`CAT` or `ROLE`), and proves
   `k + 1 <= word.length`. Nonvacuity and operational correspondence are
   explicit Lean theorems: `cond_rule_examples` evaluates all five rule tags;
   `cond_run_witness` runs path6 state `[RAW,VAC,RAW,VAC,VAC,VAC]` under
   `[gather_1, condense_1, grow_catalyst_2, organize_0]` to final state
   `[ROLE,CAT,CAT,VAC,VAC,VAC]` with 3 structure sites
   (`cond_structure_count`); `cond_admissible_witness` proves all four events
   admissible; `cond_init_witness` proves initial values in `{VAC, RAW}`;
   `cond_disrupt_run_witness` shows a valid `disrupt` no-op; and
   `condensation_witness_lower_bound` proves the tight bound `3 + 1 <= 4` for
   the four-event witness. There is no universal every-`LocalEvent` premise or
   stale abstract `isStruct`/`primed` hstep description in the file or in
   `theorem_map.tsv`.
2. **Adaptive proof now site-indexed (RESOLVED).** The prior proof used
   value-only predicates and a premise that no initially active value could
   represent an edge; since the binary initial state contains both `0` and `1`,
   that premise could not be instantiated for the binary adaptive model. The
   Lean file now defines site-indexed predicates `nodeActive edgeActive :
   Fin nsites → Q → Bool`, site-indexed active sets `activeSitesIdx`, and
   site-indexed accumulation lemmas (`site_new_active_mem_writes`,
   `site_indexed_accumulation_lower_bound`,
   `site_indexed_combined_structure_growth_lower_bound`).
   `adaptive_topology_spanning_lower_bound` takes disjoint site sets
   `Nnodes`/`Nedges`, initial node-active count `<= 1`, no edge-active site
   (`∀ i, edgeActive i (x i) = false`), final activation of all `Nnodes`, and at
   least `Nnodes.card - 1` edge-active sites in `Nedges`, and proves
   `2 * (Nnodes.card - 1) <= word.length` (connectivity not assumed). The
   concrete binary `Bool` witness uses 10 sites: nodes `0..3` and edge registers
   `4..9` for pairs `01,02,03,12,13,23`, `adaNodeActive i v = decide(i.val < 4)
   && v`, `adaEdgeActive i v = decide(4 <= i.val) && v`, initial only node 0
   `true`, final nodes `0..3` and edges `e01,e12,e23` active, and the exact
   6-event witness `bond_01,activate_01,bond_12,activate_12,bond_23,
   activate_23` as `adaBondEvent`/`adaActivateEvent`. All premises are proved by
   `decide` (`ada_run_witness`, `ada_hpartition`, `ada_hinitNode`,
   `ada_hinitEdge`, `ada_hfinalNodes`, `ada_hfinalEdges`);
   `adaptive_witness_lower_bound` proves the tight `2*(4-1) <= 6` instance and
   `ada_witness_counts` proves 4 nodes, 3 active edges and word length 6. No
   value-only predicate claim remains.
3. **Representation claim corrected (CORRECTED).** The earlier claim that
   node-colour updates cannot reproduce activation enablement and that separate
   edge-register sites are intrinsically necessary is deleted/refuted. An
   explicit site-local richer node-colour encoding is implemented and
   exhaustively verified in `adaptive_topology_organization.py`: 4 node-colour
   sites with alphabet sizes 2/4/8/16; node `j` packs its own activity (bit0)
   plus incoming edge bits `e_{ij}` at the target endpoint `j` (node 0 activity;
   node 1 activity/e01; node 2 activity/e02/e12; node 3
   activity/e03/e13/e23); 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4
   disrupt_node); one write per event. All 1024 states x 22 actions = 22,528
   state/action pairs match the baseline: enabled 12,544, disabled 9,984, zero
   enabled/disabled/transition discrepancies, changed-node-colour histogram
   `{0: 5888, 1: 6656}`, max 1 node colour changed, goal-predicate
   discrepancies 0, bijection verified, and encoded intact minimum 6 with the
   same witness `[bond_01,activate_01,bond_12,activate_12,bond_23,
   activate_23]`. Therefore separate edge-register sites are NOT intrinsically
   necessary; the distinction from the specific family A/B baseline rule
   families remains plausible (different rule table, causal role and goal), but
   is not an intrinsic claim about separate registers. Separately, the adaptive
   world is now explicit that `potential_interaction_structure =
   all_pairs_complete_supplied`: one binary edge register and
   `bond`/`activate`/`disrupt_edge` events indexed over every unordered pair
   `i<j`, plus the declared read-index/action structure, are a supplied
   specialization. What is emergent is which edge registers become active links
   during a run and thereby alter causal accessibility (initially active links
   `[]`). No claim is made that fixed graph topology or all interaction
   structure is absent; the qualified claim is that active links/topology are
   emergent while the all-pairs potential interaction index is supplied.
4. **Adaptive recovery boundary added (ADDED).** The recovery study now covers
   the independent adaptive mechanism C as well as A/B. For C: 1024 reachable
   states (full state space 1024), 38 reachable goal states (full goal states
   38; goal edge-count distribution `{3:16,4:15,5:6,6:1}`), 296 goal-site damage
   cases, histogram `{cost0:84, cost1:96, cost2:18, cost3:60, unrecoverable:38}`;
   all 38 unrecoverable cases are `disrupt_node_0`; max recoverable repair cost
   3; `all_recover_in_1 = false`. Cost-3 example: goal
   `[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` -> damaged
   `[1,1,1,1,0,0,0,0,1,1]`, repair
   `[disrupt_node_1,bond_01,activate_01]`. Cost-2 example: same goal,
   `disrupt_node_1` -> `[1,0,1,1,0,0,1,0,1,1]`, repair `[bond_01,activate_01]`.
   Irrecoverable example: same goal, `disrupt_node_0` ->
   `[0,1,1,1,0,0,1,0,1,1]` (node 0 has no lower-index source; only
   `disrupt_node_0` writes node 0; no event can set node 0 active once
   inactive). Independent forward BFS confirms all 258 recoverable + 38
   unrecoverable cases with 0 discrepancies. Cross-family recovery comparison:
   Family A all-reachable cases recover within <=1 event (path 137/25 goals,
   cycle 240/44, grid2x3 294/54, star 0/vacuous); Family B path6 has 560 cases
   across 105 goals, 387 cost1, 53 >1 (max 3; example goal `[3,4,3,3,4,0]`,
   `disrupt_0` needs `[disrupt_1,grow_catalyst_1,organize_0]`), cycle 610/34
   >1, star 610/114, grid2x3 660/20; Family C has only 96/296 cost1, 38
   irrecoverable node-0 disruptions and 60 cost-3 cases. This materially
   qualifies the sustained-organization synthesis: selected-witness one-step
   recovery does NOT generalize and no universal repair claim is made. Note
   recovery is to any goal-predicate state, not exact restoration (the cost-3
   witness reaches a different connected spanning goal rather than restoring
   `e03`).

Prior second-auditor rework corrections remain in force and are preserved below:
orientation pre-work process corrected earlier; Family A and C treated as the
two distinct mechanisms with explicit scope; Family B classified as
`cost_model_boundary_delayed_projection` (not independent evidence); selected
witness recovery distinguished from all-reachable recovery; numerical
inconsistency corrected (generational saves one equal-cost event, condensation
two, adaptive one); star obstruction, grid no-catalyze adjacency boundary,
condensation organize raw-permitted rule, and corrected `max(L,5)` scale law
retained.

## Evidence base (current artifacts at documentation time)

- `adaptive_topology_organization.py` sha256
  `9ad501a67af2bf94293bb6937d77a5246d9f6d0127d319979026ce6e2267f67d`
  (78139 bytes); family C plus encoding and all-reachable recovery.
- `cross_family.py` sha256
  `af358593fff0965546ab1d2306050dea84ac5e10fe007afb50bb18888fc83dfc`
  (56025 bytes); 11 shared principles, 6 tension keys, 9 counterexamples,
  recovery boundary comparison, representation and supplied-potential scoping.
- `generational_organization.py` sha256
  `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700`
  (44025 bytes); unchanged family A.
- `resource_condensation.py` sha256
  `2dba873c0e1974cecff2d38bd36afa15454ea40d92501f9a4be001eb0bf78922`
  (27131 bytes); unchanged family B, classified as cost-model boundary.
- `run_all.py` sha256
  `7d575490c6e58e0fb4fb287e563d38f4542908921eaa7aa33e64e905784b7fde`
  (22323 bytes); adds adaptive representation/recovery/potential-structure
  fields to summaries.
- `AutonomousDialecticStage1.lean` sha256
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`
  (39410 bytes); five theorems with concrete admissible condensation rules and
  site-indexed adaptive predicates plus witnesses.
- `visualize.py` sha256
  `aadc8708ca9712a817e19c81cb64e6c8ca4738799445385a82a9a31b6d8c51b0`
  (104684 bytes); 3 accessible SVGs and metadata semantics.
- `data/raw.json` schema `autonomous_dialectic_stage1_v1`, 484978 bytes, sha256
  `ebf33f303df927116a39fe266e05e3c804d5206df4136a33c51ec6d0cf189188`;
  `data/results.json` schema `autonomous_dialectic_stage1_results_v1`, 158471
  bytes, sha256
  `32d37fb427bf391ed624921951915a45175d7eb2ec8aa7f314cf0c0013152b6a`.
  `results.data_files.raw.json` equals the current raw hash; summary records all
  five Lean theorem names.
- Visualizations metadata (current):
  `notes/autonomous_organization/dialectic/stage1/visualizations/metadata.json`
  sha256 `7dbd14405262b60489cc2f19376d286e1b06e03888c3bb28df5ff9a5f5c551e6`
  (1250027 bytes), raw_sha256 equals current raw; SVGs:
  `generational_growth.svg` `fca46b3e...`,
  `family_comparison.svg` `598b59238560cc0778b19840c8326f039c06c3b4d794c2f8a2fdf035cfa4dac3`,
  `rule_scale_boundaries.svg`
  `a1e6b89b572cd6c1b9b439a4a91ea28a5beb8d7dd78b99e75563172fec40cf03`.
- Gate files observed after the concurrent verifier worker finished updating
  verifier/tests/checker: `verifier.py` sha256
  `8cc630ad4a06fc7d37eca6e9d0938b629162f163235059e3296c8e90ad7b937b`
  (371676 bytes), `test_stage1_contract.py`
  `7dc248ec41d07803427cc149c9c58c7976405652b47dc94003e4446a27d61495`
  (88524 bytes), `check_stage1.py`
  `438519d224085b3d355213d9ac33629c360e3412dd8446854ea0dbc4487e9ef5`
  (25036 bytes). After notes finalized, the final-gates worker regenerated
  `manifest.json` over all required Stage-1 artifacts with exact current
  hashes, `claim_count=11`, `claim_sha256=1a71a9e3...`, five theorem names and
  verifier tamper floor 940/14. See `evidence_record.md` for exact observed
  gate outputs.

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

## Family C — adaptive topology-register network (distinct mechanism with scope)

`adaptive_topology_organization.py`: n=4 default world with node-activity sites
0..3 and edge-register sites 4..9 for pairs
`{01:4,02:5,03:6,12:7,13:8,23:9}` (pair order 01,02,03,12,13,23). Binary state
space has `10` sites => `2^10 = 1024` states (all 1024 reached from initial in
the accessibility enumeration). Initial state: only node 0 active, all edge
registers off; no active links are supplied. Uniform one-site-write local
events:

- `bond_ij` (i<j): reads node i, node j and old edge register e_ij; if node i
  active, node j inactive and e_ij off -> e_ij=1;
- `activate_ij` (i<j): reads node i and edge e_ij; if node i active and e_ij
  on -> node j=1;
- `disrupt_edge_ij`: writes e_ij=0; `disrupt_node_i`: writes node i=0.

Goal: all n nodes active, at least n-1 active edge registers, and the active
edge graph (undirected connectivity over active edge registers) is connected
spanning all n nodes.

**Supplied interaction structure vs emergent active links.** The world declares
one binary edge register and `bond`/`activate`/`disrupt_edge` events indexed
over every unordered node pair `i<j`, together with the declared
read-index/action structure: `potential_interaction_structure =
all_pairs_complete_supplied`. This all-pairs complete potential interaction
index is a declared **supplied specialization**, not emergent. What is emergent
is which edge registers become active links during a run (initial active links
`[]`) via local bond events and thereby alter causal accessibility
(activation enablement). Active links/topology are emergent; no claim is made
that fixed graph topology or rule-index/interaction structure is fully absent.

**Representation correction.** In the baseline presentation edge bits are
separate edge-register sites, but this is a representational choice, not an
intrinsic necessity. The explicit site-local richer node-colour encoding
(`_build_node_colour_encoded_world`, `site_local_node_colour_encoding`) uses one
site per node (4 sites) with alphabet sizes 2/4/8/16: node 0 colour = activity;
node 1 = activity + incoming e01; node 2 = activity + incoming e02,e12; node 3
= activity + incoming e03,e13,e23 (edge bits stored at target endpoints). It
has 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4 disrupt_node), one write
per event, and is exhaustive-equivalent to the baseline on all
`1024 * 22 = 22,528` state/action pairs: enabled 12,544, disabled 9,984, 0
enabled discrepancies, 0 disabled discrepancies, 0 transition discrepancies,
changed-node-colour histogram `{0: 5888, 1: 6656}`, max 1 node colour changed,
goal-predicate discrepancies 0, bijection verified, and encoded intact minimum
6 with the same witness `bond_01,activate_01,bond_12,activate_12,bond_23,
activate_23`. Thus separate edge-register sites are NOT intrinsically necessary
and the earlier claim that node-colour updates cannot reproduce activation
enablement is refuted. The adaptive rule family remains distinct from the
specific family A/B baseline rule families (different rule table, causal role
and goal); that distinction is plausible but does not rest on separate
registers.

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
  requiring a distinct one-site write, so `>=2(n-1)` events; now formalized
  site-indexedly in Lean.
- **All-reachable recovery boundary for C:** 1024 reachable states, 38
  reachable goal states, 296 damage cases: `{cost0:84, cost1:96, cost2:18,
  cost3:60, unrecoverable:38}`. All 38 unrecoverable are `disrupt_node_0`;
  max recoverable cost 3; `all_recover_in_1=false`; cost-3/cost-2/irrecoverable
  examples as in section 1.4; forward-BFS independent check passed.

## Recovery boundary (all-reachable versus selected-witness)

Selected-witness recovery is measured only from the final goal state of the
selected optimal witness and is explicitly named
`witness_final_state_recovery`/`witness_all_single_site_recoverable`/
`witness_max_repair_cost`. `all_reachable_goal_damage_recovery` separately
enumerates every state reachable from initial, every reachable goal state, and
every active structure site in each goal state; it applies local disruption and
computes exact minimum local events to any goal state via multi-source reverse
BFS over the full finite product state space, independently checked by forward
BFS.

| family | graph | reachable goal states | total cases | cost0 | cost1 | >1 | unrecoverable | max recoverable | all_recover_in_1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A gen | path | 25 | 137 | 20 | 117 | 0 | 0 | 1 | true |
| A gen | cycle | 44 | 240 | 36 | 204 | 0 | 0 | 1 | true |
| A gen | grid2x3 | 54 | 294 | 44 | 250 | 0 | 0 | 1 | true |
| A gen | star | 0 | 0 | 0 | 0 | 0 | 0 | null | null (vacuous) |
| B cond | path | 105 | 560 | 120 | 387 | 53 | 0 | 3 | false |
| B cond | cycle | 115 | 610 | 120 | 456 | 34 | 0 | 3 | false |
| B cond | star | 115 | 610 | 120 | 376 | 114 | 0 | 3 | false |
| B cond | grid2x3 | 125 | 660 | 120 | 520 | 20 | 0 | 3 | false |
| C adaptive n4 | n4 | 38 | 296 | 84 | 96 | 78 (18 cost2 + 60 cost3) | 38 | 3 | false |

Family C detailed histogram: `{0:84, 1:96, 2:18, 3:60, unrecoverable:38}`;
all 38 unrecoverable `disrupt_node_0`; `cost_counts_by_site`: each of 6 edge
sites `{0:14, 3:10}`, `node_0 {unrecoverable:38}`, `node_1 {1:24, 2:14}`,
`node_2 {1:34, 2:4}`, `node_3 {1:38}`. Cost-3 example: goal
`[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` ->
`[1,1,1,1,0,0,0,0,1,1]`, repair `[disrupt_node_1,bond_01,activate_01]` (3
events). Cost-2 example: same goal, `disrupt_node_1` ->
`[1,0,1,1,0,0,1,0,1,1]`, repair `[bond_01,activate_01]`. Irrecoverable example:
same goal, `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`. Bridge-edge disruption
needs 3 events because `bond_{ij}` requires the target node inactive (disrupt
target, bond, reactivate). Family B path6 example: goal `[3,4,3,3,4,0]`,
disrupt site 0, 3 events `disrupt_1,grow_catalyst_1,organize_0`.

**Qualification of sustained-organization synthesis.** Recovery/persistence is
rule-dependent and material to the synthesis: A all-reachable cases recover
within one event on its finite graphs/predicates (star vacuous), B path6 has
53/560 >1 cases (max 3) and C has 38/296 irrecoverable node-0 disruptions, 60
cost-3 cases and only 96/296 cost-1 cases. Selected-witness one-step recovery
is not universal; no universal repair claim is made. The adaptive mechanism C
therefore supplies a hard boundary to any claim that autonomously formed
structures uniformly persist through arbitrary single-site damage.

## Cross-family synthesis

Direct `cross_family.build_study()` runs without wrappers; current counts are
**11 shared principles**, **6 tension keys**, and **9 cross counterexamples**
(previous text's 10/6/6 counts are stale). Mechanism classification is
explicit: Family A role-catalyzed generational scaffold/role
(`independent_role_catalyzed_generational_scaffold_mechanism`); Family C
adaptive topology-register network
(`distinct_autonomous_topology_register_mechanism`,
`independent_organizational_mechanism=true`, distinct from the specific A/B
baseline rule families, with supplied all-pairs potential interaction index and
emergent active links; not an intrinsic separate-register claim); Family B
`cost_model_boundary_delayed_projection`
(`independent_organizational_mechanism=false`).

Matched controls with idle site/register cost hold prefix cost fixed:

| family | retained post / total | removed post / total | matched budget | no-op total | saving |
|---|---|---|---|---|---:|
| A generational | 4 / 6 | 5 / 7 | 6 (retained true, removed false) | 7 | 1 |
| B condensation | 4 / 7 | 6 / 9 | 7 (retained true, removed false) | 9 | 2 |
| C adaptive | 5 / 7 | 6 / 8 | 7 (retained true, removed false) | 8 | 1 |

Equal-cost retained/removed/no-op controls, causal accessibility, the
site-local richer node-colour encoding equivalence (22,528 pairs, 0
discrepancies, max 1 node colour changed; separate edge registers not
intrinsically necessary), and the `all_pairs_complete_supplied` potential
interaction index vs emergent active links distinction are part of the shared
principles. Condensation's exact data remain as the delayed-projection boundary.
All principles are scoped to the declared finite worlds; no universal necessity
claim is made.

## Formalization (Lean; five theorems)

`experiments/autonomous_organization/dialectic/stage1/
AutonomousDialecticStage1.lean` compiles rc0, has no forbidden tokens
(`sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`), and was checked by a
read-only `#print axioms` probe with these results:

- `first_writer_necessity`: axioms `propext, Quot.sound`. Statement: for finite
  `n`, any `Q`, deterministic one-site-write `LocalEvent`s, successful word
  `runLocal x word = some y`, if `active (x i)=false` and `active (y i)=true`,
  then `∃ e ∈ word, e.write = i`. Correspondence: local-event core
  `apply_event`/`run_word` one-site writes in `autonomy_core.py`.
- `autonomous_accumulation_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: `(activeSites active y \ activeSites active x).card ≤
  word.length`. Correspondence: cumulative structure counts for value-predicate
  families; adaptive binary activity uses the site-indexed helper lemmas below.
- `combined_structure_growth_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement:
  `((structureSites p q y) \ (structureSites p q x)).card ≤ word.length` for
  arbitrary value predicates `p,q`. Correspondence: `SCAF ∨ ROLE` in Family A
  and `CAT ∨ ROLE` in Family B; binary adaptive uses site-indexed predicates
  instead.
- `condensation_priming_lower_bound`: axioms `propext, Classical.choice,
  Quot.sound`. Statement: with concrete `CondRuleTag`/`condRule` and word
  events all `CondAdmissible`, initial tokens in `{VAC, RAW}`, `k >= 1` final
  structure sites (`CAT` or `ROLE`), `k + 1 <= word.length`. The structural
  rule analysis (`condRule_structure_write`,
  `admissible_structure_write_primed_or_neighbor`) shows every admissible
  structure write reads an already-structure neighbor or overwrites old
  `DOUBLE`; `constantCatEvent_not_admissible` excludes the constant no-read
  structure writer. Nonvacuity/correspondence witnesses: `cond_rule_examples`,
  `cond_run_witness` (`condInit = [RAW,VAC,RAW,VAC,VAC,VAC]`, `condWord =
  [gather_1,condense_1,grow_catalyst_2,organize_0]`, `condFinal =
  [ROLE,CAT,CAT,VAC,VAC,VAC]`, 3 structure sites), `cond_admissible_witness`,
  `cond_init_witness`, `cond_disrupt_run_witness`, and tight
  `condensation_witness_lower_bound : 3 + 1 <= 4`. Correspondence to Family B
  rules and `k+r+1` law (189 schedules, exact n6 BFS 2,3,4,5,6).
- `adaptive_topology_spanning_lower_bound`: axioms `propext,
  Classical.choice, Quot.sound`. Statement: site-indexed `nodeActive
  edgeActive : Fin nsites → Q → Bool`, disjoint `Nnodes`/`Nedges`, initial
  node-active count `≤1`, no edge-active site, final all `Nnodes` node-active
  and at least `Nnodes.card-1` edge-active sites in `Nedges`
  `=> 2*(Nnodes.card-1) ≤ word.length`, via
  `site_indexed_accumulation_lower_bound` and
  `site_indexed_combined_structure_growth_lower_bound`; connectivity not
  assumed. Binary `Bool` witness `n=4` sites 0..9 nodes 0..3/edges 4..9,
  `adaInit` only node 0 true, `adaWord` = `bond_01,activate_01,bond_12,
  activate_12,bond_23,activate_23`; all premises proved by `decide`
  (`ada_run_witness`, `ada_hpartition`, `ada_hinitNode`, `ada_hinitEdge`,
  `ada_hfinalNodes`, `ada_hfinalEdges`); tight
  `adaptive_witness_lower_bound : 2*(4-1) ≤ 6` and `ada_witness_counts`
  (4 nodes, 3 active edges, 6 events). No value-only predicate claim.

`theorem_map.tsv` contains all five exact rows with statement, assumptions,
operational correspondence and axiom columns. Concurrent verifier worker
finalized gate files (`verifier.py` 23 checks/940 probes/14 categories, tests 9
passed); the final-gates worker regenerated `manifest.json` after notes
finalized and reran the exact checks with final checker PASS from repository
root and `/tmp`.

## Verification status (observed after concurrent verifier worker finished gate-file updates)

- `verifier.py --json` (run by this documentation worker against verifier
  sha256 `8cc630ad...`): **PASS**, rc0, 23 checks, `errors=[]`, 940 tamper
  probes across 14 categories (`auditor_rework3` included), `tamper_failures=[]`;
  `lean_source_declared_theorems` all five, `lean_recorded_discrepancies=[]`,
  `lean_source_forbidden_tokens=[]`. Added checks include
  `site_local_node_colour_encoding_recomputed`,
  `adaptive_all_reachable_goal_damage_recovery_recomputed`,
  `potential_interaction_structure_qualifications_checked`,
  `recovery_boundary_comparison_checked`.
- `pytest -q test_stage1_contract.py` (run by this documentation worker): rc0,
  **9 passed** in 88.72s (includes `test_auditor_rework3_representation_recovery_and_lean_contract`).
- `visualize.py --check --json`: rc0, `ok=true`, `checked_svg_count=3`,
  `errors=[]`, raw sha `ebf33f30...`, semantics sha `9d5883c4...`, metadata sha
  `7dbd1440...`, SVG hashes `598b5923...`/`fca46b3e...`/`a1e6b89b...`.
- Read-only Lean compile + `#print axioms` probe: rc0; standard axioms only
  (`first_writer_necessity`: `propext, Quot.sound`; other four: `propext,
  Classical.choice, Quot.sound`); all 16 witness theorems check with standard
  axioms only (or no axioms for `cond_rule_examples`); `forbidden_tokens=[]`.
- Direct read-only recomputation of `site_local_node_colour_encoding(4)` and
  `all_reachable_goal_damage_recovery(4)` matched stored `data/raw.json`
  exactly (enc 0.1s; recovery 0.26s; 258+38 forward check passed, 0
  discrepancies).
- Final `check_stage1.py --json` from repository root and `/tmp` after
  `manifest.json` refresh: overall **PASS**, `errors=[]`; verifier PASS
  (23 checks/0 errors/940 probes/14 categories/0 failures), pytest 9 passed,
  visualize ok=true/3 SVGs/errors=[], Lean compile/axioms rc0 with all five
  theorem axioms standard only and no forbidden tokens. An earlier pre-refresh
  run had failed only on then-stale manifest fields; no non-manifest failure
  was reported.
- The final-gates worker updated the permitted Stage-1 notes (report, STATUS,
  ASSUMPTIONS, dispositions, evidence_record, claims, discoveries), the
  mandatory discovery note and `manifest.json`; `orientation.md` and
  `theorem_map.tsv` were verified unaltered. No code, data, Lean,
  visualizations, verifier, tests, checker or prior files were edited.
- `manifest.json` covers all required Stage-1 artifacts (9 notes, root
  governance docs and agenda, 10 code/Lean files including
  `adaptive_topology_organization.py`, 2 data files, 4 visualizations,
  discovery note) with exact sha256 hashes, `claim_count=11`,
  `claim_sha256=1a71a9e3...`, exact five theorem names and tamper floor
  940 probes/14 categories.

## Prior-art context (context only; no novelty claim)

Primary sources were fetched and read directly (search results used only as
leads; re-confirmed in this rework):

- Hordijk, W., Hein, J., Steel, M. (2010), "Autocatalytic Sets and the Origin
  of Life", *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`,
  https://www.mdpi.com/1099-4300/12/7/1733 (published 30 June 2010; 10 pages).
  Section 2 defines reflexively autocatalytic (RA), F-generated (F), and RAF
  sets and states RAF is necessary but not sufficient for life/heredity. Used as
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
- Alternative-terminology search (adaptive topology local events; edge registers;
  node colours; distributed self-assembly) returned graph-rewriting,
  distributed-self-assembly and dynamic-network literature as broad neighboring
  context, no direct prior art matching this finite operational construction;
  no novelty or priority claim made.

## Scope, open questions, no overclaims

Finite deterministic exact local-event worlds; event count is the cost, not a
clock; no primitive global clock, metric, lattice, physical substrate,
curvature, quantum, gravity, agency, evolutionary-selection or spatial-dimension
claim. Family B is a cost-model delayed-projection boundary, not independent
mechanism evidence. Family C has a supplied all-pairs complete potential
interaction index, emergent active links/topology, non-intrinsic separate
edge-register presentation, and an explicit recovery boundary (38 irrecoverable
node-0 disruptions and 60 cost-3 cases out of 296). Open: general arbitrary-rule/
stochastic/continuous/infinite-state/asymptotic organization theory; universal
scaffold/catalyst/topology necessity; intrinsic/representation-invariant
necessity of distinct edge registers (refuted for this encoding; general
characterization open); universal repair rates (false for studied B/C cases);
observer-relative discovery; shared universal fabric-response laws; and all
physical/quantum/gravity lifts (requiring explicit additional axioms). Counts
of checks, probes, schedules, theorems and tests are validation scaffolding,
not conceptual progress measures.

## Changed files and final sync status

- **Changed in final-gates rework:**
  `experiments/autonomous_organization/dialectic/stage1/manifest.json` and the
  permitted notes
  `notes/autonomous_organization/dialectic/stage1/{report.md,STATUS.md,
  ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,discoveries.md}`
  plus `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  `orientation.md` and `theorem_map.tsv` retained unchanged (orientation is the
  compliant third-rework pre-work record with the five points).
- **Final sync complete:** concurrent verifier worker updates to
  `verifier.py`/`test_stage1_contract.py`/`check_stage1.py` are finalized, and
  the final-gates worker regenerated `manifest.json` over all final artifacts
  with exact hashes, claim count/hash, five-theorem list, verifier tamper floor,
  and final gate outputs recorded in the permitted notes and discovery note.
  Exact code/data/Lean facts above were derived read-only from the current
  files; no code/data/Lean/verifier/tests/checker/visualization/prior file was
  edited in this rework.
