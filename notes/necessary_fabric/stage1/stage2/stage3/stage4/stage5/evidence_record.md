# Stage 5 Evidence Record

Orientation `orientation.md`; baseline Stage-4 approved commit `4b8d1a6e`;
frozen Stage-1-4 files preserved; Stage-1 manifest living-doc hashes only.

## Artifacts
`experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/{infinite_horizon_pomdp.py,shortcut_response_formula.py,infinite_site_limit.py,run_all.py,verifier.py,visualize.py,check_stage5.py,test_stage5_contract.py,data/raw.json,data/results.json,manifest.json}`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/{orientation.md,report.md,STATUS.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,theorem_map.tsv,discoveries.md,visualizations/*.svg,visualizations/metadata.json}`.

## Commands / measurements
- `run_all.py` -> raw/results.
- `verifier.py` -> PASS; independent exact binomial recompute, exhaustive
  directed graph BFS formula checks, symbolic infinite site rows, results/hash;
  26 tamper probes across 4 categories.
- `pytest -q .../test_stage5_contract.py` -> 4 passed.
- `visualize.py --check --json` -> 3 accessible SVGs + metadata.
- `check_stage5.py --json` -> PASS root and `/tmp`; Stage-1/2/3/4 checkers PASS.

## Key exact values
- Plateau 3/4,3/4,27/32; majority p1/4 odd values listed in claims/raw; infinite
  horizon supremum p1/4=1,p1/2=1/2,p3/4=1,p0=1.
- Shortcut formula exhaustive checks 49544 source-target, 197776 vertex, 0
  violations, max delta2 n<=4; structured ring6=6, ring8=12, path6=4, star6=1.
- Infinite line n=1..14 cost n-1; symbolic infinite path properties.
