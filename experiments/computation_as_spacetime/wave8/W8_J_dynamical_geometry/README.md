# W8-J — Dynamical geometry finite lab

**Wave 8, Computation as Spacetime.** Deterministic, stdlib-only finite
laboratory supporting the companion note
`notes/computation_as_spacetime/wave8/W8-J_dynamical_geometry.md`.

## What this lab checks

All claims are exact finite computations; no asymptotic or physical claim is
inferred from finite windows. No physical curvature/dimension claim is made.

1. **Matched carrier response panel (`N=16`).** Nine carriers (`P16`, `C16`,
   `torus4x4`, `Q4`, `heap_tree16`, `star16`, `K16`, `K8,8`, `circ16(1,4)`):
   exact diameter, diametral pair, most-vital vertex along a chosen shortest
   path, distance/diameter after deletion and after adding a two-port relay
   vertex, ball profile at the first endpoint, half-scale cover value, and
   exact repair restoration of edges/distance/diameter.
2. **Family formulas.** Exact `P_n`, `C_n`, `K_n`, `star_n` deletion and relay
   responses for `n=4,5,6,7,8,9,10,12,16`, including the matched-`N,\Delta`
   contrast `K_n` vs `star_n` (delete response `0` vs disconnection).
3. **Order geometry.** Exact linear-extension counts and Dushnik–Miller
   dimension certificates for `chain4` (dim 1), `fence4` (dim 2), `A_6`
   (dim 2), `S_3` (dim 3; no pair realizer, explicit 3 realizer), `C_3`
   (dim 2; explicit pair realizer), and `chain3 + isolated` (dim 2); the
   non-monotone relation-addition sequence `A_6 -> S_3 -> C_3` has dimension
   sequence `2 -> 3 -> 2`; `chain4` and `fence4` have the same undirected
   Hasse graph `P_4`.
4. **Accessibility, cost and duration.** Redundant causal link leaves
   reachability equal but changes `d_c` `2 -> 1` with `T_op` unchanged;
   subdivision keeps named-event order but changes `d_c` `1 -> 2`; the
   non-graded interval has `d_c=2`, `T_op=3`, and a shortcut changes only
   `d_c`; reachability monotonicity under link addition/deletion.
5. **External vs internal observation.** On `P_8` with observer at `0` and
   horizon `R=2`, a far chord `(4,7)` leaves the rooted depth-2 view and
   `B_2(0)` identical while external `d(0,7)` changes `7 -> 5` and diameter
   `7 -> 6`; an in-cone chord `(0,2)` changes the view.
6. **Fixed / adapting / inferred separations.** Fixed unweighted `K_3` with
   edge-weight activity change (`2 -> 1` weighted distance); `P_6` plus relay
   (`N 6 -> 7`, `d(0,5) 5 -> 2`, diameter `5 -> 3`); same Hasse carrier but
   different order dimension; same order but different operational cost.
7. **Repair vs history.** Pristine (1-event) and damaged/repaired (3-event
   chain) histories have equal final state but different history posets
   (event counts `[1,3]`, heights `[1,3]`, comparables `[0,3]`).
8. **Doubling / low-diameter contrast.** Exact half-scale and integer-scale
   cover numbers for `P6,C6,K6,star6,Q3,torus2x4`: e.g. `K6` half-scale 6 vs
   integer-scale 1; `P6` 3 vs 2. Subdivision scaling: `P6` endpoint distances
   `5,10,15` for `k=1,2,3`.

## Files

- `w8j_lab.py` — deterministic producer; regenerates `results.json`.
- `tests/test_w8j_lab.py` — independent `unittest` checker (does not import
  the producer); rebuilds graphs, BFS distances, views, posets and
  linear-extension certificates; checks determinism and static import hygiene.
- `results.json` — exact finite evidence.

## Reproduce

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/w8j_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/tests -p 'test_*.py' -v
```

Recorded: producer `25/25` checks pass; independent suite `11` tests pass;
`results.json` SHA-256
`aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`;
two `PYTHONHASHSEED` runs byte-identical.

## Scope and residual risks

- Finite windows only (`N=16` carrier panel; posets of size `<= 6`); asymptotic
  claims are limited to elementary path/cycle/complete/star formulas in the
  companion note and are proved there, not inferred from the finite table.
- The "internal observer" is a canonical rooted view/causal cone, not a
  learning agent; no inference optimality is claimed.
- Repair/history is an abstract trace; no local-rule repeated-fault simulation.
- No physical curvature, dimension, quantum-gravity, or novelty claim.
