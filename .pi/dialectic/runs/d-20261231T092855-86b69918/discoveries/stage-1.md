# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic,
second auditor rework. Notes: `notes/autonomous_organization/dialectic/stage1/`.
The independent auditor disapproved commit `77d76113` at
`2026-12-31T11:27:30.917Z` (auditId `5f14297d-f5b4-4f57-a2fe-cde658fa612c`);
all five blockers are addressed in the current artifacts. This documentation
worker wrote the permitted Stage-1 notes (orientation.md retained as the
already-compliant pre-work record; report/STATUS/ASSUMPTIONS/dispositions/
evidence_record/claims/theorem_map/discoveries updated) and this discovery
note; it did not edit code, data, tests, verifier, checker, Lean,
visualizations, manifest or prior files.

## Findings

- **Orientation:** `orientation.md` is a compliant pre-work second-rework
  orientation citing `DIRECTION.md`, with the five AGENTS/DIRECTION points and
  an explicit statement that it precedes substantive second-rework code/data/
  documentation edits; no stale admission that orientation preceded only
  documentation work remains.
- **Two genuinely distinct mechanisms; condensation reclassified.** Family A
  (role-catalyzed generational scaffold/role) and Family C
  (`adaptive_topology_organization.py`, nodes + edge registers, autonomous
  `bond`/`activate`/`disrupt`, not site-colour relabeling) are independent
  mechanisms. Family B resource condensation is explicitly
  `cost_model_boundary_delayed_projection` (`independent_organizational_mechanism
  =false`), not independent mechanism evidence: projecting `DOUBLE(2)->vacant(0)`,
  `CAT(3)->scaffold(2)`, `ROLE(4)->role(3)` (`VAC0->0`, `RAW1->1`) makes
  projected condensation reachable states equal on all four graphs
  path/cycle/star/grid2x3 and makes projected transition edges (after hiding
  unchanged transitions) equal the generational no-catalyze relation exactly
  (6661/8866/8788/9828 edges); full generational adds extra catalyze edges
  623/756/709/733; all 28 organization count profiles per graph (27 non-empty)
  cost exactly +1 condensation event; goal 6 vs count-only 5.
- **Family C adaptive topology-register facts:** n=4 site layout nodes 0..3 and
  edge registers 4..9 (`01:4,02:5,03:6,12:7,13:8,23:9`), `2^10=1024` states;
  intact min 6 witness `bond_01,activate_01,bond_12,activate_12,bond_23,
  activate_23`; organized active counts `1..7` strictly cumulative; prevented
  all-inactive unreachable; removed `bond_01,disrupt_edge_01` cost 2 returns
  initial, total 8; equal-cost idle edge23 retained `bond_01,disrupt_edge_23`
  vs removed `bond_01,disrupt_edge_01` gives retained post 5/total 7 vs removed
  post 6/total 8, matched budget 7 true/false, no-op total 8 equals removed;
  `bond_disabled` unreachable (states 2), `activate_disabled` unreachable
  (states 16); initial activate events `[]`, no-bond reachable states 2 with
  max active nodes 1, zero-edge reachable states 16 with no enabled activate,
  each persistent bond enables activation of a new node (`01->1`, `12->2`,
  `23->3`); connectivity counterexample word
  `bond_01,activate_01,bond_12,bond_02,activate_02,bond_03,activate_03,
  disrupt_edge_03` yields `[1,1,1,1,1,1,0,1,0,0]`: all 4 nodes active, 3 active
  edges `["01","02","12"]` (>= n-1) but node 3 isolated, connected/goal false;
  scale n=4..7 schedules 6/8/10/12 all 4/4 optimal; exact BFS n4 min 6 (155
  states explored of 1024) and n5 min 8 (2048 explored); lower bound `2(n-1)`.
- **Family A generational facts:** path/cycle/grid2x3 intact min 5, path/cycle
  witness `nucleate_1,grow_0,role_2,catalyze_3,role_4` final
  `[2,2,3,2,3,0]` chain `[1,2,3,4]`, organized counts `0..5`; grid2x3 witness
  `nucleate_1,grow_0,grow_3,role_2,role_4` chain `[2,1,4,3]`; star6 alternating
  goal unreachable (1296 states) because star6 has no 4-vertex simple path (max
  3 vertices), not role-scaffold inability: legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]`, role0
  adjacent newly catalyzed scaffold3, chain3 `[1,0,3]`, chain4 None; star
  count-only goal 5; prevented unreachable; removed total 7 (matched 5 fails);
  first role 2/4/unreachable prevented; variants no_catalyze 7 (count-only 5),
  no_grow 5, role_scaffold_only 5; grid2x3 no-catalyze reaches alternating goal
  in 5 (final adjacency != causal generation by catalysis); symbolic relabeling
  invariant; corrected scale `max(L,5)`/`n>=max(L,5)` 24/24 optimal, exact n6
  BFS L4=5/L6=6, refutations L6 n8, L8 n9, L4 n5.
- **Equal-cost controls and numerical correction:** Family A idle site 5
  retained `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (cost 2):
  retained post 4/total 6 vs removed post 5/total 7; matched budget 6
  true/false; no-op 7. **Generational comparison saves one event (5 vs 4 post;
  7 vs 6 total), not two.** Family B retained 4/7 vs removed 6/9 saves two
  (matched 7 true/false; no-op 9). Family C saves one (6 vs 5 post; 8 vs 7
  total; matched 7 true/false; no-op 8). No document claims both families save
  two events.
- **Recovery boundary:** old selected-witness fields renamed
  `witness_final_state_recovery`, `witness_all_single_site_recoverable`,
  `witness_max_repair_cost` (witness-relative); separate exact
  `all_reachable_goal_damage_recovery`. Generational all cases recover within
  one event (max 1; path 137 [117 cost1, 20 cost0], cycle 240 [204/36], grid2x3
  294 [250/44], star 0 cases/vacuous; 0 >1, 0 unrecoverable). Condensation
  path6 560 cases: 387 cost1, 53 >1 (max 3), 120 cost0, 0 unrecoverable; example
  goal `[3,4,3,3,4,0]`, disrupt site 0 needs 3 events
  `disrupt_1,grow_catalyst_1,organize_0`; cycle 610/34, star 610/114, grid2x3
  660/20, all max 3, all_recover_in_1 false. No universal one-step recovery
  claim.
- **Lean five theorems:** `first_writer_necessity` (axioms propext,
  Quot.sound), `autonomous_accumulation_lower_bound`,
  `combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`,
  `adaptive_topology_spanning_lower_bound` (other four: propext,
  Classical.choice, Quot.sound). Compile/axiom probe rc0, no forbidden tokens.
  Condensation primed theorem: disjoint structure/primed predicates, no initial
  structure/primed, new structure needs structure read neighbor or primed old
  write-site value, k>=1 structure sites => k+1<=length (CAT|ROLE structure,
  DOUBLE primed; k+r+1). Adaptive spanning theorem: disjoint node/edge
  predicates/sites, initial node<=1, final all Nnodes and >=Nnodes.card-1
  edges => length>=2(Nnodes.card-1) (matches 2(n-1)). `theorem_map.tsv` has
  all five rows; source declares/checker audits five;
  `results.summary.lean_theorems` now records all five names
  (`lean_recorded_discrepancies=[]`).
- **Observed verification:** `verifier.py --json` PASS, 19 checks, 0 errors,
  768 tamper probes/13 categories, 0 failures; `pytest` 8 passed;
  `visualize.py --check --json` ok=true/3 SVGs; direct build/data consistency
  true; raw sha256 `7302ed6d...`, results sha256 `01478a80...`. `manifest.json`
  is regenerated over all required Stage-1 artifacts (nine notes, root
  governance docs and agenda, code/Lean including
  `adaptive_topology_organization.py`, data, visualizations, and this mandatory
  discovery note) with `claim_count=11`, current `claim_sha256`, exact five
  theorem names and verifier floor 768 probes/13 categories; final
  `check_stage1.py --json` passes from repository root and `/tmp` with
  `overall=PASS` and `errors=[]`. No stale pre-rework manifest remains.
- **Prior art (context only):** Hordijk, Hein & Steel (2010, *Entropy*
  12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F-generated/RAF
  definitions (necessary not sufficient for life); Gravner & Griffeath (1998,
  *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq.
  (2.1), Theorem 1 Shape Theorem (PDF p. 6). Both primary sources fetched and
  read; no novelty claim.

## Surprises

- The second mechanism is genuinely different, but the second rule family was
  not: the adaptive topology-register network's edge registers causally enable
  node activation, whereas condensation is an exhaustive delayed projection of
  the non-catalyze generational core with exactly one extra priming event per
  non-empty organization profile.
- A reachable adaptive state can have all 4 nodes active and 3 active edges
  (>=n-1) while the active graph is a disconnected triangle on {0,1,2}; the
  spanning-connectivity clause is load-bearing.
- Selected-witness recovery and all-reachable recovery differ sharply:
  condensation's selected witness recovers all active sites in 1 event, yet
  path6 all-reachable has 53/560 cases requiring >1 event (max 3; example
  `[3,4,3,3,4,0]` disrupted at 0 needs
  `disrupt_1,grow_catalyst_1,organize_0`). Generational all-reachable cases do
  recover within one event on path/cycle/grid2x3, star vacuous.
- The equal-cost effect is one event for Family A (5 vs 4 post) and Family C
  (6 vs 5 post), two for Family B (6 vs 4 post); the old generic two-event
  claim was wrong for generational.
- The condensation raw-organize transition is pervasive (141/189 schedules)
  and the old docstring excluding raw sites conflicted with code.
- Old `L+1` scale law failed at L>=6 because the chain itself supplies enough
  scaffolds/roles; L=4 needs a third scaffold site, giving `max(L,5)`.
- Star6 can have a role adjacent to newly catalyzed scaffold3 (legal witness
  chain3 `[1,0,3]`) yet no length-4 alternating chain (no 4-vertex simple
  path); counts/adjacency alone miss the obstruction. Grid2x3 reaches the
  alternating goal in 5 without catalysis, so final adjacency is not causal
  generation; path6 no-catalysis costs 7 vs 5 separately.

## Open questions

- Which structural necessities survive arbitrary local rule classes beyond
  the five Lean bounds? Family-specific transition rules beyond the abstract
  priming/spanning conditions remain carried by exact BFS/counterexamples.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is alternation/generation (not merely counts or final adjacency) needed for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar?
- What other topology-register mechanisms and observer-relative discovery
  experiments test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All such lifts remain unclaimed.
- Final-gates status (closed): `manifest.json` regeneration and final
  `check_stage1.py` root/`/tmp` runs are complete (`overall=PASS`,
  `errors=[]`); results summary already records all five Lean theorem names
  and verifier reports no Lean metadata discrepancies. No manifest/checker
  open item remains.
