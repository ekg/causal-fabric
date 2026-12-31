# Stage 3 Evidence Record

Orientation: `orientation.md`; baseline Stage-2 approved commit `146a5b7c`;
frozen Stage-1/Stage-2 files preserved; Stage-1 manifest living-doc hashes only.

## Artifacts
`experiments/necessary_fabric/stage1/stage2/stage3/{adaptive_policy_synthesis.py,stochastic_local.py,infinite_boundary.py,fabric_families.py,NecessaryFabricStage3.lean,run_all.py,verifier.py,visualize.py,check_stage3.py,test_stage3_contract.py,data/raw.json,data/results.json,manifest.json}`
and `notes/necessary_fabric/stage1/stage2/stage3/{orientation.md,report.md,STATUS.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,theorem_map.tsv,discoveries.md,visualizations/*.svg,visualizations/metadata.json}`.

## Commands / measurements
- `python3 .../stage3/run_all.py` -> raw/results.
- `python3 .../stage3/verifier.py` -> PASS; independent belief recompute,
  stochastic rational recompute, bounded-counter recompute, fabric BFS,
  interface formula checks, results/hash; 32 tamper probes across 6 categories,
  0 failures.
- `cd proofs/lean_mathlib && lake env lean .../NecessaryFabricStage3.lean` ->
  rc0; `#print axioms NecessaryFabric.Stage3.history_policy_collapsed_prefix_cannot_restore_distinguishable` -> no axioms; forbidden tokens absent.
- `pytest -q .../test_stage3_contract.py` -> 5 passed.
- `python3 .../visualize.py --check --json` -> ok true, 3 accessible SVGs + metadata.
- `python3 .../check_stage3.py --json` -> PASS from repo root and `/tmp`
  (manifest, preservation, verifier, Lean, pytest, visualizations, Stage-1 and
  Stage-2 checkers PASS).
- Exact numbers in report/STATUS/dispositions match `raw.json`; bounded counter
  B=1..8 pairs equal up to B, min separating B+1; interface 3n sizes 12..30;
  fabric deltas ring6 6/path4/grid2/star hub0 leaf1/complete0.
