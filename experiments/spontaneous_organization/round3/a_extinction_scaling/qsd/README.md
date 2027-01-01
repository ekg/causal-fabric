# Round 3 A7 — exact and interval-certified QSD quantities

Workspace for Round 3 Program A7 (QSD exact bounds) under
`a_extinction_scaling/qsd/`.  Governing vision: `DIRECTION.md`; scope:
`notes/spontaneous_organization/round3/orientation.md` and the task prompt.

## What this computes

For the small symmetric count-lumped self-maintenance families of Round-2 A4
(`D_n`, `R_n(rho)`, `C_n(c)`, `B_n(m)`, exact work only for `n <= 6`):

* exact characteristic polynomials `det(Q + x I)` (rate-weighted CTMC) and
  `det(r I - P_T)` (UES event-count embedded chain);
* exact QSD left-eigenvector polynomials and exact algebraic QSD weights,
  moments and variance in `Q(lambda)` modulo the minimal polynomial;
* exact rational isolating intervals for the principal root (and second root),
  certified by an independent Fraction Sturm chain;
* certified rational interval enclosures for `lambda1`, `1/lambda1`,
  QSD weights/moments/variance, spectral gap `lambda2-lambda1`, and QSD
  survival `exp(-lambda1 t)` / `rho1^t` at `t=1,2,4`;
* exact rational expected extinction times `E_i` for all states and the exact
  bracket `min_i E_i <= QSD mean lifetime <= max_i E_i`;
* exact rational orbit-quotient expected times and exact Collatz-Wielandt
  root/lifetime brackets for three small Lane-C register worlds
  (`K3 L=1`, `K3 L=2`, `C4 L=1`).

It also records explicit all-`n` exact propositions (pure decay `D_n`; infinite
`R_inf(1/2)` geometric QSD; UES critical renewal `R_n(1)` via Chebyshev
`T_n`, `rho1=cos(pi/(2n))`) and clearly labelled numeric asymptotic diagnostics
(larger-`n` tridiagonal eigenvalues, ODE shooting for the C(1) diffusion
constant, Bessel constants for R(1)).  No exact brute force is performed for
`n >= 7`.

## Files

* `poly_interval.py` — exact Fraction polynomials, Sturm chains, rational
  interval arithmetic, rational `exp(-x)` brackets.
* `models.py` — declared model families, exact charpoly/QSD polynomial
  builders, exact expected times, UES matrices, read-only register-world bridge.
* `symbolic_qsd.py` — exact algebraic QSD analysis and interval certification.
* `study.py` — builds deterministic `data/results.json`.
* `verify_qsd.py` — independent verification via sympy determinants/remainders/
  LU, own Fraction Sturm checks, 60-digit mpmath interval containment, exact
  Collatz-Wielandt recomputation; writes `data/verification.json`.
* `test_qsd.py` — pytest contract tests.
* `data/results.json` — full exact/interval/numeric-labelled results.
* `data/verification.json` — verification summary.

## Commands (run from this directory)

```
PYTHONDONTWRITEBYTECODE=1 python3 study.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_qsd.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q test_qsd.py
```

Expected outputs:

```
wrote .../data/results.json
summary {'ctmc_exact_instances': 72, 'ues_exact_instances': 30, ...}
VERIFY PASS: 3557 exact checks, 0 errors
11 passed
```

## Exactness ledger

* **Exact rational/integer**: charpoly coefficients; QSD weight and moment
  expressions in `Q(lambda)` or Fractions; all expected times `E_i`; all
  register-world quotient expected times; all isolating interval endpoints.
* **Interval-certified rational**: principal root, second root, `1/lambda1`,
  QSD weights, moments, variance, spectral gap, survival brackets, register
  `rho1` and QSD lifetime brackets.
* **Numerical only (explicitly labelled)**: larger-`n` tridiagonal eigenvalues
  and QSD means; C(1) ODE shooting constant `mu ~ 1.111278`; Bessel continuum
  means; observed B(2)/B(3) constants; all decimal renderings.

No Monte Carlo, no random seed, no primitive global clock, no physical/quantum/
gravitational claim.
