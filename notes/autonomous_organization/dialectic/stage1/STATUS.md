# Stage 1 Status — Autonomous Organization Dialectic (second auditor rework)

Run `d-20261231T092855-86b69918`, stage 1. Rework after the independent
auditor's second disapproval (commit `77d76113`, audit verdict `disapproved`,
`at=2026-12-31T11:27:30.917Z`, auditId `5f14297d-f5b4-4f57-a2fe-cde658fa612c`).
The scientific, formalization and documentation corrections are present in the
current artifacts. This note records measured facts and final gate outputs;
`manifest.json` has been regenerated over all required Stage-1 artifacts and
`check_stage1.py --json` passes from repository root and `/tmp` with
`overall=PASS` and `errors=[]`.

## Current measured status

- **Orientation:** `orientation.md` is a pre-work record for this second
  substantive rework, citing `DIRECTION.md`, with the five required points and
  no claim that orientation preceded only documentation work. Its five points
  are retained unchanged.
- **Family A generational** (`generational_organization.py`, sha256
  `fa31067b9ba47544410e9402407e41d9b1385cca8b24949826f6350e50c3b700`):
  path/cycle intact witness `nucleate_1,grow_0,role_2,catalyze_3,role_4`
  (`min 5`, final `[2,2,3,2,3,0]`, chain `[1,2,3,4]`, organized counts
  `0,1,2,3,4,5` strictly cumulative); grid2x3 witness
  `nucleate_1,grow_0,grow_3,role_2,role_4` (`min 5`, final
  `[2,2,3,2,3,0]`, chain `[2,1,4,3]`); star6 alternating-chain goal
  unreachable (1296 states) because star6 has no 4-vertex simple path (max
  simple path 3 vertices), **not** because roles cannot neighbor scaffolds
  (legal witness `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends
  `[3,2,1,2,0,0]`, role0 adjacent newly catalyzed scaffold3, chain3
  `[1,0,3]`, chain4 `None`; count-only goal reaches 5). Prevented single raw
  unreachable; removed prefix `nucleate_seed,disrupt_seed` (cost 2) returns
  initial, total min 7 on path/cycle/grid2x3 (matched budget 5 fails), star
  total null; first scaffold 1; first role 2 intact / 4 removed total /
  unreachable prevented; selected-witness final-state recovery all 5 active
  sites in 1 event on path/cycle/grid2x3 (star empty).
- **Family A variants/scale:** path6 no_catalyze 7 (count-only 5), no_grow 5,
  role_scaffold_only 5; grid2x3 no-catalyze reaches alternating goal in 5
  (`nucleate_1,grow_0,grow_3,role_2,role_4`, chain `[2,1,4,3]`, 0 catalyze);
  symbolic relabeling preserves min 5 and witness; corrected scale law
  `max(L,5)` events / `n>=max(L,5)` capacity on path/cycle for even `L>=4`,
  24/24 schedules optimal, exact n6 path BFS L4=5/L6=6; refutation
  counterexamples L6 n8 (6 events), L8 n9 (8 events), L4 n5 (5 events).
- **Equal-cost controls:** Family A (idle vacant site 5, path/cycle/grid2x3)
  retained `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (cost 2):
  retained post 4/total 6 vs removed post 5/total 7; matched budget 6
  retained succeeds/removed fails; no-op initial total 7 equals removed. The
  generational comparison saves **one** event (5 vs 4 post; 7 vs 6 total), not
  two. Family B (all four graphs; idle site 5, star seed 0): retained
  `gather_1,condense_1,disrupt_5` vs removed `gather_1,condense_1,disrupt_1`
  (cost 3): retained 4/7 vs removed 6/9 (saves two), matched 7 true/false,
  no-op 9. Family C (idle edge register 23 at site 9): retained
  `bond_01,disrupt_edge_23` vs removed `bond_01,disrupt_edge_01` (cost 2):
  retained 5/7 vs removed 6/8 (saves one), matched 7 true/false, no-op 8.
- **Family B condensation** (`resource_condensation.py`, sha256
  `2dba873c0e1974cecff2d38bd36afa15454ea40d92501f9a4be001eb0bf78922`):
  intact 6 all four fabrics, prevented unreachable, removed total 9 (matched
  budget 7 fails), first catalyst 2, first role 3 intact/6 removed, threshold1
  prevented 6, threshold3/no-grow/no-organize unreachable, organize old states
  `[0,1,2]` with raw permitted (witness `gather_1,condense_1,organize_0` ->
  `[4,3,1,0,0,0]`, 141/189 scale schedules use raw-site organize), 189/189
  schedules optimal `k+r+1`, exact n6 BFS matches 2,3,4,5,6. It is classified
  `cost_model_boundary_delayed_projection` (`independent_organizational_mechanism
  =false`), not an independent mechanism.
- **Condensation projection boundary:** projection VAC0->0, RAW1->1,
  DOUBLE2->0, CAT3->2, ROLE4->3 makes projected reachable states equal on all
  four graphs and projected transition edges (after hiding unchanged
  transitions) equal the generational no-catalyze relation exactly
  (6661/8866/8788/9828 path/cycle/star/grid2x3); full generational adds extra
  catalyze transitions 623/756/709/733; all 28 organization count profiles per
  graph (27 non-empty) cost exactly +1, goal 6 vs 5.
- **Family C adaptive topology-register** (`adaptive_topology_organization.py`,
  sha256 `63c19997c6939cdb06fb792dcfb0919b92e0dab93c35a43c63b6b952391327f5`):
  n=4 nodes 0..3 plus edge registers 4..9, 10 sites => `2^10=1024` states;
  intact min 6 witness `bond_01,activate_01,bond_12,activate_12,bond_23,
  activate_23`; growth active counts `1..7` strictly cumulative; prevented
  all-inactive unreachable; removed `bond_01,disrupt_edge_01` (cost 2) returns
  initial and total 8; equal-cost retained 5/7 vs removed 6/8, matched 7
  true/false, no-op 8; bond_disabled unreachable (states 2);
  activate_disabled unreachable (states 16); causal accessibility: initial
  enabled activate `[]`, no-bond states 2 max active nodes 1, each persistent
  bond enables activation (`bond_01->1`, `bond_12->2`, `bond_23->3`); zero-edge
  reachable states 16 have no enabled activate; connectivity counterexample
  word `bond_01,activate_01,bond_12,bond_02,activate_02,bond_03,activate_03,
  disrupt_edge_03` yields all 4 nodes active and 3 active edges `["01","02",
  "12"]` but connected false/goal false; scale n=4..7 events 6/8/10/12 all
  optimal, exact BFS n4 min 6 (155 states explored of 1024) and n5 min 8 (2048
  explored); lower bound `2(n-1)`.
- **Recovery boundary:** selected-witness recovery fields renamed
  `witness_final_state_recovery`, `witness_all_single_site_recoverable`,
  `witness_max_repair_cost`; separate `all_reachable_goal_damage_recovery`.
  Family A all-reachable: all cases recover within one event (max 1; path 137
  [117 cost1, 20 cost0], cycle 240 [204/36], grid2x3 294 [250/44], star 0;
  0 cases >1, 0 unrecoverable). Family B all-reachable: path 560 cases (387
  cost1, 53 >1, 120 cost0, max 3), cycle 610/34, star 610/114, grid2x3 660/20;
  example goal `[3,4,3,3,4,0]`, disrupt site 0, 3 events
  `disrupt_1,grow_catalyst_1,organize_0`. No universal one-step claim.
- **Lean** (`AutonomousDialecticStage1.lean`, sha256
  `eb039f3c9bb3ec0d1d6c85b3118e5b7cd36d1bbcc9edeb5711b47acbaa1a8948`):
  five theorems declared/checked: `first_writer_necessity` (axioms `propext,
  Quot.sound`), `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` (`propext, Classical.choice,
  Quot.sound`), `condensation_priming_lower_bound` (same), and
  `adaptive_topology_spanning_lower_bound` (same). Compile rc0; no forbidden
  tokens; `theorem_map.tsv` has all five rows; `results.summary.lean_theorems`
  now records all five names (`lean_recorded_discrepancies=[]`), and
  source/checker audit all five.
- **Stored data:** `data/raw.json` 404983 bytes, sha256
  `7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f`;
  `data/results.json` 75576 bytes, sha256
  `01478a800306628225164e808dd8bdc42afd613ff616ae4b980782e8d0c39bc7`;
  `results.data_files.raw.json` matches raw; direct builds and
  `run_all.build_raw()`/`build_summary()` match stored artifacts.

## Final gate outputs

- `verifier.py --json`: **PASS**, rc0, 19 checks, `errors=[]`, 768 tamper
  probes, 13 categories, `tamper_failures=[]`;
  `lean_source_declared_theorems` all five; `lean_source_forbidden_tokens=[]`.
- `pytest -q .../test_stage1_contract.py`: **8 passed** (run with no cache/
  bytecode writes).
- `visualize.py --check --json`: **ok=true**, 3 SVGs, `errors=[]`,
  `raw_sha256=7302ed6d...`, `semantics_sha256=31304fb0...`,
  `metadata_sha256=1b55d620...`.
- Lean direct compile and five-theorem `#print axioms` probe: rc0; standard
  axioms only as listed above.
- `manifest.json` regenerated after these notes were finalized, with exact
  sha256 hashes for all nine notes, root governance docs and agenda, code and
  Lean, data, visualizations, `adaptive_topology_organization.py`, and the
  mandatory discovery note; `claim_count=11`, current `claim_sha256`, the
  five-theorem list, and verifier tamper floor 768 probes / 13 categories.
- `check_stage1.py --json`: **overall PASS**, `errors=[]`, from repository
  root and from `/tmp`; verifier PASS (0 errors, 768 probes/13 categories),
  pytest 8 passed, visualize ok=true 3 SVGs, all five Lean theorems compile
  rc0 with standard axioms only.
- **Final-gates record:** `claims.tsv` has 11 data rows (AO-D1-01..11); the
  refreshed manifest records `claim_count=11`, current `claim_sha256`, updated
  `run_all.py` (`0bd58985...`) and `results.json` (`01478a80...`) hashes, the
  five-theorem list, and the observed verifier tamper floor (768 probes / 13
  categories).

## Scope, residual risks and open items

- Finite deterministic exact local-event worlds only; no primitive global
  clock, metric, lattice, physical curvature, quantum, gravity, agency or
  evolutionary-selection claim. Low-diameter topology is not equated with
  spatial dimension.
- Family B is a cost-model delayed-projection boundary, not independent
  mechanism evidence; Family C is the second independent mechanism. Recovery
  claims are witness-relative plus the explicit all-reachable boundary.
- Family-specific transition rules are carried by exact BFS/counterexamples,
  not Lean; the Lean file carries the five shared/network lower bounds. General
  stochastic/continuous/infinite-state/asymptotic organization, universal
  shared-fabric laws and all physical/quantum/gravity lifts remain open and
  unclaimed.
- Prior-art context only (Gravner–Griffeath 1998; Hordijk–Hein–Steel 2010); no
  novelty claim.
- No files are staged in git (`git diff --cached --name-only` is empty).

## Files written by this documentation rework

`notes/autonomous_organization/dialectic/stage1/{report.md,STATUS.md,
ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,theorem_map.tsv,
discoveries.md}` and
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
(`orientation.md` is retained as the already-compliant pre-work second-rework
orientation; no other files were written by this worker).
