# W7-B — Realization-fiber non-forcing lab

**Wave 7, Computation as Spacetime.** Self-contained, deterministic, stdlib-only
finite laboratory supporting the companion note
`notes/computation_as_spacetime/wave7/W7-B_realization_fibers_nonforcing.md`.

## What this lab checks

All claims below are exact finite computations on small graphs/posets; no
asymptotic statement is inferred from finite windows.

1. **Fiber-decomposition toy.** A 5-realization observation/G toy and all
   `2^5 - 1` nonempty behavior subsets, verifying:
   - forced implies `Obs`-recoverable on the fiber;
   - for `Obs`-defined behaviors, forced iff `Obs`-recoverable **and** the
     induced value is constant on the observational profile;
   - an explicit recoverable-but-not-forced behavior.
2. **Regular-graph universal-cover degeneracy.** Depth-3 rooted views with
   uniform initial state are equal across regular graphs of the same degree:
   `C3/C6`, `K4/Q3`, `K3,3/prism` (matched `N=6`), `Q3/Mobius8` (matched
   `N=8`), while `N`, diameter, girth, cycle rank, or bipartiteness vary.
3. **Covering transfer.** Exact covering maps `C6 -> C3` and `Q3 -> K4`;
   fibrewise view equality at depths 1–3 with a non-uniform lifted colouring;
   exact rule trajectories equal for parity and majority; covering invariants
   `N`, `beta1`, diameter, girth, and ball volumes (radius 1 equal; radius 2
   splits for `C3/C6` and `K4/Q3`).
4. **Hardened repair/accumulation transfer (`f=1`, `K3` blocks, rule `h`).**
   Block blow-ups of four matched `n=4` base carriers (`P4`, `C4`, `K4`,
   `star4`): template/degree/connector/distance checks; pristine return under
   **every** adaptive campaign of length 3 over all per-epoch deletion sets
   `|D| <= 1` (`40,476` update transitions); attacked-layer majority decoding;
   exact finite diameter/separator differences (`D = 13, 9, 7, 9`;
   separators `1, 2, 3, 1`).
5. **Hardened one-step closure (`f=2`, `K4` blocks, rule `h`).** Exhaustive
   deletion subsets `|D| <= 2` on `P3` and `C3` blow-ups (`137`, `172`
   actions; `0` bad transitions).
6. **Supplied-metric dressing.** Same carrier `P6`, two admissible A4 metrics
   (path shortest path vs. equilateral unit metric): direct steps length `<=1`
   in both, `(M, lambda_int) = (3, 3)` vs. `(6, 6)`.
7. **Order dimension forcing / boundary.** `S_n` for `n = 2,3,4`: exhaustive
   linear extensions (`6, 48, 720`), every extension reverses at most one
   diagonal pair, corrected explicit `n`-order realizer, and the complete
   height-2 central-coordinator poset of dimension 2. Also records that the
   naive "`b_i` first" order is not a linear extension.
8. **Intrinsic graph-metric ball/doubling inequality.** Exact discrete
   doubling constants and ball-volume/cone checks for 12 small graphs
   (`C3,C6,C16,P6,K4,Q3,K3,3,prism,Mobius8,torus C4xC4,binary trees 7/15`).

## Files

- `w7b_realization_fibers.py` — deterministic producer; regenerates `results.json`.
- `tests/test_w7b_realization_fibers.py` — independent `unittest` checker
  (does not import the producer); rebuilds graphs, covers, views, repair
  campaigns, doubling constants, and order-dimension enumerations.
- `results.json` — exact finite evidence.

## Reproduce

```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/tests/test_w7b_realization_fibers.py -v
```

Determinism: rerunning the producer gives the same `results.json` SHA-256.

## Scope and residual risks

- Finite windows only: `n=4` base blocks (`f=1`), `n=3` (`f=2`); no
  asymptotic diameter/separator/doubling claim is drawn from them.
- Exact discrete doubling is a finite radius convention, not the asymptotic
  doubling dimension.
- The `K_{f+2}` block template is supplied by the interface; the repair task
  does not apply to arbitrary bounded-degree graphs.
- The order-dimension check corrects an explicit upper-bound construction
  artefact noted in the companion note; the lower-bound argument is unchanged.
- No physical, curvature, quantum-gravity, or novelty claim.
