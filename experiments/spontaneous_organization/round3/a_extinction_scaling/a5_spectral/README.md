# Round 3 A5 — spectral/substochastic lifetime theory workspace

Task: fresh approach A5. Explore spectral/substochastic Markov and
quasi-stationary-distribution (QSD) theory for self-maintenance extinction;
derive exact finite identities and bounds, conditions separating exponential
from polynomial lifetimes, and exact rational/symbolic counterexamples. No
physical, quantum or gravitational claim is made.

This subdirectory (`a5_spectral/`) is nested inside the shared Round-3
`a_extinction_scaling/` workspace.  Sibling files (`models.py`, `study.py`,
`verify.py`, `test_a6.py`, `README.md`, `LITERATURE.md`, `data/`,
`qsd/`) belong to other workers and were not modified.

## Files

| file | purpose |
|---|---|
| `substochastic.py` | exact `Fraction` matrix utilities, substochastic-chain identities, Collatz–Wielandt / m-step bounds, QSD and Doob-transform tools |
| `models.py` | exact rational motif kernels and the small Lane–C register world (`n=2, complete, L=2`) |
| `study.py` | deterministic generation of `data/results.json` (all load-bearing values exact) |
| `verify.py` | independent exact recomputation via sympy + direct enumeration of the register world; prints `VERIFY PASS` |
| `test_a5_spectral_lifetime.py` | 11 pytest contract tests |
| `data/results.json` | generated exact results and checks |
| `README.md` | this file |

Main narrative note:
`notes/spontaneous_organization/round3/A5_spectral_lifetime_theory.md`.

## Commands (run from this directory)

```
PYTHONDONTWRITEBYTECODE=1 python3 study.py
PYTHONDONTWRITEBYTECODE=1 python3 verify.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_a5_spectral_lifetime.py
```

## What is established here

* Exact finite identities: survival `S_n(mu)=mu Q^n 1`, absorption flux
  `S_n-S_{n+1}=mu Q^n(1-Q1)`, mean `mu (I-Q)^{-1}1`, second factorial moment,
  rational survival generating function `F(z)=N(z)/D(z)` with
  `D(z)=det(I-zQ)`.
* Exact finite bounds: Collatz–Wielandt `min_i (Qx)_i/x_i <= rho(Q) <=
  max_i (Qx)_i/x_i` for every positive rational `x`; row-defect special case;
  m-step bounds `c_m^{1/m} <= rho <= C_m^{1/m}` and
  `sum_{j<m}S_j(x)/(1-c_m) <= E_x tau <= sum_{j<m}S_j(x)/(1-C_m)`.
* Exact QSD identities: `nu Q = rho nu` gives `S_n(nu)=rho^n`, mean
  `1/(1-rho)`, expected visit vector `nu/(1-rho)`, and the Doob h-transform
  `P^h_{ij}=Q_{ij} r_j/(rho r_i)` with stationary law `pi^h_i=l_i r_i`.
* Tail-shape conditions: pure `rho^n` for primitive Q; residue-class
  oscillation for periodic Q (unique QSD can exist without a Yaglom limit);
  polynomial prefactor `n^{g-1}rho^n` and mean multiplier `g` for reducible
  Jordan chains; finite chains always have spectral exponential rate `rho`.
* Exact rational counterexample suite: primitive 2-state; periodic 2-state;
  Jordan family `rho=1/2` with mean `2m`; nilpotent chain `rho=0` with mean `m`;
  reducibility-breaking perturbation `eps=0` versus `eps=1/8`; bottleneck families
  with QSD mean `2^N` but entry mean `2`; uniform families with exponential
  (`2^N`), linear (`N`) and quadratic (`N^2`) lifetimes; positive-survival
  `rho=1` boundary.
* Exact register calibration: the 12-state `n=2, complete, L=2` Lane–C register
  world has exact seed mean `136/43`; the principal 9-state SCC spectral radius
  is bracketed exactly by a positive rational Collatz vector,
  `3842931/5136700 <= rho <= 1967438984/2629799845`, and the corresponding QSD
  mean bracket is `5136700/1293769 <= 1/(1-rho) <= 2629799845/662360861`.
  The seed mean `136/43` lies below the QSD-mean lower bound `3.9703378...`,
  showing that even in the register world the QSD timescale is not the declared
  initial-state lifetime.

## Scope limits

Finite rational substochastic kernels only; event-step measure, no global
clock; no physical/quantum/gravity/agency claim. Finite exponential lifetimes
are metastability, not persistence. Asymptotic scaling of the full Lane–C
register family in `n` and infinite-state QSD theory are open here. Exact
fractions are load-bearing; decimal fields are labelled renderings, and the
single numerical spectral-radius diagnostic is explicitly non-load-bearing.
No novelty is claimed for Perron–Frobenius, Collatz–Wielandt, finite absorbing
chains, QSDs, phase-type distributions or the Doob h-transform; the
contribution is the exact synthesis, bounds, counterexamples and calibration.
