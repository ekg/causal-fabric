# Round 3 A6 — `a_extinction_scaling` workspace

Task: study how damage/renewal rates and causal geometry affect lifetime
scaling; explicit symmetric renewal/failure models with exact formulas;
threshold classification and matched budget comparisons; boundaries where
finite lifetimes are metastability vs true infinite persistence with declared
legal measures.

Governing documents read first: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`,
`notes/spontaneous_organization/round3/orientation.md`.

## Files

| file | purpose |
|---|---|
| `models.py` | exact `Fraction`/sympy-QQ models: monomial count chain, basal chain, complete-graph contact chain, star lumped chain, graph orbit-quotient chains, full micro solver |
| `study.py` | deterministic generation of `data/results.json` (all exact tables + labelled numeric diagnostics) |
| `verify.py` | independent exact verification (21 checks, no floating point in pass/fail) |
| `test_a6.py` | 12 pytest contract tests |
| `data/results.json` | generated exact results (Fractions stored as numerator/denominator) |
| `LITERATURE.md` | primary-source ledger with exact equations/theorems/pages and evidence labels |
| `README.md` | this file |

The main narrative note is
`notes/spontaneous_organization/round3/A6_damage_renewal_geometry.md`.

## Commands (run from this directory)

```
PYTHONDONTWRITEBYTECODE=1 python3 study.py
PYTHONDONTWRITEBYTECODE=1 python3 verify.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_a6.py
```

## What is computed

1. Monomial symmetric count chain `b_k=rho*k^alpha (k<n), b_n=0`,
   `d_k=delta*k^beta`: exact `E_1` for `alpha,beta in {0,1,2}`,
   `lambda=rho/delta in {1/2,1,2}`, `n in {4,8,16}`, plus critical identities.
   Analytic class theorem: with `gamma=alpha-beta`, lifetimes are bounded for
   all `lambda` when `gamma<0`, superexponential when `gamma>0`, and at
   `gamma=0` bounded/log/polynomial/exponential by `lambda` and `alpha`.
   Corrected `gamma=0`, `lambda<1` limit: `(1/(delta*lambda)) Li_alpha(lambda)`
   (`alpha=beta=0`, `delta=1`, `lambda=1/2`: `E_1(n)=2(1-2^{-n}) -> 2`, not 1);
   exact values and symbolic limits are in `data/results.json`
   (`subcritical_limit_checks`).
2. Basal-repair chain `b_k=lambda*k+m, d_k=k`: exact tables and closed forms at
   `lambda=1` (`n`, `n(n+3)/4`, `n(n^2+6n+11)/18`).
3. Contact/renewal on finite graphs under matched average per-node capacity
   `B = 2*beta*|E|/n`: exact `E_uniform_single_seed` and `E_all_infected` for
   ring (`n=6,8,10`), path (`n=6,8`), grid 2x3 (`n=6`), star (`n=6,8,10,12,16`),
   complete (`n=6,8,10,12,16`) at `B in {1/2,1,2,4}` (delta=1).
   Unit-rate UES expected event counts at `n=6,8` are a separate declared
   measure and are not matched-budget comparisons.
4. Labelled 2^6-state micro checks, orbit-invariance checks, star lumping
   checks, scale-covariance checks `E_{delta,beta}=delta^{-1}E_{1,beta/delta}`.
5. Critical-threshold initial-law boundary on `K_n` at matched `B=1`
   (`data/results.json` `initial_law_boundary`, `n=8,16,32,64`): single-seed
   and full-occupancy values are both exact and their ratio increases, matching
   the distinct cited critical asymptotics `~(1/2)log n` versus `Theta(sqrt(n))`.
6. Star single-seed bridge (`data/results.json` `star_single_seed_bridge`):
   exact `P(reach K leaves before hub recovery)` from the hub seed via the
   first-step recurrence, with the suppressed-leaf-death product as an exact
   upper bound (not a lower bound).  Exact `N=32, lambda=1, K=16` probability is
   `9502720/27544209 < 25/68 < e^{-1}`; the subexponential lower bound for the
   single-seed log-rate transfer is derived in the note.

## Threshold summary (proved/cited in note)

- Matched budget `b = B/delta`, contact process:
  - star `S_{n-1}`: threshold `b_c = 0` for exponential-in-n lifetime; sparse
    crossover at `beta ~ alpha/sqrt(N)` gives `O(log N)` lifetime;
  - complete `K_n`: `b_c = 1`;
  - path/ring: `b_c = 2*lambda_c(Z) >= 1` (in the per-neighbour convention;
    standard numerical estimate `lambda_c(Z) ~= 1.6489` gives ~3.30).
  - Ordering `0 < 1 <= 2*lambda_c(Z)`; exact finite-n tables and asymptotic
    rate crossing at large `B` are reported without overclaiming.
- Finite graphs always absorb a.s.; exponential finite-n lifetimes are
  metastability. True infinite persistence requires declared infinite graph,
  initial law and limit order: single-seed `Z^d` survives iff
  `lambda > lambda_c(Z)`; at `lambda = lambda_c` extinction is a.s.
  (Bezuidenhout-Grimmett); full-occupancy `Z^d` has `P^V(tau=inf)=1` for
  every `lambda >= 0`. Its fixed-site infection probability tends to 0 for
  `lambda <= lambda_c(Z^d)`, while for `lambda > lambda_c(Z^d)` the
  full-occupancy law converges to a nontrivial stationary distribution with
  positive fixed-site density (Harris 1974; not necessarily full occupancy).
  Critical finite-box scaling (`tau/n -> infinity`, `tau/n^4 -> 0`) is a
  full-occupancy statement (Mountford et al. define `tau = tau^{\underline{1}}`)
  and is not transferred to a single seed.
  No infinite-star contact process is declared (the star is not locally
  finite); Galton-Watson trees with subexponential offspring have
  `lambda_2 = 0`.

## Scope limits

Finite graphs only for exact computations; infinite-volume statements are
cited theorems plus an elementary full-occupancy proof, not new theorems.
No physical, quantum or gravitational lift is claimed. No Monte Carlo, no
random seed. Decimal fields are renderings; only exact Fractions/QQ are
load-bearing; numeric diagnostics are explicitly labelled.
