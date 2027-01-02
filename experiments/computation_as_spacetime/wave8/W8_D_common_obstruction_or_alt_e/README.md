# W8-D — Common convex-realization functor / realization-polytope duality lab

Standard-library-only exact lab supporting
`notes/computation_as_spacetime/wave8/W8-D_common_obstruction_or_alt_e.md`.

All arithmetic is exact: `int`, `fractions.Fraction`, and pairs
`a + b*sqrt(2)` over `Q` (`Q(sqrt(2))`). No floating point, no randomness,
no clock, no network, and no third-party packages.

## Contents

- `experiment.py` — deterministic exact computations; writes `results.json`.
- `check.py` — independent recomputation through a separate code path
  (in particular OCB is recomputed with explicit 16x16 matrices and a
  partial trace rather than the Pauli-string dictionary path of
  `experiment.py`); compares against `results.json`; prints `CHECK OK`.
- `tests/test_w8_d.py` — 13 stdlib `unittest` checks.
- `results.json` — exact outputs.
- `README.md` — this file.

## What is checked

1. **CHSH same-support pair (support-blindness impossibility).**
   The exact quantum CHSH model on A0=Z, A1=X, B0=(Z+X)/sqrt2,
   B1=(Z-X)/sqrt2 and |Phi+> is built in `Q(sqrt2)` (including an exact
   2-qubit Pauli expectation check). Its 4 context tables are normalized,
   no-signalling-compatible, and strictly positive in all 16 entries
   (full support). The uniform model (1/4 on every pair) is also
   normalized, compatible, and full support; its pair marginals are
   realized by the global distribution p=1/16 over all 16 assignments.
   The CHSH functional is S=2*sqrt2 (quantum) and S=0 (uniform); over the
   16 deterministic assignments S takes values {-2,+2}, so max S=2 and
   the quantum model is strictly contextual with exact gap
   `2*sqrt2 - 2 > 0`. The two models have identical (full) support
   presheaves and opposite probabilistic contextuality status.
   The uniform point's realization-polytope fiber in `Delta(16)` has exact
   constraint rank 9 and dimension 7.
2. **Parity triangle (CTX support and stochastic layers).** 8 valuations,
   0 global sections, 6 forbidden events, support target empty; uniform
   stochastic model has `ell_PAR` value 3 versus maximum 2 on valuations
   (exact gap 1), so the stochastic realization fiber is empty.
3. **Mermin square (CTX support layer).** 512 valuations, 0 global
   sections, 24 forbidden events covering all valuations, `ell_M` values
   {-4,0,4} with max 4 versus face value 6 (gap 2).
4. **Two-atom realization polytopes and the W7-C defect identity.**
   For `X={0,1}`, `a=(0,1)` and targets `{0}`, `{1}`, `{1/2}`, `{2/3}`,
   `{3/2}`, `[1/2,1]`, `[1/3,2/3]`, the lab computes `P_R(C)` vertices,
   vertex supports (`tau`), `image(P_R(C))`, `image(Delta(X_C))`, the
   defect `a_bar(P_R(C)) \ a_bar(Delta(X_C))`, and the extreme-point
   exactness criterion. It verifies in particular that `[1/2,1]` has
   `tau=1`, contains an atom (1), yet is inexact with nonempty defect
   `[1/2,1)`, and that `{3/2}` is infeasible with separator `ell(t)=t`
   gap `1/2`.
5. **Face-target semiring saturation.** For the two-context support
   scenario XY (x=y), YZ (y=z), `X_C={000,111}` (size 2), so the Boolean
   face-target realization object `P_B(C)=D_B(X_C)` has `2^2-1=3`
   nonempty subsets and the real face-target realization object
   `P_R(C)=Delta(X_C)` has 2 vertices. Parity has `X_C=empty`, so both
   are empty.
6. **OCB / pinched-OCB exact witness.** `T1=Z^{A2}Z^{B1}` and
   `T2=Z^{A1}X^{B1}Z^{B2}` satisfy `T1^2=T2^2=I` and `T1T2+T2T1=0`;
   `W_OCB=(1/4)(I+(1/sqrt2)(T1+T2))` has `P_+=(I+(T1+T2)/sqrt2)/2`
   idempotent, `trace P_+=8`, `trace W_OCB=4`,
   `W_OCB^2=(1/2)W_OCB` (PSD certificate); `W_pinch` has eigenvalues
   `(1+-1/sqrt2)/4 > 0`, only identity and A<=B terms, trace 4.
   All 32 protocol outcome probabilities are normalized and nonnegative;
   `p_succ(W_OCB)=1/2+sqrt2/4=(2+sqrt2)/4 > 3/4`,
   `p_succ(W_pinch)=1/2+sqrt2/8=(4+sqrt2)/8 <= 3/4`, both proper-lab
   reductions equal `I^{A1A2}` and `I^{B1B2}`. The finite separator gap
   between `W_OCB` and the single declared definite-order process
   `W_pinch` is `sqrt2/8 > 0`. The claim that `W_OCB` is outside the
   convex hull of all causally separable processes uses the OCB causal
   inequality bound `<= 3/4` cited from OCB (arXiv:1105.4464v3 Eq. (2),
   Appendix .1) and is not reproved here.
7. **Functoriality check.** On the morphism
   `(X={0,1}, a=(0,1), C={1/2}) -> (X'={0,1,2}, a'=(0,1,2), C'=[0,1])`
   with `f(0)=0, f(1)=1, T=id`, the feasible point `(1/2,1/2)` pushes
   forward to `(1/2,1/2,0)` with the same `a'`-image `1/2` in the target.

## Run

From `/home/erikg/causal-fabric`:

```bash
python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/experiment.py
python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/check.py
python3 -m unittest experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/tests/test_w8_d.py -v
```

`experiment.py` writes `results.json` deterministically; SHA-256 is
`984c2ad0fca097626357679b9ea4198e62822dc27796d2babd33da86de1b1bcd`
(13,561 bytes). No prior files are modified; no commit; no staged files.
