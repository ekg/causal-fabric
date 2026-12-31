# Stage 4 Evidence Record

Orientation `orientation.md`; baseline Stage-3 approved commit `00d2d417`;
frozen Stage-1-3 files preserved; Stage-1 manifest living-doc hashes only.

## Artifacts
`experiments/necessary_fabric/stage1/stage2/stage3/stage4/{stochastic_pomdp.py,infinite_site_uniformity.py,fabric_response_law.py,NecessaryFabricStage4.lean,run_all.py,verifier.py,visualize.py,check_stage4.py,test_stage4_contract.py,data/raw.json,data/results.json,manifest.json}`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/{orientation.md,report.md,STATUS.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,theorem_map.tsv,discoveries.md,visualizations/*.svg,visualizations/metadata.json}`.

## Commands / measurements
- `run_all.py` -> raw/results.
- `verifier.py` -> PASS; independent POMDP rational belief-DP, line repair rows,
  exhaustive directed graph BFS n<=4, results/hash; 22 tamper probes/4 categories.
- Lean `NecessaryFabricStage4.lean` compile rc0; #print axioms
  `[propext, Classical.choice, Quot.sound]` for both bounded counter theorems;
  no forbidden tokens.
- `pytest -q .../test_stage4_contract.py` -> 4 passed.
- `visualize.py --check --json` -> 3 accessible SVGs + metadata.
- `check_stage4.py --json` -> PASS root and `/tmp`; Stage-1/2/3 checkers PASS.

## Key exact values
- POMDP horizon H0..4 values deterministic 1/2,1/2,1,1,1; noisy p1/4
  1/2,1/2,3/4,3/4,27/32; p1/2 all1/2; pre-memory H2/3/4 1 vs no-memory
  3/4,3/4,27/32.
- Infinite line repair n=2..12 min events 1..11 (n-1).
- Fabric law exhaustive graph counts n2=4,n3=64,n4=4096; ecc<=2 source cases
  8292; checks 24772; violations0; max delta1; counterexamples ring6 6,
  ring8 12, path6 4.
