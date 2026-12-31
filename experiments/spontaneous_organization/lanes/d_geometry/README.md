# Lane D — Emergent Geometry Team 1

Unblinded single-worker lane (provisional).  Governed by `DIRECTION.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md` and
`notes/spontaneous_organization/orientation.md`; follows the shared
`notes/spontaneous_organization/protocol.md` with declared deviations in
`manifest.json`.

Question: what operational geometry (locality, connectivity, redundancy,
stable boundaries, causal horizons, transport/cut capacity, internal/external
separation) can be inferred from matched-budget self-maintenance behaviour and
interventions, without using external labels or equating diameter with
dimension?

Main result: matched-budget formation, prevention, removal and single/double/
environment-ablated repair are **topology-invariant** across 13 finite n=6/8
worlds (path, cycle, grid, star, complete, K3,3, cube, Wagner), so
self-maintenance success does not infer geometry.  Operational profiles
(ball/horizon growth, exact isoperimetry, cut capacity, goal-state
multiplicity, producer redundancy) separate many worlds, but with explicit
non-identifiability boundaries: cube_Q4 ≅ torus4x4 (external 2D/4D labels
unrecoverable), star boundary 1 with cut 1, complete boundary `n-m`,
low-diameter worlds saturating, scalar k=1..3 growth fits misleading, and a
finite-size n=16 reversal where expander edge boundary (6) lies below torus/Q4
(8).  Negative worlds: single raw inert despite connected potential adjacency,
triple-scaffold extinction, rule-degree threshold boundary, Q4/torus
representation equivalence.

Run:
```
python3 run_study.py          # data/results.json (~28 s)
python3 verify_study.py       # 13 checks, 8/8 tamper probes
python3 -m pytest -q test_dgeom_contract.py
python3 visualize_profiles.py && python3 visualize_profiles.py --check
```
Files: `prereg.json`, `prereg_amendment_01.json`, `dgeom_core.py`,
`dgeom_worlds.py`, `dgeom_metrics.py`, `run_study.py`, `verify_study.py`,
`test_dgeom_contract.py`, `visualize_profiles.py`, `data/`, `visualizations/`,
`sources.md`, `FINDINGS.md`, `claims.tsv`, `dispositions.md`,
`evidence_record.md`, `manifest.json`.
