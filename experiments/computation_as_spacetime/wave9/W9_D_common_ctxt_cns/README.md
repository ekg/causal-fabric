# W9-D — Common convex-presheaf comparison / CNS diamond exact lab

Standard-library-only exact lab supporting
`notes/computation_as_spacetime/wave9/W9-D_common_ctxt_cns_or_alt_e.md`.

All arithmetic is exact: `int`, `fractions.Fraction`, and pairs
`a + b*sqrt(2)` over `Q`. No floating point, no randomness, no clock,
no network, and no third-party packages.

## Contents

- `experiment.py` — deterministic exact computations; writes `results.json`.
- `check.py` — independent checker through a separate code path: explicit
  16x16 matrices over `Q(sqrt(2))` for the OCB process block (Pauli
  relations, PSD by exact symmetric LDL, protocol functional, partial
  traces, Hilbert-Schmidt coefficients), and independent enumeration for
  the CTX parity/4-cycle/tree/support/Mermin checks. Compares against
  `results.json`; prints `CHECK OK`.
- `tests/test_w9_d.py` — 18 stdlib `unittest` checks.
- `results.json` — exact outputs (25,043 bytes; SHA-256
  `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d`).
- `README.md` — this file.

## What is checked

1. **CNS two-parameter family** `W(a,b) = (1/4)[I + a T1 + b T2]` with
   `T1 = Z^{A2} Z^{B1}` and `T2 = Z^{A1} X^{B1} Z^{B2}` (OCB Eq. (7)
   terms; `W_OCB = W(1/sqrt2, 1/sqrt2)`, `W_pinch = W(1/sqrt2, 0)`).
   - Exact monomial relations `T1^2 = T2^2 = I`, `T1 T2 = - T2 T1`
     (phase powers 1 and 3, common key `ZZYZ`); hence
     `(a T1 + b T2)^2 = (a^2 + b^2) I`, checked by polynomial
     multiplication on five rational pairs and by explicit 16x16 matrices
     in `check.py`.
   - Validity `a^2 + b^2 <= 1`; one-way `A<=B` cone iff `b = 0` and valid;
     one-way `B<=A` cone iff `a = 0` and valid; causal separability
     (OCB Eq. (6)) iff the diamond `|a| + |b| <= 1`.  Checked on a
     twelve-point rational grid (including valid points outside the
     diamond such as `(3/5,3/5)` and `(2/3,2/3)`, diamond-boundary points
     such as `(1/2,1/2)`, and invalid points such as `(3/4,3/4)`), and by
     exact LDL PSD tests in `check.py`.
   - OCB/GYNI protocol (OCB Appendix .5, `rho = I/2` on `B2`): all 32
     outcome probabilities are normalized and nonnegative for the six
     named processes; `p_succ(W(a,b)) = 1/2 + (a+b)/4` verified on eight
     rational points via the full 32-probability computation.  Exact
     values: `W_mix = W(0,0)` gives `1/2`; `W_oneA = W(1,0)` and
     `W_oneB = W(0,1)` give `3/4`; `W_sep = W(1/2,1/2)` gives `3/4`;
     `W_pinch = W(1/sqrt2,0)` gives `(4+sqrt2)/8 <= 3/4`; `W_OCB` gives
     `(2+sqrt2)/4 > 3/4`.
2. **Same-support pair.** `W_sep = W(1/2,1/2)` and
   `W_OCB = W(1/sqrt2,1/sqrt2)` are both valid, both have Hilbert-Schmidt
   support exactly `{I, T1, T2}` (identity coefficient `1/4`; T1, T2
   coefficients `1/8,1/8` resp. `sqrt2/8,sqrt2/8`; OCB forbidden terms
   empty), and both have proper-lab reductions `I^{A1A2}` and `I^{B1B2}`.
   Yet `W_sep` is causally separable with the explicit decomposition
   `W_sep = (1/2) W(1,0) + (1/2) W(0,1)` into valid one-way processes,
   while `W_OCB` is causally nonseparable (diamond `sqrt2 > 1`, and
   `p_succ > 3/4`).  `check.py` verifies the support equality via
   orthogonal Hilbert-Schmidt coefficients in explicit 16x16 matrices.
3. **Equal-reduction segment** `W_t = (1-t) W_pinch + t W_OCB =
   W(1/sqrt2, t/sqrt2)`: constant proper reductions and (for `t > 0`)
   constant support; causal separability flips exactly at
   `t* = sqrt2 - 1` (`Q2(-1,1)`), with `p_succ(W_{t*}) = 3/4` exactly.
   Sampled at `t = 0, 2/5, t*, 1/2, 1`.
4. **CTX gluing / acyclicity.**
   - Parity triangle (3-cycle `XY: x=y`, `YZ: y=z`, `XZ: x!=z`): 8
     assignments, 0 global sections; uniform allowed local distributions
     are pairwise compatible; `Pr(x=y)+Pr(y=z)+Pr(x!=z)` is `3` on the
     model and has maximum `2` over global atoms (gap 1).
   - 4-cycle parity (equality on three edges, inequality on the closing
     edge): 16 assignments, 0 global sections; four-term indicator has
     value 4 on the model and maximum 3 over atoms (gap 1).
   - Tree gluing formula `p(x,y,z) = d_XY(x,y) d_YZ(y,z) / d_Y(y)` on a
     two-context path, for a positive-marginal case and a zero-mass
     separator case; exact marginal checks.
   - Support-level contrast on a tree: W6-F/W8-D face-target supports
     forcing `y = 0` and `y = 1` have 0 global sections; the overlap
     projections differ (`{0}` vs `{1}`), so this is not a pairwise-
     consistent `B`-relation family.
   - Pairwise-consistent `B`-relation parity on the 3-cycle: projections
     all `{0,1}`, 0 global sections.
   - Mermin square: 512 assignments, 0 global sections.
5. **T14 independence status table**: the four witness profiles
   `(CTX, CNS) = (True,False), (False,True), (False,False), (True,True)`
   remain distinct; the tensor witness is inherited from T14 Theorem 3(4)
   and not recomputed here.

## Run

From `/home/erikg/causal-fabric`:

```bash
python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/experiment.py
python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/check.py
python3 -m unittest experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/tests/test_w9_d.py -v
```

`experiment.py` writes `results.json` deterministically; two runs produce
the same SHA-256 `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d`.
`check.py` prints `CHECK OK`.  All 18 unittests pass.

## Scope caveats

- The OCB process class is the declared finite-dimensional two-lab quantum
  process class with two-dimensional local input/output spaces and the
  supplied local Pauli bases.  Hilbert-Schmidt support is basis-relative.
- The causal-inequality bound `<= 3/4` for all causally separable processes
  (OCB Eq. (2), Appendix .1) is cited from the primary source, not
  reproved; the diamond criterion itself is proved from the OCB allowed-
  term characterization (Appendix .3) and Eq. (6).
- Acyclicity/gluing is the Atserias-Kolaitis / Vorob'ev local-to-global
  theorem for positive semirings; the lab checks only the tree formula and
  concrete cycle witnesses.  No novelty is claimed for that criterion.
- Support-level contextuality in the W6-F/W8-D face-target sense need not
  be pairwise consistent, so the cycle requirement is a stochastic
  (pairwise-compatible-model) statement, not a support statement.
