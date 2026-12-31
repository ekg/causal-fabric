# Lane E — Cumulative Organization (Team 1)

Exact finite prototype and matched-control study of operational cumulative
organization measures beyond counts: expanded reachable behaviour, reduced
construction cost, qualitatively new transformations, increased capacity, and
the boundaries between accumulation, replication, computation,
differentiation, bounded accumulation, consumption ablation and declarative
open-ended generativity.

Read `report.md` for results/nuances and `literature_evidence.md` for primary
source quotes and URLs.  Scope is a declared finite path/type/lift prototype;
no physical, quantum or gravitational lift is claimed.

## Files

- `model.py` — generator: finite path worlds, event rules, exact BFS, recovery,
  random-schedule exact rational propagation, finite-state bound.
- `observers.py` — observer abstractions (types, effect, adjacency, bundle,
  counts) and the four measure families.
- `controls.py` — Mealy computation control, dependency-rewire shuffle,
  placement/reflection controls, retention ablation, open-ended family,
  saturation, replication/differentiation signatures.
- `build_study.py` — assembles exact results, claims, signatures,
  counterexamples and literature anchors.
- `run_all.py` — writes `data/results.json`, `data/trajectories.json` and
  `manifest.json`.
- `verify_e_cumulative.py` — independent stdlib-only recomputation/verifier.
- `test_e_cumulative.py` — pytest contract/invariant tests.
- `data/` — exact results and representative trajectories.
- `manifest.json` — commands and SHA-256 hashes.

## Commands

```bash
python3 -m experiments.spontaneous_organization.lanes.e_cumulative.run_all
python3 -m pytest -q experiments/spontaneous_organization/lanes/e_cumulative/test_e_cumulative.py
python3 experiments/spontaneous_organization/lanes/e_cumulative/verify_e_cumulative.py
```

The program report is `notes/spontaneous_organization/programs/E_cumulative_team1.md`.
