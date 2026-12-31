# Necessary Fabric Stage 1 Evidence Record

Governing vision read in full: `DIRECTION.md`; orientation:
`notes/necessary_fabric/stage1/orientation.md`. Baseline before Stage 1:
`b99d1800`; prior Stage 1–6 necessary-causal-geometry trees are preserved
byte-identically; root `claims.tsv` unchanged.

## 1. Artifacts

- Code: `experiments/necessary_fabric/stage1/{core.py,lane_a.py,lane_b.py,lane_c.py,lab_observer.py,lane_c_discovery.py,lab_observer_discovery.py,lane_d.py,lane_e.py,lane_f.py,run_all.py,verifier.py,visualize.py,check_stage1.py,test_stage1_contract.py,NecessaryFabricStage1.lean}`.
- Data: `data/{raw.json,results.json}`, `data/lab/{public,private,observer}/*.json`,
  `data/lab_discovery/{public,private,observer}/*.json`.
- Notes: `notes/necessary_fabric/stage1/{orientation.md,claims.tsv,theorem_map.tsv,prior_art/source_review.md,lanes/*.md,visualizations/*.svg,visualizations/metadata.json,audit/*.md,report.md,STATUS.md,ASSUMPTIONS.md,discoveries.md}`.
- `theorem_map.tsv` has 5 rows: 3 retention/operational-correspondence theorems
  with no axioms; 2 resource lower-bound theorems with standard Mathlib axioms
  `propext, Classical.choice, Quot.sound`.

## 2. Commands / validation output (final rework)

1. **Independent verifier:** `python3 experiments/necessary_fabric/stage1/verifier.py`
   -> exit 0, `status: PASS`, 9 checks, `errors: []`, 61 tamper probes across
   10 categories, `tamper_failures: []`.
2. **Checker:** `python3 experiments/necessary_fabric/stage1/check_stage1.py --json`
   from repo root and `/tmp` -> `overall: PASS`, `errors: []`; checks required
   docs/notes/claims, manifest hashes, prior-artifact git preservation, verifier,
   Lean compile/axioms, pytest, accessible visualization semantics.
3. **Lean compile:** `cd proofs/lean_mathlib && lake env lean
   .../NecessaryFabricStage1.lean` -> rc0. `#print axioms`:
   - `recovery_preserves_distinct_damaged_states` no axioms
   - `state_repair_preserves_distinct_damaged_states` no axioms
   - `repair_restores_empty_continuation` no axioms
   - `generative_event_lower_bound` `[propext, Classical.choice, Quot.sound]`
   - `generative_cost_lower_bound` `[propext, Classical.choice, Quot.sound]`
   No `sorry`, `admit`, `native_decide`, `unsafe`, custom `axiom`.
4. **Pytest:** `pytest -q experiments/necessary_fabric/stage1/test_stage1_contract.py`
   -> 13 passed.
5. **Visualizations:** `python3 visualize.py --check --json` -> ok true,
   3 accessible SVGs (`persistence_profiles.svg`, `geometry_response.svg`,
   `observer_access.svg`) + `metadata.json` checksums/semantics match raw.
6. **Preservation:** prior `necessary_causal_geometry` paths and root `claims.tsv`
   match baseline git HEAD; only additive Stage-1 paths, living docs, and
   tracked discovery note changed.

## 3. Exact numerical evidence (`data/raw.json`)

### Lane A
Table in `STATUS.md`/`report.md`: dying (closed T, recoverable F, generative F,
1 state), static (T,T,F,1), noisy (T,T,F,2), repair (T,T,F,maxcost 1,1),
reproductive_repair (T,T,T,3). Richer:
- periodic: cycle_length 2, nontrivial true, states `[0,1],[1,1]`, actions
  `["toggle0","toggle0"]`, path `["toggle0"]`;
- functional_replacement: true, changed_encoding true, word `["set1"]`, state
  `[1,1]`, readout `"1"` preserved;
- accumulation: roles `[[0],[0,1],[0,1,2]]`, actions
  `["reproduce1","reproduce2"]`, max growth events 2, new roles 2.

### Lane B
- Retention positive witness: states `[[0,0],[1,0]]`, damaged
  `{"(0, 0)":[0,0],"(1, 0)":[1,1]}`, common repair `["clear1"]`, distinct true.
- Collapse boundary `erase0`: both `[0,0]`, no universal repair word <=3;
  enumeration 64 checked, 4 universal restore pairs, 0 collapsed.
- Observer pair: read sites `[0,2]`, actions `["pulse","reset1","toggle"]`,
  relation size 6, equivalent true, pulse costs `"1"`/`"2"`, min enabled action
  costs `"1"`/`"1"`, hidden h after pulse 0/1.
- Resource lower-bound study `B_GENERATIVE_RESOURCE_LOWER_BOUND`: uniform
  (lb2, actual count2, actual cost `"2"`, tight); weighted site costs 2,3
  (lb2, actual2, weighted lb/actual `"5"`, tight); redundant storage
  (init `[1,1,0]`, lb1, actual1, weighted `"3"`, tight); chain cost comparison
  no-shortcut (events3,cost3), shortcut cost2 (events1,cost2), shortcut cost4
  (events1, weighted min cost3 via base word); nonlocal broadcast boundary
  events1 vs local lb2, violates by 1. Lean resource theorems as above.

### Lane C / C2
C1 lab: train7/query7, tree root `source_max_distance<=3/2`, left
`role_fraction<=2/3`; 7/7 correct, accuracy `"1"`, no confident wrong, query
descriptions generic, separate `lab_observer.py`.
C2 discovery: train 25 (5 fabrics × 5 train rules `const0,const1,identity,copy,or`),
queries 10 on heldout `xor,majority` across 5 fabrics; public files transition
tables only with generic ids; separate stdlib-only `lab_observer_discovery.py`;
predictions committed before reveal; exact 10/10 persistent_org, generative,
core_size, max_active; 0 mismatches. By rule: xor persistent/generative true
3/5, majority 1/5. By fabric class: geometric 2/6, low-diameter 2/4; max_active
values listed in raw.

### Lane D
Ring 8 signal sites + flag (9 local sites): source0 base `[0,1,2,3,4,5,6,7]`,
shortcut `[0,1,2,3,1,2,3,4]`, sums 28->16 delta12, all-pairs 224->194 delta30,
pair0->4 4->1, removal restores. Star: hub `[0,1,1,1,1,1,1,1]` delta0; leaf1
`[1,0,2,2,2,2,2,2]` -> `[1,0,1,2,2,2,2,2]` sums13->12 delta1; all-pairs
98->97; diameter2. Full interface observer equivalent false relation4 witness
`["short_forward"]`; flag reading false witness `[]`; restricted interface
equivalent true relation24. Fixed external model 0->4=4 vs internal1; star
1->2=2 vs internal1. Adaptive world edges initial `[[0,1],[1,2],[2,3]]`,
installed plus `[0,2]`, distances `[0,1,2,3] -> [0,1,1,2] -> [0,1,2,3]`,
removal restores initial state.

### Lane E / F
Lane E: 5 lifts, all `claimed_this_stage=false`,
`all_physical_claims_unclaimed=true`; extra axioms A1–A4/B1–B3/C1–C3/D1–D4/E1–E2.
Lane F: 6 attacks F1–F6; preserved disagreements/refutations; F6 updated with
full-interface witness and fixed-model/internal geometry distinction.

## 4. Claim reconciliation

| ID | Status | Evidence | Caveat |
|---|---|---|---|
| NF1-01 | theorem | core.py; lane_a richer; verifier/tests | finite exact worlds; asymptotic open |
| NF1-02 | theorem | Lean retention + resource theorems; lane_b study; verifier | policy-conditional retention; one-site-write locality for bound |
| NF1-03 | counterexample | lane_a controls; lane_f F1 | not all scalar measures |
| NF1-04 | counterexample | lane_b collapse; lane_f F3 | scope condition |
| NF1-05 | theorem | lane_b observer pair; verifier BFS | declared interface |
| NF1-06 | theorem | lane_d matrices/bisim/adaptive; verifier; SVGs | finite n=8; no physical geometry |
| NF1-07 | theorem | lane_c + lane_c_discovery; data labs; verifier replay | finite labs only |
| NF1-08 | counterexample | lane_c families; lane_d; lane_f F2 | no full definition of geometry |
| NF1-09 | open | lane_e; source_review | physical/quantum/gravity unclaimed; full-text debt |

## 5. Source review / prior art

`prior_art/source_review.md`: abstract/metadata-level fetch of
Chiribella–D'Ariano–Perinotti arXiv:1011.6451, Müller–Masanes arXiv:1206.0630,
Hardy arXiv:gr-qc/0608043, Surya arXiv:1903.11544; full-text theorem-label debt
explicit. Neighboring zero-error information leads (Blume-Kohout et al.
1006.1358, 0705.4282) are context only; no theorem/priority claim.
