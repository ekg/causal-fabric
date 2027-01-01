# F2 — Active-connectivity maintenance model (Round 2, Program F)

Living record for Round 2 Program F, lane F2. Artifacts:
`experiments/spontaneous_organization/round2/f_infinite_asymptotic/`.
Governing guidance: `DIRECTION.md`; stage orientation:
`notes/spontaneous_organization/round2/orientation.md` and
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`.

## Orientation record (required by AGENTS.md)

1. **Conceptual question from `DIRECTION.md` / Round 2 orientation.** Under
   what conditions can an organization maintain and develop the causal fabric
   necessary for its own continued existence? F2 isolates one operational
   mechanism: active sites create active links, and active links maintain
   active sites; ask how this two-way feedback changes invasion/extinction
   thresholds, bistability, finite-size lifetime scaling, and the candidate
   infinite-population limit, relative to a fixed-topology contact process.

2. **Alternative explanations and assumptions.** Apparent persistence can
   come from supplied potential connectivity (complete graph), a fixed
   background infection rate, an initial active seed, or a finite-N
   metastable lifetime mistaken for infinite persistence. This lane declares:
   a complete-graph interaction index (no lattice, metric or spatial
   dimension); active links form a matching (degree at most one); pair
   formation requires two active sites (quadratic feedback); active links
   exist only between active sites; baseline infection is supplied at rate
   `lambda_0/N` per active-inactive pair; no spontaneous nucleation; no global
   clock (rates are event rates; temporal quantities are event-driven expected
   absorption times). No physical, quantum, gravity, agency or selection claim
   is made. The mean-field ODE is a candidate infinite-population closure, not
   a proof about an infinite local interacting particle system.

3. **What counts as advance, boundary or failure.** Advance: an exactly lumpable
   explicit dynamic-network family with exact symbolic invasion and
   persistence thresholds, a bistability/hysteresis region, an exact jump
   density and tricritical line, exact rational finite-N absorption times, and
   an explicit contrast with fixed-topology contact process scaling.
   Boundary/counterexample: pairing alone without a maintenance benefit
   (`delta_D = delta_A`) leaves the total active count exactly fixed-CP;
   quadratic pair formation cannot shift the linear invasion threshold; the
   model has no sharp finite-N phase transition; degree-unbounded links and
   local lattice versions are not covered. Failure would be reporting finite-N
   growth as infinite survival, or claiming the ODE is a proved infinite-volume
   stochastic limit.

4. **Avoiding count/checklist progress.** The target is a mechanism-level
   phase diagram and scaling contrast, not theorem/check counts. Verification
   (31 checks, 9 pytest tests) is scaffolding. Negative controls (neutral
   pairing, fixed CP, subcritical λ=1/2) and reliability flags are retained.
   No audit loop was run.

5. **Unresolved and redirection.** Open: rigorous infinite-volume/local-lattice
   version; degree-unbounded dynamic links; active-empty budding links (linear
   feedback that could shift the invasion threshold; not implemented here);
   exact stochastic large-deviation exponent beyond numerical finite-size
   slopes; continuum/ODE-to-QSD prefactor theory for this 2D chain; physical
   lifts requiring additional axioms. Findings redirect toward comparing
   quadratic (active-active) versus linear (active-empty) connectivity
   feedback, and toward exact WKB/QSD analyses of the finite-N chain.

## 1. Explicit stochastic dynamic-network family

There are `N` labelled sites. Each site is active or inactive. Active links
form a matching (each site incident to at most one link), and both endpoints of
every active link are active. The full micro state is `(M,A)` with `M` a
matching on `{0,...,N-1}` and `A` the active set containing all link endpoints.

Five local mechanisms (rates in event time; `beta, omega, delta_A > 0`,
`delta_D >= 0`, `lambda_0 >= 0`):

1. baseline contact infection: each inactive site becomes active at rate
   `lambda_0 * |A| / N`; total rate `lambda_0 * |A| * (N-|A|) / N`;
2. pair formation: each unordered pair of unpaired active sites forms an
   active link at rate `beta / N`;
3. link dissociation: each active link is removed at rate `omega`;
4. unpaired-active death: each unpaired active site deactivates at rate
   `delta_A`;
5. paired-active death: each endpoint of an active link deactivates at rate
   `delta_D`; the link is removed and the surviving endpoint remains active
   and unpaired.

When `delta_D < delta_A`, active connectivity maintains activity; active sites
in turn create links and reproduce by infection. The empty network is the
unique absorbing state.

**Exact lumping.** Because rates depend only on counts, the lumped state
`(a,d)` — `a` unpaired active sites, `d` active links, with `a + 2d <= N` — is
exactly lumpable. The study verifies this against all labelled micro states:
N=4 (43 micro states, 9 lump classes), N=5 (142 micro states, 12 classes),
maximum rate mismatch exactly 0. Exact expected absorption time from one
active site agrees with the lumped rational value:
N=4 `2145/512`; N=5 `16069/3125`.

**Controls.** `beta=0` is the fixed-topology complete-graph contact process
(per-neighbour infection `lambda_0/N`, recovery `delta_A`). Setting
`delta_D=delta_A` is an exact neutral control: total active count `A=a+2d` is
then a closed birth-death chain independent of `beta, omega`; exact times from
all states equal fixed-CP times (verified N=6,8,10 for `lambda=4/5,1`).

## 2. Candidate infinite-population limit: exact symbolic threshold analysis

Mean-field density equations for `x=a/N` (unpaired) and `y=d/N` (links), with
total active density `A=x+2y`:

```
dx/dt = lambda_0 A (1 - A) - delta_A x - beta x^2 + 2 (omega + delta_D) y
dy/dt = (beta/2) x^2 - (omega + 2 delta_D) y
```

The finite-N drift differs exactly from `N` times this ODE by
`E[da]/dt - N f1(a/N,d/N) = beta a/N` and
`E[dd]/dt - N f2(a/N,d/N) = -beta a/(2N)` (verified on all states for N=6,8,10).
Thus the ODE is the declared candidate `N -> infinity` density limit; its
phase diagram is exact for the ODE, not a proved infinite-site theorem.

**Invasion threshold.** The Jacobian at `(x,y)=(0,0)` is upper triangular:
```
J = [[lambda_0 - delta_A, 2 lambda_0 + 2(omega+delta_D)],
     [0, -(omega + 2 delta_D)]]
```
with determinant `(delta_A-lambda_0)(2 delta_D+omega)` and eigenvalues
`lambda_0-delta_A`, `-(omega+2 delta_D)`. Hence the invasion threshold is
exactly `lambda_0 = delta_A` (`lambda = lambda_0/delta_A = 1`) for all `beta,
omega, delta_D`: quadratic pair formation cannot alter the linear branching
threshold. This is an exact negative result separating this active-active
feedback from linear self-generated-neighbourhood mechanisms.

**Reduced steady-state cubic.** Define dimensionless
`delta = delta_D/delta_A`, `kappa = (omega+2 delta_D)/beta`,
`u = beta x/(omega+2 delta_D)` and `lambda = lambda_0/delta_A`. At steady
state `y = c x^2` with `c = beta/[2(omega+2 delta_D)]`, and for `u > 0`:

```
F(u) = lambda - 1 + [lambda(1-kappa) - delta] u
       - 2 kappa lambda u^2 - kappa lambda u^3 = 0.
```

Total active density is `A = kappa u(1+u)`; stability is the sign of `F'(u)`
(`F'<0` stable, `F'>0` unstable). `F` is strictly concave for `u>0`, so there
is a unique positive equilibrium for `lambda>1`, and either zero or two for
`lambda<1`.

**Bistability and persistence threshold.** Positive equilibria exist at
`lambda<1` exactly when `kappa < 1 - delta`, and for `lambda_SN < lambda < 1`
where the saddle-node curve is parameterized exactly by `u>0`:

```
kappa_SN(u,delta) = (1-delta) / [(1+u)(1+3u+2 delta u^2)]
lambda_SN(u,delta) = (1+3u+2 delta u^2) / [(1+u)(1+2u)]
```

Both `F` and `F'` vanish identically under this substitution (symbolically
verified). As `u -> 0`, `(kappa_SN,lambda_SN) -> (1-delta,1)`; as `u -> infinity`,
`lambda_SN -> delta` (with `delta=0`, `lambda_SN -> 0`). For `kappa >= 1-delta`
the transition is continuous at `lambda=1`; the tricritical line is
`lambda=1, kappa=1-delta`, where `F(u) = -(1-delta)u^2(u+2) <= 0`.

**Discontinuous jump at `lambda=1`.** For `kappa < 1-delta`, the nonzero
positive root at `lambda=1` is `u_+ = -1 + sqrt((1-delta)/kappa)` and total
active density jumps from 0 to

```
A_jump = (1-delta) - sqrt(kappa(1-delta)) > 0.
```

The jump vanishes continuously as `kappa -> 1-delta`.

**Main exact example.** `delta_A=1, delta_D=0, beta=10, omega=1` gives
`delta=0, kappa=1/10`. Exact saddle-node:
`u_SN = (sqrt(31)-2)/3`, `lambda_SN = (31 sqrt(31)-46)/205 ≈ 0.617564367`.
At `lambda=1`, `A_jump = 1 - sqrt(10)/10 ≈ 0.683772234`. ODE equilibria:
- `lambda=1/2 < lambda_SN`: no positive equilibrium (extinction only).
- `lambda=4/5` (bistable): unstable `x ≈ 0.030093, y ≈ 0.004528,
  A ≈ 0.039149`; stable `x ≈ 0.195294, y ≈ 0.190700, A ≈ 0.576694`.
- `lambda=1`: stable `x ≈ 0.216228, y ≈ 0.233772, A ≈ 0.683772`.
- `lambda=3/2`: stable `x ≈ 0.237675, y ≈ 0.282448, A ≈ 0.802572`.

Leading-order finite-size window near `lambda=1`: expanding `F` near `u=0`
with `lambda=1-epsilon` gives the unstable density
`x_- = kappa u_- ≈ kappa epsilon/(1-delta-kappa)`; equating `x_-` to one
active site's density `1/N` gives an estimated window width
`epsilon ~ (1-delta-kappa)/(kappa N)`. This is an ODE-based candidate scaling,
not a proved finite-N theorem.

## 3. Exact finite-N results (authoritative rational arithmetic)

Exact expected absorption times from one active site `(1,0)` and from the
maximally paired state (`d=floor(N/2)`) were solved over `Q` (exact Gaussian
elimination) for `N=6,8,10,12,14,16` and `lambda in {1/2,4/5,1,3/2}` with main
parameters `delta_A=1, delta_D=0, beta=10, omega=1`. Full exact rational
strings and fixed-CP exact values are in `results.json`
(`exact_finite_N.table_by_lambda`). Selected values:

| lambda | N=6 E1 exact | N=6 E1 float | N=16 E1 float | N=16 fixed-CP E1 float |
|---|---:|---:|---:|---:|
| 1/2 | 146095/69984 | 2.087549 | 1.938343 | 1.332231 |
| 4/5 | 1072519/273375 | 3.923252 | 7.837554 | 1.707847 |
| 1 | 54505/8748 | 6.230567 | 38.455680 | 2.122439 |
| 3/2 | 5635/288 | 19.565972 | 2374.190344 | 4.787399 |

Exact neutral control `delta_D=delta_A=1` equals fixed-CP from all states
(N=6,8,10). A second maintenance ratio `delta=1/4, kappa=3/20` gives exact
rational tables for `N=6,8,10` in `results.json`; all entries positive and
`E(max pairs) >= E(one active)`.

## 4. Finite-size scaling (exact small N + flagged sparse numerics)

Exact N=6..16 already separates regimes:
- `lambda=1/2` (below `lambda_SN`): E1 decreases from 2.0875 to 1.9383;
  fixed CP tends to `-log(1/2)/(1/2) = 1.38629`; feedback tends downward.
- `lambda=4/5` (bistable, subcritical for fixed CP): E1 increases 3.9233 ->
  7.8376; fixed CP bounded toward `-log(0.2)/0.8 = 2.01180`.
- `lambda=1` (invasion threshold): E1 increases 6.2306 -> 38.4557; fixed CP
  critical grows only as `(1/2) log N + O(1)` (fit slope 0.472 over N=20..120;
  E1(120)=3.0666). Feedback is already exponential-scale on N<=16; the
  nonzero stable fixed point at `lambda=1` (`A_jump ~ 0.684`) makes small
  positive density grow in the ODE, so finite-N excursions reach a metastable
  macroscopic state.
- `lambda=3/2`: E1 increases 19.566 -> 2374.19; fixed CP E1(16)=4.7874 and
  `(1/N)log E1 -> g(1.5)=log(1.5)-1+1/1.5 ≈ 0.07213` (at N=120 0.06614).

Floating-point sparse solves (`results.json`
`numerical_finite_size_scaling`) retain per-row `cond_inf_estimate`,
`forward_error_indicator`, `relative_backward_error`, and `diagnostic_ok`.
Summary slopes use only last two reliable rows (forward error indicator
`cond_inf*eps < 1e-2`, relative backward error `< 1e-10`, positive entries):

| lambda | last reliable N | E1 | Ehi | local slope log E1 | local slope log Ehi | fixed-CP E1 |
|---|---:|---:|---:|---:|---:|---:|
| 1/2 | 120 | 1.4668 | 31.19 | -0.00059 | 0.00149 | 1.3781 |
| 4/5 | 120 | 30376 | 885966 | 0.0873 | 0.0954 | 1.9426 |
| 1 | 100 | 4.508e9 | 3.377e10 | 0.2280 | 0.2312 | 2.9790 |
| 3/2 | 40 | 5.833e8 | 1.567e9 | 0.5225 | 0.5236 | 17.920 |

Rows beyond the reliability cut (lambda=1 N=120; lambda=3/2 N=50,60) are
retained but excluded from summary. Slopes are numerical finite-size
estimates, not proven exponents. The contrast is nevertheless sharp: even in
the fixed-CP subcritical regime `lambda=4/5`, feedback yields exponential
growth of expected lifetimes; at `lambda=1` the fixed-CP logarithmic critical
scale is replaced by exponential-scale lifetimes.

**Micro verification.** N=4,5 labelled micro networks aggregate exactly to the
lumped chain; exact micro E1 equals lumped E1 (`2145/512`, `16069/3125`).
Exact finite-N drift equals `N` times ODE drift plus the exact O(1) corrections
above on all states N=6,8,10.

## 5. Contrast with fixed-topology contact process

`beta=0` is the complete-graph contact process with per-neighbour infection
`lambda/N` and recovery `delta_A` (time rescaled so recovery is 1; main table
has `delta_A=1`); exact recurrence
`D_N=1/N`, `D_k=1/k + (lambda/N)(N-k) D_{k+1}`, `E_k=sum_{i=1}^k D_i`.
It has a single continuous transcritical transition at `lambda=1`, no
bistability or persistence threshold below 1, subcritical bounded lifetimes
(`-log(1-c)/c`), critical `Theta(log N)` lifetimes, and supercritical
`(1/N) log E1 -> log c - 1 + 1/c`. Exact finite-N values for N=6..16 are in
`results.json`; the recurrence reproduces the prior Lane F calibration
(`notes/spontaneous_organization/programs/F_statistical_team1.md`).

Feedback adds a saddle-node persistence threshold `lambda_SN<1` and
bistability/hysteresis for `kappa<1-delta`, and changes finite-N lifetime
scaling in the subcritical and critical regimes while leaving the linear
invasion threshold at `lambda=1`.

## 6. Literature evidence and prior-art separation

Labels: full-text read = fetched full HTML/PDF content and read the stated
parts; abstract/metadata only = only arXiv abstract/metadata read; partial =
only the named sections read.

- **Gross, D'Lima, Blasius (2006),** "Epidemic dynamics on an adaptive
  network," *Phys. Rev. Lett.* 96, 208701, DOI
  10.1103/PhysRevLett.96.208701, arXiv:q-bio/0512037v2. **Full-text read**
  (HTML). Eq. (1) gives the rewiring-modified invasion estimate
  `p* = w/(<k>(1-exp(-w/r)))`; pair-approximation Eqs. (2)-(4); Figs. 3-4
  report first-order transitions, saddle-node/Hopf bifurcations, hysteresis
  and limit cycles at finite rewiring. Prior art for adaptive-network
  bistability/first-order transitions; their rewiring is a susceptible-driven
  link-removal rule with pair closure, not an exact lumpable matching model.
- **Taylor, Taylor, Kiss (2012),** "Epidemic threshold and control in a
  dynamic network," *Phys. Rev. E* 85, 016103, DOI
  10.1103/PhysRevE.85.016103, arXiv:1110.4000v2. **Full-text read** (HTML).
  Dynamic effective-degree ODEs Eqs. (4)-(5); threshold via next-generation
  `R0` with `F=F_s+F_d`, Eqs. (6)-(8); recovers static-network and
  homogeneous-mixing limits. Prior art for state-independent random
  link-activation/deletion dynamic networks and threshold shifts.
- **Linker, Remenik (2020),** "The contact process with dynamic edges on Z,"
  *Electron. J. Probab.* 25, paper 80, 21 pp., DOI 10.1214/20-EJP480,
  arXiv:1905.02641v3. **Full-text read** through Section 3.4 (HTML).
  Theorems 2.3-2.6 and 2.8: state-independent edge updates at speed `v` give
  `lambda_0(v,p)`; `lim_{v->inf} lambda_0(v,p)=lambda_c(Z)/p`; small `v`
  makes the process die out; small `p` gives an immunity region; large `p`
  permits survival for all `v`. Prior art showing dynamic edges change
  survival thresholds; edges are state-independent, unlike our active links.
- **Deshayes, Marchand (2026),** arXiv:2602.19794. **Abstract/metadata only**:
  for `d>=2`, every `v>0`, some slightly subcritical percolation `p<p_c(d)`
  permits survival at large infection rate. Further prior art that dynamic
  connectivity can extend survival into subcritical static regimes; no theorem
  text read.
- **Schapira, Valesin (2023),** arXiv:2309.17040. **Abstract/metadata only**:
  contact process on dynamic random d-regular graphs; critical infectivity
  strictly decreasing in edge-switching speed `v`; subcritical extinction
  tails. Context only.
- **Fernley, Mörters, Ortgiese (2023; arXiv:2312.06251v1),** arXiv:2312.06251. **Abstract/metadata
  only**: adaptive graph updating infected neighbourhoods shifts the phase
  transition relative to the non-adaptive model. Context for state-dependent
  topology feedback; no theorem text read.
- **Gross, Blasius (2008),** "Adaptive coevolutionary networks: a review,"
  *J. R. Soc. Interface* 5(20):259-271, DOI 10.1098/rsif.2007.1229,
  PMC2405905. **Partial full-text read** (intro, Sections 1-3): defines
  adaptive/coevolutionary feedback loop between node state and topology;
  reports general themes of complex dynamics and robust topological
  self-organization. Context, not load-bearing.
- **Méndez, Assaf, Masó-Puigdellosas, Campos, Horsthemke (2019),**
  "Demographic stochasticity and extinction in populations with Allee effect,"
  arXiv:1810.10728v2. **Partial full-text read** (intro, Sections II-III):
  chemical-reaction birth-death Allee models, Eq. (15) cubic mean-field,
  WKB/exact-recursion discussion. Analogous 1D reaction-network context; our
  chain is 2D with dynamic-link state.
- **Hou, Yan, Zhou (2026),** arXiv:2609.31807. **Abstract/metadata only**:
  strong-Allee density-dependent birth-death; sharp Eyring-Kramers QSD
  asymptotics, initial-state-dependent mixture, transition layer of width
  `O(sqrt K)` around the Allee threshold. Context for future finite-N
  metastability analysis; not used as a theorem here.
- **Bansaye, Belmabrouk, Erny et al. (2026),** arXiv:2609.15269.
  **Abstract/metadata only**: quasi-critical single-type birth-death invasion;
  probability to reach macroscopic scale `K` decreases as `1/sqrt K`. Context
  for `lambda=1` finite-N critical/coexistence scaling; not used as a theorem.
- **Prior internal Lane F record** (`notes/spontaneous_organization/programs/F_statistical_team1.md`)
  reviewed for fixed-CP finite-size classes, star/complete-graph exact
  calculations and prior contact-process source review. Preserved; not
  overwritten.

**Novelty and separation.** The adaptive-network literature establishes
bistability/first-order transitions under rewiring with moment closures
(Gross et al.), and dynamic-edge/adaptive-graph literature establishes
threshold shifts with state-independent or neighbourhood-update edge dynamics
(Linker-Remenik; Taylor et al.; Deshayes-Marchand; Schapira-Valesin; Fernley
et al.). To our knowledge the exact lumpable matching-network family here,
with exact invasion threshold `lambda=1`, exact saddle-node parameterization,
exact jump density `A_jump=(1-delta)-sqrt(kappa(1-delta))` and tricritical
line `kappa=1-delta`, and exact rational finite-N absorption times is not in
the reviewed sources. No broad priority claim is made; search was targeted.

## 7. Residual risks and open directions

- The ODE is a mean-field candidate limit from exact drift; infinite-volume
  local/interacting-particle behavior is not proved.
- Finite-N scaling slopes are numerical estimates with explicit reliability
  cuts; no closed-form large-deviation exponent or QSD prefactor is derived.
- Active links are restricted to a matching (`degree <= 1`) on a complete
  graph; unbounded-degree, sparse, and lattice dynamic networks remain open.
- Only active-active links are implemented. Active-empty "budding" links
  (linear connectivity feedback) are not analyzed; they are the natural next
  test for whether the linear invasion threshold itself can shift.
- `check_f2.py` recomputes exact values using the same core routines; it
  verifies internal consistency and independent symbolic identities, not an
  independently written solver.
- No Lean formalization, physical/quantum/gravity lift, or evolutionary
  selection claim is made.

## Report (≤250 words)

We built an explicit stochastic dynamic network in which active sites create
active links and active links maintain active sites. N labelled sites carry a
matching of active links; unpaired and paired active sites die at rates
delta_A and delta_D, pairs form at rate beta/N per unpaired active pair,
links break at rate omega, and baseline infection is lambda_0/N per
active-inactive pair. The count state (a,d) is exactly lumpable; exact rational
absorption times were computed for N=6..16 and sparse numerical values with
reliability flags beyond.

Mean-field analysis gives an exact invasion threshold lambda_0=delta_A
(dimensionless lambda=1), unchanged by quadratic pair formation. For kappa =
(omega+2 delta_D)/beta < 1-delta, a saddle-node persistence threshold
lambda_SN<1 creates bistability and hysteresis; exact parametrization is
kappa_SN=(1-delta)/[(1+u)(1+3u+2 delta u^2)],
lambda_SN=(1+3u+2 delta u^2)/[(1+u)(1+2u)]. At lambda=1 the active density
jumps by (1-delta)-sqrt(kappa(1-delta)), vanishing at the tricritical line
kappa=1-delta. For delta_D=delta_A pairing is exactly neutral and total active
count follows the fixed contact process.

Fixed topology (beta=0) has one continuous transition at lambda=1,
subcritical bounded lifetimes, critical Theta(log N) lifetimes, and
supercritical exponent log c-1+1/c. Feedback keeps the same invasion
threshold but turns the subcritical lambda=4/5 regime into exponential
finite-N lifetimes (local slope about 0.09) and replaces critical log N by
exponential-scale lifetimes (local slope about 0.23). Exact small-N values and
micro-network lumpability checks support these distinctions; infinite-volume
local versions and exact exponents remain open.
