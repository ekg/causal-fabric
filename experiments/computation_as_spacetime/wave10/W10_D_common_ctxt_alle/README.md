# W10-D lab — presheaf-level realization adjunction, target-family duality, and affine-solvability no-go for CTX/CNS

Stdlib-only deterministic exact lab supporting `notes/computation_as_spacetime/wave10/W10-D_common_ctxt_cns_or_alt_e.md`. All arithmetic is exact `int` / `Fraction` / `Q(sqrt 2)` pairs; no floats appear in `results.json`.

## Files

- `experiment.py` — writes `results.json`.
- `check.py` — independent exact recomputation; prints `CHECK OK`.
- `tests/test_w10_d.py` — unittest smoke/regression tests.
- `results.json` — deterministic exact output (no floats).

## Commands (from lab directory)

```bash
python3 experiment.py
python3 check.py
python3 -m unittest tests/test_w10_d.py -v
```

## What is checked

1. **CHSH stochastic CTX comparison datum.**
   - Marginal map `A: R^16 -> R^16` has exact rank `9`; affine hull of the 16 deterministic local tables has dimension `8`; all comparison systems `A p = q` have affine solution dimension `7`.
   - Uniform model `M_u` (all `1/4`) is feasible via `p = 1/16`, has full support, and has no Dirac (deterministic) global realizer.
   - Quantum CHSH model `M_q` (entries `(1 +- 1/sqrt2)/4`), with all entries strictly positive, lies in the affine hull and is linearly consistent with the same rank/dimension, but is infeasible by the exact CHSH functional (`S = 2 sqrt2 > 2 = max_det`).
   - Hence the feasible/infeasible pair has identical affine-solvability data and identical full support; the presheaf-level convexification defect for the feasible uniform target is nonempty.
2. **CNS two-lab process datum (declared 3-point definite-order subset).**
   - `W_sep = (1/2) W(1,0) + (1/2) W(0,1)` (nonnegative weights, feasible).
   - `W_OCB = (1 - sqrt2) W(0,0) + (1/sqrt2) W(1,0) + (1/sqrt2) W(0,1)` (signed affine decomposition with weights summing to 1; unique barycentric coordinates have a negative component).
   - `W_OCB` violates the exact diamond criterion `|a|+|b| <= 1` (`sqrt2 > 1`) and has `p_succ = 1/2 + sqrt2/4 > 3/4`.
   - Both have identical support `{I, T1, T2}`; both have identical affine-solvability data (linear map rank `3`, unique solution, dimension `0`) while positivity separates feasible from infeasible.
3. **Parity face target.** 0/8 global sections; compatible local uniform model supported in the allowed local supports; exact separator gap `1` (`3` on the model vs `2` on all deterministic assignments).
4. **Mermin square.** 0/512 global sections; each context has 4 of 8 allowed sections.
5. **T14 independence.** Four distinct `(CTX, CNS)` profiles `(T,F), (F,T), (F,F), (T,T)`.

No prior file is modified; no commit; no staged files. No physical/quantum-gravity/curvature/agency/selection/novelty claim is made. ALT-E remains absent.
