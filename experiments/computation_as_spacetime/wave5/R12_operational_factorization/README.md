# R12 — Operational transition/mask families and minimal-profile factorization premium

Wave-5 exact lab (Computation as Spacetime). Stdlib only.

## Files

- `experiment.py` — operational semantics, exact two-component realization solver, exhaustive boxes, Round-34 witness replay; writes `results.json`.
- `independent_check.py` — from-scratch verifier (does not import `experiment.py`), 58 checks; exits 0 iff all pass.
- `results.json` — generated exact output.
- `tests/test_r12_operational_factorization.py` — pytest contract.

## Run (from repo root)

```bash
python3 experiments/computation_as_spacetime/wave5/R12_operational_factorization/experiment.py
python3 experiments/computation_as_spacetime/wave5/R12_operational_factorization/independent_check.py
python3 -m pytest experiments/computation_as_spacetime/wave5/R12_operational_factorization/tests -q
```

## Declared operational class

Two-component, all-shared-action deterministic specs `(R, A, masks, step, outputs, q0)`
in the Round-34 operational semantics: disabled actions stutter; local supports are
distinct, nonempty, output-constant subsets of `Q`; realization must satisfy support
containment, guard equation `mask_a(q)=ready(X_s,a)&ready(Y_t,a)`, functional
refinement, exact support projection and output correctness from `(q0,0,0)`.
Lossless means every reachable fiber `E_q` equals `A_q x B_q`. Profile is `(n0,n1)`;
peak premium is `min_lossless peak - min_unrestricted peak`.

## What is computed

1. **Singleton upper bound (T1).** Every residually reachable spec has a lossless
   realization at profile `(R,R)` via singleton supports `{q}` and local transitions
   `q -> step[q][a]`. Hence lossless min peak `<= R`, premium `<= R - 1`: at fixed `R`
   the operational premium is bounded.
2. **Zero-premium obstructions (T2, T3).** Injectivity of either component's residual
   output map forces singleton supports on that component; exact support projection
   then forces every fiber to be a box, so premium is 0. Constant outputs together with
   constant per-action mask value give a lossless `(1,1)` realization.
3. **Exhaustive box R=3, A=1.** All 8 masks, all stutter-respecting steps, all 9 pairs
   of two-class output partitions: 576 specs, 72 residually reachable; premium peak
   and total are 0 for all 72; every unrestricted minimal witness has raw join loss 0;
   conflict order `rho=2`; prime multiplicity all 1; box-nerve and support-cover `H^1=0`.
4. **Exhaustive box R=4 grid, A=1.** Outputs `(row,col)`, full mask, all `4^4=256`
   step functions: 24 residually reachable (orbit of 0 covers Q); premium 0, raw join
   loss 0, `rho=2`, prime multiplicity 1, `H^1=0`.
5. **Positive premium and separation (preserved Round-34 spec).** Replays the committed
   `(7,7)` spec and unrestricted `(3,3)` witness through this lab's own verifier:
   9 reachable pairs, raw join loss 1 (at residual 5), box-nerve `H^1=0`, support-cover
   `H^1=0`, conflict order `rho=3`, prime multiplicity all 1. The preserved Round-34
   classification gives unrestricted peak/total 3/6 versus lossless 6/9: peak and total
   premium both 3.

## Scope and honesty

- The exhaustive boxes are small and show **zero** operational premium there. Positive
  operational premium is documented only through the preserved Round-34 certified spec
  and its committed witnesses (replayed by our own verifier), not through a new
  unbounded family.
- Theorem T1 bounds the premium for fixed `R`; unbounded premium requires `R -> infinity`
  or leaving this operational semantics.
- No physical, geometric, dynamical or generativity claims are drawn.
