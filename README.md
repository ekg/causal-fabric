# causal-fabric

Research program on the structure, cost, and operational use of multipartite dependence in finite spacetime regions treated as transducers.

## Quick reproduction

```bash
python3 seed.py
python3 -m pytest -q tests
```

The first command runs the auditable calibration fixture for Rules 90, 102, and 170 and the scaled output-shift checks for t = 1, 2, 4.

## Layout

- `BRIEF.md` — full research brief and constraints.
- `context.md` — canonical conventions, allowed operations, ownership, and handoff rules.
- `seed.py` — supplied calibration seed; do not silently alter it.
- `experiments/` — lane implementations and exact/numerical data generators.
- `proofs/` — checkable derivations and Lean files where appropriate.
- `tests/` — cross-lane tests and certificate checks.
- `data/` — compact generated data and manifests.
- `sources.md`, `sources/` — source audit and claim ledger pieces.
- `claims.tsv` — integrated claim ledger.
- `reports/` — round reports; final synthesis in `report.md`.

## Status labels

Every substantive claim must be labeled one of: proved, independently reproduced, numerically supported, conjectural, refuted. Estimates are never silently promoted to certificates.
