# W7-C — Realization Galois geometry exact lab

Standard-library-only exact lab supporting
`notes/computation_as_spacetime/wave7/W7-C_ctxt_cns_or_alt_e.md`.

All arithmetic is exact: `int`, `fractions.Fraction`, and pairs
`a + b*sqrt(2)` over `Q` (`Q(sqrt(2))`). No floating point, no third-party
packages.

## Contents

- `experiment.py` — deterministic exact computations; writes `results.json`.
- `check.py` — independent recomputation (separate code path) compared against
  `results.json`; prints `CHECK OK`.
- `tests/test_w7_c.py` — 16 stdlib `unittest` checks.
- `results.json` — exact outputs.

## What is checked

1. **Parity triangle (CTX face/support mode).** 8 valuations, 0 global
   sections, 6 forbidden events covering all 8 (violation counts 1..3);
   separators `ell_PAR` (max 2 on X vs 3 on face, gap 1) and `ell_cover`
   (max −1 vs 0, gap 1); 0 compatible deterministic families; the uniform
   compatible local-distribution family exists, so the stochastic
   comparison map `Delta(Gamma F) -> Gamma(Delta F)` is not surjective.
2. **Mermin square (CTX face mode).** 512 valuations, 0 global sections,
   24 forbidden events covering all 512 (violations 1..5); `ell_M` values
   on X `{-4,0,4}` with max 4, face value 6, gap 2.
3. **Two-atom fibre targets** `X={0,1}`, `a=(0,1)`: `K∩C`, `int(C)`,
   convexification gap, rank `tau`, and strict-separator existence for
   `{0}`, `{1}`, `{1/2}`, `{3/2}`, `[1/2,1]`, `[1/3,2/3]`.
4. **Square kernel-operator counterexample.** 16 vertex-induced fixed points;
   both diagonals are exact fixed points; their intersection is the centre
   singleton with `int = empty` (positive gap); the join is `K`; the diagonal
   is a fixed point but not a face of `K` (centre is interior to `K`).
5. **Collinear three-atom lattice.** `X={0,1/2,1}` has 7 fixed points and a
   non-distributivity witness `b ∧ (a ∨ c) = {1/2}` vs
   `(b ∧ a) ∨ (b ∧ c) = empty`.
6. **Convexification-rank sharpness.** Standard simplices `d=1,2,3`:
   `tau=k` for every `1 <= k <= d+1`.
7. **OCB / pinched-OCB exact witness in `Q(sqrt2)`.** `T1^2=T2^2=I`,
   `T1T2+T2T1=0`, exact PSD certificates for `W_OCB` and `W_pinch`, allowed
   OCB Hilbert–Schmidt terms, all 32 protocol probabilities normalized,
   `p_succ(W_OCB)=(2+sqrt2)/4 > 3/4`,
   `p_succ(W_pinch)=(4+sqrt2)/8 <= 3/4`, and identical proper-lab reductions
   `Tr_B W = I^{A1A2}` and `Tr_A W = I^{B1B2}` for both.
8. **Oriented-support shadow witness (W6-F realization-datum/Boolean-support lift).**
   Targets `{1/2}` and `{3/2}` on the same `X={0,1}`, `a=(0,1)` have the
   same oriented-support shadow, but `1/2` is realizable (weights `(1/2,1/2)`)
   with no strict separator while `3/2` is not realizable (`ell(x)=x`,
   `max_X ell = 1 < 3/2`). This is a feasibility statement for the W6-F
   realization-datum encoding of the Boolean/support lift (Theorem 5(1)); it is
   not a full process-matrix CNS no-go, and no transfer bridge to full
   process-matrix CNS is supplied.

## Run

From `/home/erikg/causal-fabric`:

```bash
python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/experiment.py
python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/check.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_C_realization_galois/tests/test_w7_c.py -v
```

No prior files are modified; no commit; no staged files.
