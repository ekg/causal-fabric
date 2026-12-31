# Stage 1 Discoveries — Autonomous Organization Dialectic (third auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Concrete corrected facts,
measurements, files and open questions for the third-auditor rework. Governing
vision: `DIRECTION.md`. The mandatory discovery note is
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.

## Findings

- **Third-auditor blockers addressed.** Commit `0305b9a0` was disapproved at
  `2026-12-31T12:47:25.735Z` (audit `eb287de8-666e-4886-8feb-4d41c247c53f`).
  - **Condensation proof no longer vacuous.** `AutonomousDialecticStage1.lean`
    now defines concrete `CondRuleTag` (`gather (threshold)`,
    `condense (threshold)`, `growCatalyst`, `organize`, `disrupt`) and exact
    `condRule` matching `resource_condensation.py`; `CondAdmissible e :=
    ∃ tag, e.rule = condRule tag`; `constantCatEvent_not_admissible` excludes
    the arbitrary constant no-read `CAT` writer; `condRule_structure_write` /
    `admissible_structure_write_primed_or_neighbor` show every admissible
    structure write reads a structure neighbor or overwrites old `DOUBLE`.
    `condensation_priming_lower_bound` requires initial `{VAC,RAW}`, every word
    event `CondAdmissible`, `k>=1` final structures, and proves `k+1 <=
    word.length`. Nonvacuity/correspondence: `cond_rule_examples` (all five
    tags), `cond_run_witness` path6 `[RAW,VAC,RAW,VAC,VAC,VAC]` +
    `[gather_1,condense_1,grow_catalyst_2,organize_0]` ->
    `[ROLE,CAT,CAT,VAC,VAC,VAC]` (3 structures), `cond_admissible_witness`,
    `cond_init_witness`, `cond_disrupt_run_witness`, tight
    `condensation_witness_lower_bound: 3+1 <= 4`. No universal every-
    `LocalEvent` premise remains; `theorem_map.tsv` updated exactly.
  - **Adaptive proof now site-indexed.** `adaptive_topology_spanning_lower_bound`
    uses `nodeActive edgeActive : Fin nsites → Q → Bool`, disjoint
    `Nnodes`/`Nedges`, initial node-active `<=1` and no edge-active site
    (`∀ i, edgeActive i (x i) = false`), final all `Nnodes` active and
    `>=Nnodes.card-1` edge-active in `Nedges`, giving `2*(Nnodes.card-1) <=
    word.length` via `site_indexed_accumulation_lower_bound` /
    `site_indexed_combined_structure_growth_lower_bound`. Binary `Bool` witness:
    n=4 sites 0..9, nodes 0..3/edges 4..9, `adaNodeActive`/`adaEdgeActive`,
    `adaInit` only node0 true, 6-event `adaWord` = `bond_01,activate_01,
    bond_12,activate_12,bond_23,activate_23`; premises `ada_run_witness`,
    `ada_hpartition`, `ada_hinitNode`, `ada_hinitEdge`, `ada_hfinalNodes`,
    `ada_hfinalEdges` proved by `decide`; tight `adaptive_witness_lower_bound`
    `2*(4-1)<=6`, `ada_witness_counts` = 4 nodes/3 active edges/6 events. No
    value-only predicate claim remains.
  - **Representation claim corrected.** The earlier claim that node-colour
    updates cannot reproduce activation enablement is refuted. Site-local
    richer node-colour encoding: 4 node-colour sites, alphabets 2/4/8/16,
    node j packs own activity (bit0) + incoming edge bits `e_ij` at target
    endpoint j; 22 actions (6 bond, 6 activate, 6 disrupt_edge, 4 disrupt_node);
    all `1024*22 = 22,528` state/action pairs match: enabled 12,544, disabled
    9,984, 0 discrepancies, changed-node-colour histogram `{0:5888,1:6656}`,
    max 1 changed, goal-predicate discrepancies 0, bijection verified, encoded
    intact min 6 same witness. Separate edge-register sites are NOT
    intrinsically necessary; distinction from specific family A/B baseline
    rule families remains plausible (different rule table, causal role, goal)
    but not intrinsic. Supplied-vs-emergent scope: `potential_interaction_structure
    = all_pairs_complete_supplied` (one edge register and bond/activate/
    disrupt_edge events indexed over every unordered pair i<j plus declared
    read-index/action structure) is a declared supplied specialization; active
    links/topology are emergent (initial active links `[]`); no claim fixed
    graph topology/rule-index is fully absent.
  - **Adaptive recovery boundary added.** `all_reachable_goal_damage_recovery`
    for C: 1024 reachable states (full 1024), 38 reachable goals (goal
    edge-count distribution `{3:16,4:15,5:6,6:1}`), 296 damage cases, histogram
    `{cost0:84, cost1:96, cost2:18, cost3:60, unrecoverable:38}`; all 38
    unrecoverable are `disrupt_node_0`; max recoverable 3; `all_recover_in_1 =
    false`; forward-BFS check passed 258+38 with 0 discrepancies. Cost3 example
    goal `[1,1,1,1,0,0,1,0,1,1]`, `disrupt_edge_03` ->
    `[1,1,1,1,0,0,0,0,1,1]`, repair
    `[disrupt_node_1,bond_01,activate_01]`; cost2 example `disrupt_node_1` ->
    `[1,0,1,1,0,0,1,0,1,1]` repair `[bond_01,activate_01]`; irrecoverable
    example `disrupt_node_0` -> `[0,1,1,1,0,0,1,0,1,1]`. Cross-family comparison:
    A all reachable damage recovers <=1 (path 137/25 goals, cycle 240/44,
    grid2x3 294/54, star 0/vacuous); B path6 560/105 goals with 387 cost1, 53
    >1 max 3 (example `[3,4,3,3,4,0]` disrupt_0 -> `disrupt_1,grow_catalyst_1,
    organize_0`), cycle 610/34 >1, star 610/114, grid2x3 660/20; C only 96/296
    cost1, 60 cost3, 38 irrecoverable node-0 disruptions. No universal repair
    claim; materially qualifies sustained-organization synthesis.
- **Priori rework corrections preserved.** Family A generational path/cycle/
  grid2x3 intact 5, star alternating unreachable (1296 states) because no
  4-vertex simple path (max 3; legal role-scaffold adjacency witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` -> `[3,2,1,2,0,0]`, chain3
  `[1,0,3]`, chain4 None), count-only 5; grid2x3 no-catalyze 5 (`nucleate_1,
  grow_0,grow_3,role_2,role_4`); path6 no_catalyze 7; symbolic relabeling
  invariant; corrected scale `max(L,5)`/`n>=max(L,5)` 24/24 optimal, exact n6
  BFS L4=5/L6=6, refutations L6n8/L8n9/L4n5. Family B condensation classified
  `cost_model_boundary_delayed_projection` (`independent_organizational_mechanism
  =false`): projection VAC0->0, RAW1->1, DOUBLE2->0, CAT3->2, ROLE4->3 gives
  projected reachable states equal (983/1217/1296/1296 path/cycle/star/grid),
  projected edge sets equal generational no-catalyze exactly
  (6661/8866/8788/9828), full generational extra catalyze edges
  623/756/709/733, 28 profiles (27 nonempty) each +1, goal 6 vs 5; exact B data
  retained (intact 6 all four, prevented unreachable, removed total 9, organize
  `[0,1,2]` raw permitted witness `gather_1,condense_1,organize_0` ->
  `[4,3,1,0,0,0]`, 141/189 schedules, 189/189 optimal `k+r+1`, exact n6 BFS
  2,3,4,5,6). Equal-cost savings: A one (4/6 vs 5/7, matched 6 true/false,
  no-op 7), B two (4/7 vs 6/9, matched 7 true/false, no-op 9), C one
  (5/7 vs 6/8, matched 7 true/false, no-op 8). Family C n=4 intact 6 witness
  `bond_01,activate_01,bond_12,activate_12,bond_23,activate_23`, active counts
  1..7 strictly cumulative, prevented unreachable, removed total 8, bond/activate
  disabled unreachable (states 2/16), oriented boundary unreachable (states 2),
  causal accessibility initial activates [], bonds `bond_01,bond_02,bond_03`,
  no-bond states 2 max 1 active node, zero-edge states 16 no enabled activate,
  each persistent bond enables new node; connectivity counterexample
  `[1,1,1,1,1,1,0,1,0,0]` (3 edges but disconnected); scale n=4..7 6/8/10/12
  optimal, exact BFS n4 min6/n5 min8, site-indexed lower bound 2(n-1).
- **Lean and data/verification observed.** Lean sha256
  `9764ee339ac4ad93766dd8d9f54633acabda786b1285117936456776ea03abe0`, compile
  rc0 and axiom probe rc0 with standard axioms only (`first_writer_necessity`:
  `propext, Quot.sound`; the other four: `propext, Classical.choice,
  Quot.sound`), witness axioms standard/none, forbidden tokens empty;
  `theorem_map.tsv` five exact rows; the five synchronized theorem names in
  Lean/run_all/results/verifier/checker/manifest are
  `first_writer_necessity`, `autonomous_accumulation_lower_bound`,
  `combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`,
  `adaptive_topology_spanning_lower_bound`. Data raw sha256
  `ebf33f303df927116a39fe266e05e3c804d5206df4136a33c51ec6d0cf189188`,
  results sha256
  `32d37fb427bf391ed624921951915a45175d7eb2ec8aa7f314cf0c0013152b6a`;
  `results.data_files.raw.json` matches raw; summary records all five Lean names;
  cross-family counts 11 shared principles, 6 tension keys, 9 counterexamples;
  visualization metadata raw hash matches current raw and
  `visualize.py --check` ok=true/3 SVGs/errors=[]. After concurrent verifier
  worker finalized gate files: verifier PASS rc0, 23 checks, 0 errors, 940
  tamper probes/14 categories (`auditor_rework3` included), `tamper_failures=[]`;
  pytest 9 passed; direct recomputation of the encoding and adaptive recovery
  matched raw exactly. The final-gates worker regenerated `manifest.json`
  (claim_count=11, claim_sha256 `1a71a9e3...`, five theorem names, tamper floor
  940/14), and final `check_stage1.py --json` from repository root and `/tmp`
  reports overall PASS with `errors=[]` (verifier PASS 23 checks/0 errors/940
  probes/14 categories/0 failures, pytest 9 passed, visualize ok=true/3 SVGs,
  Lean compile rc0 with all five theorem axioms standard only).
- **Prior art (context only; no novelty claim).** Hordijk/Hein/Steel (2010,
  *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`) Section 2 RA/F/RAF
  definitions (necessary not sufficient for life); Gravner/Griffeath (1998,
  *Adv. Appl. Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq.
  (2.1) Threshold Growth, Theorem 1 Shape Theorem (PDF p. 6). Primary sources
  fetched/read directly in this rework; alternative terminology search found no
  direct prior art matching this finite construction.

## Surprises

- **The impossibility representation claim was simply false.** A site-local
  richer node-colour encoding packing own activity plus incoming edge bits at
  target endpoints reproduces all 22,528 state/action pairs with zero
  discrepancies and at most one node colour changed; separate edge-register
  sites are not intrinsically necessary. The adaptive mechanism's remaining
  distinctness is in its rule structure/causal role/goal, not register
  existence. The all-pairs complete potential interaction index is supplied;
  only active links/topology are emergent.
- **The adaptive recovery boundary is much harsher than the selected witness
  suggested.** Selected-witness recovery is one-step, yet all-reachable
  recovery on 38 adaptive goals/296 cases has only 96 cost1, 60 cost3, and 38
  irrecoverable `disrupt_node_0` cases (max recoverable 3). Persistence under
  arbitrary single-site damage is rule-dependent and cannot be assumed.
- **Both new Lean theorems needed non-vacuous semantics before they could say
  anything about their models.** The universal every-`LocalEvent` condensation
  premise admitted a constant no-read structure writer and became inconsistent;
  the value-only adaptive predicates could not distinguish binary node vs edge
  activity in a state containing both 0 and 1. Concrete admissible rules and
  site-indexed predicates plus positive witnesses (`cond_run_witness`,
  `ada_witness_counts`) repair both.
- **A second rule family (condensation) is a delayed projection, not a second
  mechanism.** Projection onto the non-catalyze generational core reproduces the
  full transition relation after hiding unchanged transitions and adds exactly
  one priming event per non-empty organization profile. The adaptive
  topology-register world is the genuinely distinct second mechanism candidate,
  with explicit supplied-potential/emergent-link and representation scope.
- **Equal-cost effects differ across families (A one, B two, C one).** The old
  generic two-event statement was wrong for generational (post 5 vs 4; total 7
  vs 6), while condensation is two (6 vs 4; 9 vs 7) and adaptive is one (6 vs 5;
  8 vs 7); no-op totals 7/9/8 equal removed totals.
- **Star obstruction and grid no-catalyze boundary survive.** Star6 has role0
  adjacent to newly catalyzed scaffold3 (`[3,2,1,2,0,0]`, chain3 `[1,0,3]`) yet
  no length-4 alternating chain because it has no 4-vertex simple path; grid2x3
  reaches the alternating goal in 5 without catalysis, so final adjacency is not
  causal generation by catalysis; path6 no-catalysis costs 7 vs 5 separately.
- **Condensation raw-organize is pervasive (141/189 schedules)** and old
  docstrings conflicted with code; corrected rule `organize 0/1/2 -> 4` with raw
  1 permitted and witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`.
- **Old `L+1` scale law failed at L>=6** because the alternating chain itself
  supplies enough scaffolds/roles; L=4 needs a third scaffold site, giving
  `max(L,5)`.

## Open questions

- Which structural necessities survive arbitrary local rule classes beyond the
  five Lean theorems (one-site-write first-writer/accumulation, two-value-
  predicate union, concrete admissible-rule condensation priming, site-indexed
  adaptive spanning)? General arbitrary-rule characterization remains open.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is there a general representation-invariance theorem for edge-register/node-
  colour encodings? This encoding refutes intrinsic separate-register necessity
  for the declared adaptive world, but the general characterization is open.
- Are there universal repair rates? Explicitly no for studied B/C all-reachable
  cases and A star is vacuous; general repair-law characterization remains open.
- Is alternation/generation (not merely counts or final adjacency) required for
  cumulative organization generally, and how should organization profiles be
  compared across rule families without a single scalar or count target?
- What other topology-register mechanisms and observer-relative discovery
  experiments test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require, and
  can any be derived rather than assumed? All general/stochastic/infinite/
  physical lifts remain unclaimed.
- Final-gates status (complete): concurrent verifier worker finalized verifier
  (`8cc630ad...`, 23 checks/940 probes/14 categories), tests (`7dc248ec...`),
  checker (`438519d2...`); the final-gates worker regenerated `manifest.json`
  over all required final artifacts with exact hashes, claim_count=11, current
  claim_sha256, five theorem names and tamper floor 940/14; final
  `check_stage1.py --json` from repository root and `/tmp` overall PASS with
  `errors=[]`.
