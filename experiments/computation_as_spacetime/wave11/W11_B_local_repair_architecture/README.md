# W11-B local repair architecture lab

Deterministic stdlib-only finite lab for Wave-11 lane W11-B. It supports the note
`notes/computation_as_spacetime/wave11/W11-B_local_repair_architecture.md`.

## Contents

- `w11b_lab.py` — exact integer producer: builds nine finite graphs, computes
  BFS distances, ball sizes, diameters, edge/vertex connectivity by exhaustive
  small cut enumeration, local copy repair horizons, all edge-fault/seed-erasure
  scans for the headline graphs, transversal numbers for two certificate
  families, a monotone-closure vs consuming-reachability counterexample, and
  Moore bounds. Writes `results.json`.
- `results.json` — deterministic output (no floats, randomness or timestamps).
- `tests/test_w11b.py` — independent `unittest` checker; does **not** import the
  producer. Eight tests reconstruct graphs and the load-bearing finite facts.

## Commands

From the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/w11b_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/tests/test_w11b.py -v
sha256sum experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/results.json
```

Observed in this pass:

- Producer: `wrote .../results.json`; `checks: 9 / 9`.
- Tests: `Ran 8 tests ... OK`.
- `results.json` SHA-256:
  `3e267c9d3763c8e54f8fbb406daeabe4d66b850ab434eb4b776adde3b4019d80`.

## What is checked

- Matched cubic, 3-connected pairs: cube `Q3` vs Wagner `W8` (`n=8`), pentagonal
  prism vs Petersen (`n=10`); degree, connectivity, diameter, radius-1/2 ball
  sizes and single-seed repair depth.
- Low diameter does not imply resilience (`K_{1,7}`); minimum degree does not
  imply resilience (two `K4`s joined by a bridge).
- Exact seed-component repair scans: single seed under up to three edge faults
  on path/cubic/star graphs; seed redundancy under erasures (`k=1,2` fail some
  two-erasure patterns, `k=3,4` pass all).
- Local one-step certificate family transversal numbers: `tau=2` robust to all
  single faults but not all pairs; `tau=3` robust to all pairs.
- Repair cones from a seed: cube sizes `1,4,7,8`; Wagner `1,4,8,8`; path
  `1,2,3,4,5` through depth 4.
- Worst diameter after one edge deletion: cube and Wagner both 3 (low-diameter
  advantage can vanish).
- General consumption boundary: `a -> b`, `a -> c`, `b+c -> d` from one `a` has
  monotone closure containing `d` but no consuming history reaching `d`.
- Moore values `M(Delta,r)` for `Delta=2,3,4`, `r=1,2,3`.

## What is not checked

- No general graph algorithm claim: connectivity is brute-forced on these small
  named graphs.
- Copy repair is single-type; multi-type layers are not jointly simulated.
- No arbitrary asynchronous consumptive dynamics or fair-schedule simulation.
- No asymptotic expander family and no physical/dimension claim.
