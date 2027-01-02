# W11-D derived geometry lab

Deterministic stdlib-only lab/checker accompanying
`notes/computation_as_spacetime/wave11/W11-D_derived_geometry.md`.

## Files
- `w11d_derived_geometry.py` — producer; exact integer arithmetic; writes `results.json`.
- `tests/test_w11d_derived_geometry.py` — independent `unittest` checker; does not import the producer; rebuilds carriers/balls/flows/OR-flooding/repair checks.
- `results.json` — exact finite evidence (producer `checks: 17/17`).
- `README.md` — this file.

## Run (from repository root)
```bash
python3 experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/w11d_derived_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/tests/test_w11d_derived_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/results.json
```

## What is computed
- Exact carrier invariants, ball profiles, girths, cycle ranks, min-cut values,
  exact local repair horizons `R_rep(e) = floor((ell_e-1)/2)` and their verification
  against the direct ball-connectivity definition.
- OR-flooding local rule intervention/response cones verified equal to graph balls;
  coordination radius for the OR-of-all-inputs task verified equal to graph radius.
- Degenerate reset/identity rules give identical response signatures on non-isomorphic
  carriers (`P4`, `K4`, `C4`): rule-faithfulness is load-bearing.
- Operational cut distance `lambda(a,S)` via unit-capacity max flow; explicit
  triangle-inequality failure on `K4 + leaf`.
- `C4 -> C8` 2-subdivision: step/cone/repair/coordination values scale while
  `beta_1 = 1` and fixed-terminal cut `lambda(0,2) = 2` remain unchanged.
- Matched `(N=16, Delta=4)` pairs: `torus4x4` vs `circ16(1,4)` (`D=4` vs `3`);
  `torus4x4` vs `circ16(1,5)` identical full anonymous ball profile and coarse
  invariants but different standard unoriented 4-cycle counts (`24` vs `32`;
  `tr(A^4) = 2E + 2*sum_v d_v(d_v-1) + 8*C4 = 640` vs `704`).
- Explicit isomorphism `Q4 ~= C4 x C4 = torus4x4` (Gray-code map).
- Finite Margulis-Gabber-Galil simple-graph vs torus growth table for `N=16..256`.
- Girth-doubling finite check on Petersen/Heawood/MK16/Desargues20.

## Scope
All computations are finite and exact (`int`, bounded carriers). They instantiate,
and do not replace, the analytic statements in the note; no asymptotic, physical,
curvature, metric, dimension, quantum-gravity, agency or selection claim is made.
