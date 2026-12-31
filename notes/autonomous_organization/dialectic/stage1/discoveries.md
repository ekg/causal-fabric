# Stage 1 Discoveries — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Concrete corrected facts,
measurements, files and open questions for the second-auditor rework.
Governing vision: `DIRECTION.md`. The mandatory discovery note is
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.

## Findings

- **Second-auditor blockers addressed.** Commit `77d76113` was disapproved at
  `2026-12-31T11:27:30.917Z` (audit `5f14297d-f5b4-4f57-a2fe-cde658fa612c`).
  - `orientation.md` is a compliant pre-work second-rework orientation citing
    `DIRECTION.md`, with the five AGENTS/DIRECTION points and an explicit
    statement that it precedes substantive second-rework code/data/documentation
    edits; it no longer says orientation preceded only documentation work.
  - Two genuinely distinct mechanisms are now evidenced: Family A
    role-catalyzed generational scaffold/role organization and Family C
    adaptive topology-register network (`adaptive_topology_organization.py`:
    node-activity sites plus edge-register sites, `2^10=1024` states at n=4,
    autonomous `bond`/`activate`/`disrupt` one-site writes; edges alter causal
    accessibility and are not site-colour relabelings).
  - Family B resource condensation is explicitly reclassified as
    `cost_model_boundary_delayed_projection`, NOT an independent mechanism.
    Projecting `DOUBLE(2)->vacant(0)` and `CAT(3)->scaffold(2)`,
    `ROLE(4)->role(3)` (`VAC0->0`, `RAW1->1`) makes projected condensation
    reachable states equal on all four graphs (path 983, cycle 1217, star 1296,
    grid2x3 1296) and, after hiding projected-unchanged transitions, makes the
    projected transition relation equal the generational-no-catalyze relation
    exactly (path 6661, cycle 8866, star 8788, grid2x3 9828 edges). Full
    generational adds extra catalyze transitions 623/756/709/733
    (path/cycle/star/grid2x3) that condensation cannot reproduce. On each graph
    all 28 organization count profiles (27 non-empty; empty (0,0) costs 0 vs 0)
    cost exactly +1 condensation event; condensation goal minimum 6 vs
    generational count-only goal minimum 5.
  - Recovery is no longer overstated: old selected-witness fields are renamed
    `witness_final_state_recovery`, `witness_all_single_site_recoverable`,
    `witness_max_repair_cost` and are explicitly witness-relative;
    `all_reachable_goal_damage_recovery` is separate exhaustive multi-source
    reverse BFS. Generational all-reachable goal-damage cases all recover
    within one event (max repair cost 1; 0 >1, 0 unrecoverable; path 137 total
    [117 cost1, 20 cost0, 25 reachable goal states], cycle 240 [204/36, 44],
    grid2x3 294 [250/44, 54], star 0 cases/vacuous). Condensation path6 has 560
    all-reachable cases across 105 reachable goal states: 387 cost 1, 53 >1
    (max 3), 120 cost 0, 0 unrecoverable; example reachable goal state
    `[3,4,3,3,4,0]`, disrupting site 0 needs 3 events
    `disrupt_1,grow_catalyst_1,organize_0` (cycle 610/34 >1, star 610/114,
    grid2x3 660/20; all max 3, `all_recover_in_1=false`). No universal
    one-step recovery claim is made.
  - Lean now has five theorems: `first_writer_necessity`,
    `autonomous_accumulation_lower_bound`,
    `combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`
    and `adaptive_topology_spanning_lower_bound`. Read-only `#print axioms` at
    rc0 gives `propext, Quot.sound` for `first_writer_necessity` and `propext,
    Classical.choice, Quot.sound` for the other four; no forbidden tokens.
    `condensation_priming_lower_bound`: disjoint `isStruct`/`primed`
    predicates, no initial structure/primed, new structure rule output needs a
    structure read neighbor or primed old write-site value, `k>=1` final
    structure sites => `k+1 <= word.length` (matches `CAT|ROLE` structure and
    `DOUBLE` primed; abstract `k+r+1`). `adaptive_topology_spanning_lower_bound`:
    disjoint node/edge predicates/sites, initial node-active <=1 and no
    edge-active, final all `Nnodes` active and >=`Nnodes.card-1` edge-active
    sites => `2*(Nnodes.card-1) <= word.length` (matches adaptive `2(n-1)`).
  - **Numerical inconsistency fixed:** the generational equal-cost comparison
    saves **one** event (5 vs 4 post-prefix remaining; 7 vs 6 total), not two.
    Condensation saves two events (post 6 vs 4; total 9 vs 7); adaptive saves
    one event (post 6 vs 5; total 8 vs 7). There
    is no claim that both families save two events. (Path6 `no_catalyze` 7 vs
    intact 5 is a separate two-event cost of disabling catalysis, not the
    equal-cost generational comparison.)
- **Family A generational** (`generational_organization.py`, sha256
  `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700`; exact
  finite BFS n=6 from raw monomers only): path6/cycle6/grid2x3 reach
  `scaffold>=3, role>=2` and length-4 alternating chain in 5 events. Path/cycle
  witness `nucleate_1,grow_0,role_2,catalyze_3,role_4` final `[2,2,3,2,3,0]`,
  chain `[1,2,3,4]`, organized counts `0,1,2,3,4,5` strictly cumulative;
  grid2x3 witness `nucleate_1,grow_0,grow_3,role_2,role_4` final
  `[2,2,3,2,3,0]`, chain `[2,1,4,3]`. Star6 alternating-chain goal unreachable
  (1296 states) because star6 has no 4-vertex simple path (max simple path 3
  vertices), **not** because a role cannot neighbor a scaffold: legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]`, role0
  adjacent newly catalyzed scaffold3, chain3 `[1,0,3]`, chain4 `None`; star
  count-only goal reaches 5 (`nucleate_0,grow_1,grow_2,role_3,role_4`).
  Prevented single raw unreachable; removed prefix
  `nucleate_seed,disrupt_seed` (cost 2) returns initial, total min 7 on
  path/cycle/grid2x3 (matched budget 5 fails), star total null; first scaffold
  1; first role 2 intact/4 removed/unreachable prevented; selected-witness
  final-state recovery all 5 active sites in 1 event on path/cycle/grid2x3.
- **Family A equal-cost control (idle vacant site 5):** retained
  `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (both cost 2) gives
  retained post 4/total 6 vs removed post 5/total 7; matched budget 6 retained
  succeeds, removed fails; no-op initial `disrupt_5,disrupt_5` total 7 equals
  removed. Star values null because alternating goal unreachable. Generational
  comparison therefore saves one event (5 vs 4 post), not two.
- **Family A variants and corrected scale:** path6 no_catalyze 7 (count-only 5;
  uses `disrupt_2`), no_grow 5, role_scaffold_only 5; symbolic relabeling
  preserves min 5 and witness. Scale law minimum events `max(L,5)`, capacity
  `n>=max(L,5)` on path/cycle for even `L>=4`; 24/24 explicit schedules optimal
  over path/cycle n in {5,6,8,10,12}, L in {4,6,8}; exact n6 path BFS L4=5/L6=6;
  refutation counterexamples L6 n8 (6 events, old predicted 7), L8 n9 (8 events,
  old predicted 9 and n>=10 false), L4 n5 (5 events, old n>=6 false).
  Grid2x3 with catalysis disabled reaches alternating goal in 5
  (`nucleate_1,grow_0,grow_3,role_2,role_4`, final chain `[2,1,4,3]`, 0
  catalyze events), so final adjacency does not establish causal generation by
  catalysis.
- **Family B resource condensation data (cost-model boundary):** all four
  topologies intact 6 events (path/cycle/grid witness
  `gather_1,condense_1,grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`;
  star seed 0); path final `[3,3,3,4,4,0]`, catalyst counts
  `0,0,1,2,3,3,3`, role counts `0,0,0,0,0,1,2`; prevented unreachable; removed
  `gather_seed,condense_seed,disrupt_seed` cost 3 returns initial, total 9
  (matched budget 7 fails); first catalyst 2; first role 3 intact/6 removed;
  equal-cost idle-site-5 controls all four graphs: retained post 4/total 7 vs
  removed post 6/total 9; matched 7 true/false; no-op 9 (condensation saves two
  events); threshold1 prevented 6; threshold3/no-grow/no-organize unreachable;
  organize old states `[0,1,2]` raw permitted (witness
  `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189 schedules use
  raw-site organize); 189/189 schedules optimal `k+r+1`; exact n6 BFS matches
  2,3,4,5,6.
- **Family C adaptive topology-register** (`adaptive_topology_organization.py`,
  sha256 `63c19997c6939cdb06fb792dcfb0919b92e0dab93c35a43c63b6b952391327f5`):
  n=4 nodes 0..3 plus edge registers 4..9 (`{01:4,02:5,03:6,12:7,13:8,23:9}`),
  10 binary sites => `2^10=1024` states (all reachable). Intact min 6 witness
  `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`; growth active
  counts `1,2,3,4,5,6,7` strictly cumulative; prevented all-inactive
  unreachable (states 1); removed `bond_01,disrupt_edge_01` cost 2 returns
  initial, remaining 6/total 8; equal-cost idle edge23 retained
  `bond_01,disrupt_edge_23` leaves e01/node0 with post 5/total 7 vs removed
  post 6/total 8, matched budget 7 true/false, no-op
  `disrupt_edge_23,disrupt_edge_23` total 8 equals removed. Causal
  accessibility: initial enabled activate `[]`, enabled bonds `bond_01,
  bond_02,bond_03`; no-bond reachable states 2, max active nodes 1, no enabled
  activate in them; zero-edge reachable states 16 have no enabled activate;
  each persistent bond enables activation of a new node (01->1,12->2,23->3;
  before false, after true, writes new active node, persists). `bond_disabled`
  unreachable (states 2); `activate_disabled` unreachable (states 16);
  initial-only-node3 boundary unreachable (states 2). Connectivity
  counterexample word
  `bond_01,activate_01,bond_12,bond_02,activate_02,bond_03,activate_03,
  disrupt_edge_03` yields final `[1,1,1,1,1,1,0,1,0,0]`: all 4 nodes active,
  3 active edges `["01","02","12"]` (>=n-1) but triangle on {0,1,2} isolates
  node3 => connected=false, goal=false. Scale n=4..7 schedules 6/8/10/12 all
  4/4 optimal; exact BFS n4 min 6 (155 states explored of 1024) and n5 min 8
  (2048 explored); lower bound `2(n-1)` from n-1 node writes + n-1 edge writes.
- **Cross-family direct synthesis:** `cross_family.build_study()` runs directly
  and equals `raw["cross_family"]`; `run_all.build_raw()` equals stored raw;
  `run_all.build_summary(...)` equals stored results summary;
  `first_role_removed_total` 4/6; 10 shared principles, 6 tension keys, 6 cross
  counterexamples; `cross_family_module_note` absent. Mechanism
  classifications: Family A independent role-catalyzed generational; Family B
  cost-model delayed projection (not independent); Family C distinct adaptive
  topology-register (independent, not isomorphic to site-color baselines).
- **Data/verification observed during this rework:** raw sha256
  `7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f`,
  results sha256
  `01478a800306628225164e808dd8bdc42afd613ff616ae4b980782e8d0c39bc7`;
  `verifier.py --json` PASS (19 checks, 0 errors, 768 tamper probes, 13
  categories, 0 failures); `pytest` 8 passed; `visualize.py --check --json`
  ok=true/3 SVGs; Lean direct compile/axioms rc0. `manifest.json` is
  regenerated over all required Stage-1 artifacts (nine notes, root governance
  docs and agenda, code/Lean including `adaptive_topology_organization.py`,
  data, visualizations, and mandatory discovery note) with `claim_count=11`,
  current `claim_sha256`, exact five theorem names and verifier floor 768
  probes/13 categories; final `check_stage1.py --json` passes from repository
  root and `/tmp` with `overall=PASS` and `errors=[]`. No stale pre-rework
  manifest remains.
- **Prior art (no novelty claim):** Hordijk, Hein & Steel (2010, *Entropy*
  12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F-generated/RAF
  definitions (necessary but not sufficient for life); Gravner & Griffeath
  (1998, *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`)
  Section 2 eq. (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6).
  Both primary sources fetched and read; neighboring context only.

## Surprises

- **The second mechanism is genuinely different, but the second rule family
  was not.** The adaptive topology-register world forms edge registers that
  causally enable node activation (initial activate events none; no-bond
  reachable states only 2 with max 1 active node; each persistent bond enables
  a new node), whereas condensation's exhaustive projection onto the
  non-catalyze generational core reproduces the entire reachable transition
  relation after hiding unchanged transitions and adds exactly one priming
  event per non-empty organization profile. Condensation is best understood as
  a cost-model boundary/delayed projection, not independent mechanism
  evidence.
- **A count-plus-connectivity goal exposes a clean edge-count counterexample.**
  A reachable n=4 word activates all four nodes and leaves three active edges
  (meeting `>=n-1`) while the active graph is a triangle on {0,1,2} with node3
  isolated; connectivity spanning is load-bearing, not implied by counts.
- **Selected-witness recovery is not the same as all-reachable recovery.** The
  selected condensation optimal-witness final state recovers every active site
  in 1 event, yet exhaustive all-reachable goal-state damage on path6 has 53 of
  560 cases requiring more than one event (max 3); example goal
  `[3,4,3,3,4,0]` disrupted at site0 needs
  `disrupt_1,grow_catalyst_1,organize_0`. Generational all-reachable cases do
  all recover within one event (path 137, cycle 240, grid2x3 294; star vacuous
  0), but the general witness-relative disclaimer is essential.
- **The equal-cost effect is one event generational, two condensation, one
  adaptive.** The former text's generic "two events of remaining-goal
  reduction" was wrong for generational (removed post 5 vs retained 4 = one
  event; total 7 vs 6). Condensation is 6 vs 4 post (two events; 9 vs 7 total);
  adaptive is 6 vs 5 post (one event; 8 vs 7 total). The no-op initial controls
  equal the removed totals (7, 9, 8).
- **The condensation raw-organize transition is pervasive (141/189 schedules)**
  and the earlier docstring excluding raw sites conflicted with code; the
  corrected rule explicitly permits old states 0/1/2, and the witness
  `gather_1,condense_1,organize_0` relies on it.
- **Old `L+1` scale law failed at L>=6** because the alternating chain itself
  supplies enough scaffolds/roles (L events on n=L suffice); L=4 needs a third
  scaffold site, giving `max(L,5)`.
- **Star6 can have role0 adjacent to newly catalyzed scaffold3 yet have no
  length-4 alternating chain** because star6 has no 4-vertex simple path (max
  3 vertices); counts/adjacency alone do not diagnose the obstruction. Grid2x3
  reaches the alternating goal in 5 without catalysis, so final adjacency is
  not causal generation; path6 no-catalysis costs 7 vs 5 but is a separate
  cost-saving statement.

## Open questions

- Which structural necessities survive arbitrary local rule classes beyond
  the five Lean bounds (one-site-write first-writer/accumulation, two-predicate
  union, condensation priming, adaptive spanning)? Family-specific transition
  rules beyond the abstract conditions are carried by exact BFS/counterexamples,
  not Lean.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is alternation/generation (not merely counts or final adjacency) required for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar or count target?
- What adaptive-topology and observer-relative discovery experiments would test
  these principles independently of the declared witnesses, and do other
  topology-register mechanisms (edge/node separation, orientation, dynamic
  weights) produce different cost or recovery boundaries?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All such lifts remain unclaimed.
- Final-gates status (closed): `manifest.json` regeneration and final
  `check_stage1.py` root/`/tmp` runs are complete (`overall=PASS`,
  `errors=[]`); results summary/metadata record all five Lean theorem names
  and verifier reports no Lean metadata discrepancies. No manifest/checker
  open item remains.
