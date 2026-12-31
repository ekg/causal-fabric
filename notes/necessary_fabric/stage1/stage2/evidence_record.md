# Stage 2 Evidence Record

Orientation: `orientation.md`; dispositions: `dispositions.md`; baseline Stage-1
approved commit `c11477cd`; prior Stage 1–6 necessary-causal-geometry artifacts
preserved.

## Artifacts
- Code: `experiments/necessary_fabric/stage1/stage2/{policy_classes.py,fabric_scaling.py,NecessaryFabricStage2.lean,run_all.py,verifier.py,visualize.py,check_stage2.py,test_stage2_contract.py}`.
- Data: `data/raw.json`, `data/results.json`.
- Notes: `notes/necessary_fabric/stage1/stage2/{orientation.md,report.md,STATUS.md,ASSUMPTIONS.md,dispositions.md,evidence_record.md,claims.tsv,theorem_map.tsv,discoveries.md,visualizations/*.svg,visualizations/metadata.json}`.
- Live docs updated: `NECESSARY_FABRIC_PROGRAM.md`, `manuscript_necessary_fabric.md`; Stage-1 manifest living-doc hashes refreshed only.

## Commands / measurements
- `python3 experiments/necessary_fabric/stage1/stage2/run_all.py` -> `data/raw.json` + `results.json`.
- `python3 experiments/necessary_fabric/stage1/stage2/verifier.py` -> PASS; checks policy classes independent product BFS, ring/star formulas + independent bitmask BFS, interface ladder product BFS, asymptotic scope, results consistency; 30 tamper probes across 6 categories, 0 failures.
- `cd proofs/lean_mathlib && lake env lean .../NecessaryFabricStage2.lean` -> rc0; `#print axioms`: `state_feedback_policy_retains_distinction` and `observer_policy_retains_distinction` no axioms; no sorry/admit/native_decide/unsafe/custom axiom.
- `pytest -q experiments/necessary_fabric/stage1/stage2/test_stage2_contract.py` -> 4 passed.
- `python3 .../visualize.py --check --json` -> ok true; 3 accessible SVGs (`policy_classes.svg`, `fabric_scaling.svg`, `interface_ladder.svg`) + metadata matching raw.
- `python3 .../check_stage2.py --json` -> PASS from repo root and `/tmp` (manifest, preservation, verifier, Lean, pytest, visualizations, Stage-1 checker PASS).
- Stage-1 checker PASS after refreshing only living-doc hashes in Stage-1 manifest; all frozen Stage-1 files byte-identical.

## Key exact measurements
- Policy classes: common_repair all six classes true; noncollapsing common false/state-feedback true/full true/site0 true/coarse false/hidden true; collapsing common/state-feedback/full/site0/coarse all false/hidden true.
- Scaling: ring n=8 base source sum 28 -> shortcut 16 (delta12), all-pairs 224->194 (delta30), pair0->4 4->1; n=64 source sum 2016->1024 (delta992), pair0->32 32->1; star hub delta0, leaf1 delta1 all n; diameter2.
- Interface ladder n=8: restricted equivalent true relation24; full false relation4 witness `["short_forward"]`; flag false relation1 witness `[]`; min separating actions restricted none/full1/flag0. Same pattern n=4 (relation12 etc), n=6 (relation18 etc).
- Asymptotic scope: all-n resource bound from Stage-1 Lean quantifies all n/Q; parametric finite families formulas exact; infinite-state theory explicitly open/scoped.
