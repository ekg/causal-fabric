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
| `verify.py` | independent exact verification (24 checks, no floating point in pass/fail) |
| `test_a6.py` | 15 pytest contract tests |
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
   `B = 2*beta*|E|/n = beta*average_degree` matches average per-node
   capacity / uniform-seed initial activation rate, NOT average degree or
   degree distribution: at `n=8`, ring `C_8` has average degree `2` and
   `beta=B/2`, while star `S_7` has average degree `7/4` and `beta=4B/7`
   (ratio `8/7`); path `P_8` matches star in average degree `7/4` and
   `beta=4B/7` but not in degree distribution/diameter.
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
7. Star initial-law boundary (`data/results.json` `star_initial_law_boundary`):
   distinguishes hub seed `(1,0)` from leaf seed `(0,1)` at unit rates.
   First-event extinction from the hub seed is `1/(N+1)` (`1/(1+lambda*N)`
   generally), whereas from the leaf seed it is `1/2` (`1/(1+lambda)`
   generally), independent of `N`. Conditional on the hub surviving any fixed
   positive interval `t>0`, leaves are independent two-state chains with
   infection probability `p_t = beta/(beta+delta)*(1-exp(-(beta+delta)*t))>0`,
   so `L_t | hub survives [0,t] ~ Bin(N,p_t)` and a macroscopic leaf fraction
   forms with probability tending to 1 (law of large numbers/Chernoff). Exact
   rows at `beta=delta=1`, `t=log(3)`, `p_t=4/9`, `K=floor(N/4)` for
   `N=8,16,32,64` show the binomial tail increasing to 1. Thus macroscopic
   initialization is not necessary for hub-seed high-probability exponential
   survival; the fixed positive early-extinction probability belongs to the
   leaf seed, not the hub seed.

## Threshold summary (proved/cited in note)

- Matched budget `b = B/delta`, contact process (path/ring are the `d=1`
  specialization, so their infinite-line thresholds use `lambda_c(Z) =
  lambda_c(Z^1)`; general-lattice statements use `lambda_c(Z^d)`):
  - star `S_{n-1}`: threshold `b_c = 0` for exponential-in-n lifetime; sparse
    crossover at `beta ~ alpha/sqrt(N)` gives `O(log N)` lifetime;
  - complete `K_n`: `b_c = 1`;
  - ring `C_n`: `b_c = 2*lambda_c(Z)` with matched `beta = b/2`
    size-independent; at `b=b_c`, `beta=lambda_c` exactly;
  - path `P_n`: limit `b_c = 2*lambda_c(Z)` but matched
    `beta_n = b*n/(2(n-1)) = (b/2)*n/(n-1)` is size-dependent (rates in
    delta=1 units; `b=B/delta`). At `b=b_c`,
    `beta_n = lambda_c*n/(n-1) > lambda_c` and the finite-n
    critical budget is `2*lambda_c*(n-1)/n < b_c`; the fixed-rate critical
    finite-box bounds at `beta=lambda_c` (full-occupancy path boxes:
    `tau/n -> infinity`, `tau/n^4 -> 0`) do not transfer directly. Only the
    monotone full-occupancy lower bound `tau/n -> infinity` (and
    `E tau/n -> infinity`) transfers; `tau/n^4 -> 0` is not claimed, no
    finite-box single-seed critical law is asserted, and the ring upper
    bound is not separately claimed (the cited box statement is for paths;
    `P_n subset C_n` transfers the lower bound only).
  - Ordering `0 < 1 <= 2*lambda_c(Z)`; exact finite-n tables and asymptotic
    rate crossing at large `B` are reported without overclaiming.
  - Degree/budget accounting: `B=2*beta*|E|/n` is average per-node capacity,
    not average degree; ring vs star at `n=8` is `2` vs `7/4` average degree
    and `B/2` vs `4B/7` per-edge rate (ratio `8/7`); exact rows in
    `degree_budget_accounting` and `matched_rate_boundary`.
    Exact algebra for the matched-rate boundary is checked in `verify.py`
    check 24 using a rational placeholder for `lambda_c(Z)`; no numerical
    value of `lambda_c(Z)` is asserted.
- Finite graphs always absorb a.s.; exponential finite-n lifetimes are
  metastability. True infinite persistence requires declared infinite graph,
  initial law and limit order: single-seed `Z^d` survives iff
  `lambda > lambda_c(Z^d)`; at `lambda = lambda_c(Z^d)` extinction is a.s.
  (Bezuidenhout-Grimmett, all d >= 1); full-occupancy `Z^d` has `P^V(tau=inf)=1` for
  every `lambda >= 0`. Its fixed-site infection probability tends to 0 for
  `lambda <= lambda_c(Z^d)`, while for `lambda > lambda_c(Z^d)` the
  full-occupancy law converges to a nontrivial stationary distribution with
  positive fixed-site density (Harris 1974; not necessarily full occupancy).
  Critical finite-box scaling (`tau/n -> infinity`, `tau/n^4 -> 0`, at fixed
  `lambda = lambda_c(Z^d)`; for path boxes `d=1`, `lambda_c(Z)`) is a
  full-occupancy statement (Mountford et al. define `tau = tau^{\underline{1}}`)
  and is not transferred to a single seed.
  No infinite-star contact process is declared (the star is not locally
  finite); Galton-Watson trees with subexponential offspring have
  `lambda_2 = 0`.
  Star initial-law correction: a single hub seed has first-event extinction
  `1/(N+1)` at unit rates (`1/(1+lambda*N)` generally), unlike a leaf seed's
  `1/2` (`1/(1+lambda)`); conditional on hub survival over any fixed positive
  interval a macroscopic leaf population forms with high probability, so
  macroscopic initialization is not necessary for hub-seed high-probability
  survival.

## Scope limits

Finite graphs only for exact computations; infinite-volume statements are
cited theorems plus an elementary full-occupancy proof, not new theorems.
Infinite-lattice thresholds are dimension-indexed `lambda_c(Z^d)`; the A6
path/ring (`d=1`) thresholds use the specialization `lambda_c(Z)`.
No physical, quantum or gravitational lift is claimed. No Monte Carlo, no
random seed. Decimal fields are renderings; only exact Fractions/QQ are
load-bearing; numeric diagnostics are explicitly labelled. The matched
`B` normalization does not match average degree, degree distribution or
per-edge rate; matched-budget path critical scaling is qualified as above
because the path rate is size-dependent at `b=b_c`.
