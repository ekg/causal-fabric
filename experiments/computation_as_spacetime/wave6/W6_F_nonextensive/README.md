# W6-F: exact finite witnesses for the realization-geometry obstruction scheme

Stdlib-only, deterministic, exact integer/Fraction lab for Wave-6 lane **W6-F**.
It accompanies `notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md`.

## Files

- `experiment.py` — builds the exact finite witnesses and writes `results.json`.
- `check.py` — independent recomputation (does not import `experiment.py`); exits 0 iff all checks pass.
- `tests/test_w6_f.py` — 8 stdlib `unittest` checks.
- `results.json` — exact output of `experiment.py`.

## Run from the repository root

```bash
python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/experiment.py
python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/check.py
python3 -m unittest experiments/computation_as_spacetime/wave6/W6_F_nonextensive/tests/test_w6_f.py -v
```

## What is checked

1. **Parity triangle (CTX face mode).** Contexts `XY`, `YZ`, `XZ`; allowed
   local sections `x=y`, `y=z`, `x≠z`. Zero global sections; six forbidden
   local events cover all eight global assignments; the inequality
   `P(x=y)+P(y=z)+P(x≠z)` has max `2` on global Dirac assignments and value
   `3` on the face product.
2. **Mermin square (CTX face mode).** Six contexts on nine ±1 observables
   (row products `+ + +`; column products `+ + −`, Mermin 1990 Eq. (4)).
   Zero global sections out of 512 assignments; 24 forbidden local events
   cover every assignment; the explicit linear separator
   `sum_{U != C3} E[Z_U] - E[Z_C3]` has max `4` on all global assignments and
   value `6` on the face product.
3. **Fiber-mode toy.** `X={0,1}`, `a=(0,1)`, target `w=1/2`: measure-feasible
   via the half-mixture but no Dirac is feasible; no strict separator exists.
   Target `w=3/2`: separator `y=1` gives `1 < 3/2`.
4. **Baumeler–Wolf deterministic process `E_det1` (CNS fiber mode).**
   Exact transcription of Eq. (97) of arXiv:1507.01714v2 and map Eq. (98);
   column-stochastic binary matrix; logical consistency checked for all
   `4^3=64` deterministic local operations (unique fixed point each); fixed
   causal-game functional of Example 4 gives `L(E_det1)=1`. Over the 488
   distinct deterministic total-order environments, all logically consistent,
   `max L = 5/8` and `E_det1` is not present. Hence the linear functional
   separates `E_det1` from their convex hull with gap `3/8`. The general
   predefined-order bound `3/4` is from the primary source (Example 4).

All numbers are exact; no floating point or third-party package is used.
`E_det1` is a classical/diagonal process witness, not a quantum-gravity or
physical claim.
