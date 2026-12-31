# Autonomous Organization Evidence Record

Committed revised agenda: `AUTONOMOUS_ORGANIZATION_AGENDA.md` (acknowledges
operator directive; preserves all previous necessary-fabric/geometry results).

## Artifacts
- `experiments/autonomous_organization/autonomy_core.py`, `autonomy_worlds.py`,
  `AutonomousOrganization.lean`, `run_all.py`, `verifier.py`, `visualize.py`,
  `check_autonomy.py`, `test_autonomy_contract.py`, `data/raw.json`,
  `data/results.json`, `manifest.json`.
- `notes/autonomous_organization/{orientation.md,claims.tsv,theorem_map.tsv,dispositions.md,evidence_record.md,report.md,STATUS.md,ASSUMPTIONS.md,discoveries.md,visualizations/*.svg,visualizations/metadata.json}`.

## Commands / exact measurements
- `python3 experiments/autonomous_organization/run_all.py` -> raw/results.
- `python3 .../verifier.py` -> PASS; independent BFS recomputes topology
  intact/prevented/removed/matched-budget/first-role/recovery, rule variants,
  representation, scale; 30 tamper probes across 5 categories.
- `python3 .../visualize.py --check --json` -> 3 accessible SVGs + metadata.
- `cd proofs/lean_mathlib && lake env lean .../AutonomousOrganization.lean` ->
  rc0; `#print axioms` first_writer_necessity [propext, Quot.sound];
  autonomous_accumulation_lower_bound [propext, Classical.choice, Quot.sound];
  no forbidden tokens.
- `pytest -q .../test_autonomy_contract.py` -> 3 passed.
- `python3 .../check_autonomy.py --json` -> PASS from repo root and `/tmp`.

## Key exact numbers
- Path/cycle/star/grid: intact goal cost5; prevented unreachable; removed total7;
  removed at matched budget5 goal false; first role intact2/prevented unreachable/
  removed total4; recovery max1; growth trace 0..5.
- Rule variants: threshold1 prevented goal5; threshold3 path unreachable; grid
  threshold3 goal5; no-grow goal unreachable maxScaffold1; scaffold_only goal6;
  direct_raw first role1 without scaffold.
- Scale: 189 schedules n=6,8,10,12 all optimal k+r; exact n6 BFS all match.
- Representation: canonical and symbolic min5 same witness.
