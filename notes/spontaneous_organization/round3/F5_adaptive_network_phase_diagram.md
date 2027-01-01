# F5 — Adaptive-network phase diagram: where active-connectivity feedback changes contact-process behaviour

Round 3, Program F, lane F5. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md);
Round 3 orientation: [`orientation.md`](orientation.md). Artifacts:
`experiments/spontaneous_organization/round3/f_asymptotic/f5_core.py`,
`f5_study.py`, `check_f5.py`, `test_f5.py`, `f5_results.json`, `F5_README.md`,
`run_f5_all.py`. This lane writes only `f5_*`/`check_f5`/`test_f5` files in the
shared `f_asymptotic/` directory; concurrent F6/F7 artifacts there are
untouched. Round-2 F2/F3 records are preserved and cited, not modified.

## Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? F5 isolates the phase-diagram/survival-transition
   question for dynamic networks in which activity creates connectivity and
   connectivity maintains activity. The specific question is **which feedback
   terms can change a contact-process survival threshold, and which cannot**.
   F2 showed that a matching of active-active maintenance links leaves the
   linear invasion threshold at the fixed contact-process value `lambda=1`
   while adding a mean-field saddle-node persistence threshold. F5 asks whether
   that invariance is a general property of active-connectivity feedback or an
   artefact of quadratic (active-active) pair formation.

2. **Alternative explanations and assumptions.** Apparent threshold shifts can
   come from: supplied complete-graph interaction (declared finite-index
   specialization); initial active seed; finite-N metastable lifetime;
   mean-field closure rather than an infinite-volume theorem; a feedback term
   already linear in active density; or protection benefit assumed without
   cost. F5 compares two exactly specified families on the same complete-graph
   index: M_Q = Round-2 F2 active-active pairing (pair formation `O(A^2)` near
   empty) and a new M_L = active-empty **budding** model (bud formation
   `O(A)` near empty). Assumptions: no global clock/metric/lattice/dimension;
   event-time rates; finite matching capacity one; growth only by local
   events; no spontaneous nucleation beyond baseline infection. Mean-field
   thresholds are candidate `N -> infinity` density closures; exact finite-N
   chains always absorb; near-empty branching approximations are exact only in
   `N -> infinity` with `O(1)` active sites.

3. **Advance, boundary, failure.** Advance: an exact structural classification
   separating linear from quadratic feedback; an exact closed-form threshold
   for M_L including sign/zero-shift conditions; exact finite-N rational
   lifetime contrasts; and counterexamples to candidate monotonicity and
   threshold-invariance claims. Boundary: neutral lines where feedback changes
   finite-N lifetimes without changing the threshold, and harmful feedback
   that raises the threshold and suppresses a static-supercritical regime.
   Failure would be reporting finite-N lifetime growth as infinite survival,
   promoting the ODE to an infinite-volume theorem, or claiming feedback always
   helps/hurts without a sign condition.

4. **Avoiding count/checklist progress.** The target is a mechanism-level
   phase diagram: the order of the feedback term near extinction determines
   whether the invasion threshold moves; quadratic feedback changes
   persistence/metastability only, linear feedback changes invasion itself.
   Checker counts (70 checks), pytest tests (13) and exact rational tables are
   verification scaffolding, not progress measures. No audit loop was run.

5. **Unresolved and redirection.** Unresolved: rigorous infinite-volume local
   version; degree-unbounded or capacity-`m` link formation; proof (or
   counterexample) of M_L positive-equilibrium uniqueness; exact large-N
   large-deviation exponents; matched-cost accounting for bud formation and
   protection. The findings redirect next steps toward **degree/capacity and
   spatial-locality** versions: matching capacity one is not a neutral
   restriction, and the complete-graph linear term is a declared
   specialization, not a geometric claim.

## 1. Two feedback classes on one index

### 1.1 M_L — active-empty budding (linear feedback)

`N` labelled sites. A **bud** is an ordered pair (active parent, inactive
target); buds are site-disjoint (a matching with orientation). Lumped state
`(a,b)`: `a` unpaired active sites, `b` buds, active count `A = a+b`, free
inactive count `N-a-2b >= 0`. Rates in event time (parameters `lam, beta,
gamma, omega, delta_A, delta_B >= 0`, positive where needed):

| event | transition | rate |
|---|---|---|
| baseline infection of free inactive | `(a+1,b)` | `lam * A * (N-a-2b) / N` |
| baseline infection of bud target | `(a+2,b-1)` | `lam * A * b / N` |
| bud formation (unpaired active + free inactive) | `(a-1,b+1)` | `beta * a * (N-a-2b) / N` |
| bud activation (target activates via bud) | `(a+2,b-1)` | `gamma * b` |
| bud dissociation | `(a+1,b-1)` | `omega * b` |
| bud-parent death | `(a,b-1)` | `delta_B * b` |
| unpaired-active death | `(a-1,b)` | `delta_A * a` |

`(0,0)` is absorbing and is the unique closed class for `delta_A, delta_B > 0`.
Bud formation is linear in active count near empty (`~ beta a`) because each
active site pairs with one of `N - O(a)` inactive sites. In contrast, Round-2
F2 active-active pair formation is `beta * a(a-1)/(2N) ~ O(a^2)`.

Exact lumpability by `(a,b)` was verified against the full labelled
micro-network for `N=4,5,6` (76, 312, 1384 micro states; maximum rate mismatch
0; all lumped states covered). Exact micro expected absorption time from one
unpaired active at `N=4` equals the lumped value
`151649217664/21654907625`. The exact finite-N lumped drift equals `N` times
the mean-field ODE drift on every state checked (`N=5,6`, 28 states; maximum
absolute difference 0), unlike F2's quadratic matching where an `O(1/N)`
correction appears.

### 1.2 Mean-field / branching matrix and exact threshold

With `x=a/N`, `z=b/N`, `A=x+z`, `F=1-x-2z`, the candidate density ODE is

```
dx/dt = lam*A*F + 2*lam*A*z - beta*x*F - delta_A*x + (2*gamma+omega)*z
dz/dt = beta*x*F - (gamma+omega+delta_B)*z - lam*A*z.
```

Let `q = gamma + omega + delta_B`. The empty-state Jacobian (also the mean
matrix of the near-empty 2-type branching process with types: unpaired active
`U`, bud parent `B`) is

```
M = [[lam - delta_A - beta,  lam + 2*gamma + omega],
     [beta,                  -q                  ]].
```

`det(M) = -(beta+q) * (lam - lam*)` with

```
lambda* = [delta_A*q + beta*(delta_B - gamma)] / (beta + q).
```

The trace at `lambda*` is strictly negative (verified exact identity:
`lam* - (beta+delta_A+q)` has numerator
`-(beta^2 + beta*q + delta_A*beta + q^2) - beta*(q - (delta_B-gamma)) < 0`),
so the zero eigenvalue crosses at `lambda*` and the branching process is
supercritical iff `lambda > lambda*`. If `beta=q=0` (no bud dynamics) the
formula reduces to `lambda* = delta_A`, the static complete-graph CP threshold.

**Exact threshold-shift classification** (`beta>0`):

```
lambda* - delta_A = beta*(delta_B - delta_A - gamma) / (beta + q)
d lambda* / d beta = q*(delta_B - delta_A - gamma) / (beta + q)^2
```

- lowered threshold iff `delta_B < delta_A + gamma` (transmission and/or
  protection benefit can lower it);
- **neutral line** `delta_B = delta_A + gamma`: `lambda* = delta_A` for all
  `beta>0, omega>=0`;
- raised threshold iff `delta_B > delta_A + gamma` (feedback harms);
- **strictly negative threshold** iff
  `beta*(gamma - delta_B) > delta_A*(delta_B + gamma + omega)`: at `lam=0`,
  `det(M) = (beta+q)*lambda* < 0` and `trace(M) = -(delta_A+beta+q) < 0`,
  so the empty state has one positive and one negative eigenvalue (linearly
  unstable at zero baseline infection);
- **zero-threshold boundary** at equality
  `beta*(gamma - delta_B) = delta_A*(delta_B + gamma + omega)`: `lambda*=0`
  and at `lam=0` the two eigenvalues are `0` and `trace(M)` (strictly negative);
  this is neutral, not linear instability (exact witness below).

**Equality boundary and exact witness.** At the equality boundary above,
`lambda*=0`; at `lam=0` the empty-state Jacobian has `det=0` and
`trace=-(delta_A+beta+q)<0`, so its eigenvalues are `0` and a negative number.
This is a neutral zero eigenvalue, **not** linear instability: the
linearization is inconclusive and nonlinear/center-manifold analysis is
required. For `beta=3, gamma=2, omega=0, delta_A=delta_B=1`, the equality
condition holds (`3*(2-1)=1*(1+2+0)=3`) and the executable empty-state Jacobian
(`jacobian_at(0,0)` equals the branching matrix) is `[[-4,4],[3,-3]]`, with
`trace=-7`, `det=0`, characteristic polynomial `t*(t+7)`, and exact eigenpairs
`0*(1,1)` and `-7*(4,-3)`; eigenvalues are `0,-7`, not a positive eigenvalue.
By contrast, strictly negative `lambda*` gives `det<0` and `trace<0`, hence one
positive and one negative eigenvalue at `lam=0` (linear instability, as in
CE2's `-17/8` example). Exact data: `f5_results.json`
`threshold_boundary_witness`.

On the neutral line, `C = 1+gamma-delta_B = 1-delta_A` (in units `delta_A=1`,
`C=0`): `x'=0` forces `A = 1 - 1/lam` for `lam>1`, the same total active
density as the static CP, while `z` solves a quadratic and the density split
differs. Thus threshold neutrality does not imply identical dynamics.

## 2. Phase diagram and exact parameter studies

All `E1` below are exact rational expected absorption times from one active
site in the finite-N lumped chain; floats are shown for readability. Static CP
columns use the exact complete-graph recurrence (`beta=0` control). Full
fractions are in `f5_results.json`.

| set | parameters (`delta_A=1`) | `lambda*` | regime | ODE equilibrium (diagnostic) | `E1(6)` | `E1(16)` | fixed-CP `E1(16)` | log slope N14->16 |
|---|---|---|---:|---|---:|---:|---:|---:|
| neutral fixed CP | `lam=4/5, beta=10, gamma=0, omega=0, delta_B=1` | `1` | neutral; total `A` exactly fixed CP | none (subcritical) | 1.49584 | 1.70785 | 1.70785 | 0.00741 |
| neutral line gamma>0 | `lam=3/2, beta=10, gamma=2, omega=1, delta_B=3` | `1` | neutral; same `A=1/3` but different split | `x=0.18539,z=0.14795,A=1/3`, stable | 1.26860 | 1.88781 | 4.78740 | 0.03310 |
| zero baseline | `lam=0, beta=10, gamma=5, omega=0, delta_B=1` | `-17/8` | negative threshold (`<0`) | exact `x=17/30,z=17/120,A=17/24`, trace `-85/6`, det `34` | 15.6263 | 2679.65 | 1 | 0.53249 |
| subcritical baseline | `lam=4/5, beta=10, gamma=5, omega=0, delta_B=1` | `-17/8` | negative threshold (`<0`) | `x=0.63213,z=0.12083,A=0.75296`, stable | 26.3461 | 17361.95 | 1.70785 | 0.66752 |
| protection only | `lam=4/5, beta=10, gamma=0, omega=0, delta_B=1/2` | `11/21` | lowered (`<1`) | `x=0.03964,z=0.24975,A=0.28939`, stable | 3.90186 | 7.90247 | 1.70785 | 0.05774 |
| harmful feedback | `lam=2, beta=10, gamma=1, omega=0, delta_B=5` | `23/8` | raised (`>1`) | none admissible; empty stable (trace `-15`, det `14`) | 0.53590 | 0.51709 | 16.5675 | -0.00082 |

Key phase-diagram classes:

1. **Static CP (no feedback).** One continuous transcritical threshold
   `lam=delta_A`; subcritical expected lifetimes bounded, critical
   `Theta(log N)`, supercritical exponential in `N` (F1 reference ledger).
2. **Quadratic active-active pairing (F2/M_Q).** Exact Jacobian at empty is
   upper triangular with eigenvalues `lam/delta_A - 1` and
   `-(omega+2*delta_D)/delta_A`; threshold `lambda=1` for all `beta, omega,
   delta_D`. Quadratic pairing cannot shift the linear invasion threshold.
   It does create a saddle-node persistence threshold `lambda_SN<1` and
   bistability/hysteresis for `kappa=(omega+2*delta_D)/beta < 1 - delta_D/delta_A`
   (exact F2 parametrization re-verified symbolically here:
   `kappa_SN=(1-delta)/[(1+u)(1+3u+2*delta*u^2)]`,
   `lambda_SN=(1+3u+2*delta*u^2)/[(1+u)(1+2u)]`, tricritical
   `lambda=1,kappa=1-delta`, density jump
   `(1-delta)-sqrt(kappa(1-delta))`). F2's exact finite-N tables N=6..16 show
   exponential-scale lifetimes in the subcritical `lambda=4/5` and critical
   `lambda=1` regimes; these are metastability, not sharp finite-N transitions.
3. **Linear active-empty budding (M_L).** Threshold moves exactly as
   classified above. In the explored parameter domain, the positive ODE
   equilibrium appears **unique** (a 546-point deterministic float grid scan
   found at most one admissible positive equilibrium in every one of 393
   equilibrium-bearing parameter combinations, with no multiplicity example),
   and all four reported positive table equilibria have stable exact/diagnostic
   Jacobian signs. **This is diagnostic, not a uniqueness proof**; no bistability was
   found for M_L, in contrast to F2's exact mean-field bistability. The
   positive branch appears continuously from `A=0` at `lambda*` in the table
   cases (not proved generally).
4. **Neutral lines.** `delta_B=delta_A+gamma` is an exact threshold-neutral
   line. The special subcase `delta_B=delta_A, gamma=omega=0` makes total
   active `A` an exactly closed fixed-CP birth-death chain for every `beta`;
   checked exactly from all states at N=6,8,10 (16/25/36 states, 0 mismatches).
   The `gamma>0` neutral-line example has `lambda*=1` yet `E1(16)=1.88781`
   versus fixed CP `4.78740`, showing that equal thresholds do not imply equal
   finite-N survival or density partition.

## 3. Exact finite-state checks and counterexamples

Structural exact checks (`f5_results.json` `structural_checks`):

- **Lumpability:** micro-to-lumped rate aggregation exact for N=4,5,6.
- **Micro exact absorption:** N=4 micro `E1` equals lumped exact
  `151649217664/21654907625`.
- **Drift:** exact equality `E[drift] = N * f(a/N,b/N)` on all 28 states for
  N=5,6 (max difference 0).
- **Neutral control:** `E[(a,b)] = fixed_CP_E[a+b]/delta_A` exactly for all
  states N=6,8,10.
- **`beta=0` reduction:** from `(a,0)` at N=6, all `a` match exact fixed CP.
- **Absorption:** every lumped state for N=4,5,6 reaches `(0,0)` (finite
  chains absorb a.s. for positive death rates).
- **F2 recap identities:** symbolic determinant/trace, neutral total-active
  drift, saddle-node and jump identities all verified.
- **Threshold-boundary witness:** at the `lambda*=0` equality point
  `beta=3,gamma=2,omega=0,delta_A=delta_B=1`, the executable empty-state
  Jacobian is `[[-4,4],[3,-3]]` (equals the branching matrix), with trace `-7`,
  det `0`, exact eigenvalues `0,-7` and eigenpairs `0*(1,1)`, `-7*(4,-3)`.
  Neutral zero eigenvalue, not linearly unstable; recorded in
  `f5_results.json` `threshold_boundary_witness`.

Counterexamples and boundary records:

1. **CE1 — feedback does not have to move the invasion threshold.** Quadratic
   active-active pairing leaves `lambda=1` for all `beta,omega,delta_D`;
   neutral budding lines also leave `lambda*=delta_A`.
2. **CE2 — zero baseline infection can still sustain positive mean-field
   density.** `lam=0, beta=10, gamma=5, omega=0, delta_A=delta_B=1` has
   `lambda*=-17/8` and exact positive equilibrium `(x,z)=(17/30,17/120)`,
   `A=17/24`, Jacobian trace `-85/6<0`, det `34>0`. Exact finite-N `E1` grows
   from 15.6263 (N=6) to 2679.65 (N=16), while fixed CP `E1=1` exactly for all
   N. This is not infinite survival: every finite chain absorbs a.s.
3. **CE3 — feedback can raise the threshold and suppress a static-supercritical
   regime.** `delta_A=1,delta_B=5,gamma=1,omega=0,beta=10` gives
   `lambda*=23/8=2.875>1`; at `lam=2` the M_L empty state is stable
   (`trace=-15`, `det=14`) and no admissible positive ODE equilibrium exists,
   whereas fixed CP at `c=2` is supercritical. Exact `E1` decreases from
   0.53590 (N=6) to 0.51709 (N=16) while fixed CP `E1` increases from 3.50823
   to 16.5675.
4. **CE4 — same linear threshold, different finite-N behaviour.** The neutral
   line with `gamma=2, omega=1, delta_B=3` has `lambda*=1` but
   `E1(16)=1.88781` versus fixed CP `4.78740` at `lam=3/2`.
5. **CE5 — no sharp finite-N transition.** Every finite labelled/lumped chain
   with positive death rates has unique absorbing `(0,0)` and finite rational
   expected absorption times; mean-field bistability or a threshold is a
   metastability/crossover prediction, not a finite-N phase transition.

## 4. Branching approximation and scope of transfer

Near empty, the M_L linearization is the mean matrix `M` of a 2-type branching
process (types `U` unpaired active, `B` bud parent): `U -> 2U` (baseline
infection) at rate `lam`; `U -> B` (bud formation) at rate `beta`; `U -> empty`
at rate `delta_A`; `B -> B+U` at rate `lam`; `B -> 2U` (bud activation) at
rate `gamma`; `B -> U` (dissociation) at rate `omega`; `B -> empty` at rate
`delta_B`. Supercriticality is `spectral_abscissa(M) > 0`, equivalent to
`lambda > lambda*` (zero crossing). This branching approximation is exact only
in the `N -> infinity` limit with `O(1)` active sites, before depletion
factors `(N-a-2b)/N` and quadratic `O(A^2)` terms matter. Finite matching
capacity creates dependencies: Lashari & Trapman (2018) show for dynamic
partnership networks that naive branching approximations at capacity `n=1`
can be non-exact, while the unbounded-capacity approximation becomes
asymptotically exact as population grows. The present exact lumped finite-N
absorption computations are therefore the authoritative finite-size evidence,
not the branching approximation.

**Where feedback changes contact-process behaviour (summary).**

- *Quadratic* (`O(A^2)`) active-active feedback: invasion threshold invariant
  at the static CP value; can create a separate stable macroscopic branch
  (saddle-node/bistability) and change lifetimes from bounded/logarithmic to
  exponential-scale, but cannot let an infinitesimal seed invade below the
  static threshold.
- *Linear* (`O(A)`) active-substrate feedback: shifts the linear invasion
  threshold itself; can lower it (protection-only or transmission), leave it
  neutral on a codimension-one line, raise it (harmful death cost), or drive it
  strictly negative (where a positive mean-field equilibrium at `lam=0` is
  possible, e.g. CE2; at the equality boundary `lambda*=0` the linearization
  is neutral and nonlinear analysis is required).
- The sign of the threshold shift is the exact sign of
  `delta_B - delta_A - gamma`, not the mere presence of connectivity feedback.

## 5. Literature evidence and prior-art separation

Labels: **full text** = primary content fetched and read; **abstract/metadata**
= only abstract/metadata fetched here (prior full-read ledgers noted).

- **Gross, Dommar D'Lima & Blasius (2006),** "Epidemic dynamics on an adaptive
  network," *Phys. Rev. Lett.* 96:208701, DOI 10.1103/PhysRevLett.96.208701;
  arXiv:q-bio/0512037v2. **Full text read** (arXiv HTML v2). Eq. (1) gives
  `p* = w/[<k>(1-exp(-w/r))]`; pair-approximation Eqs. (2)-(4); without
  rewiring one continuous transition; with rewiring a transcritical invasion
  threshold, a lower saddle-node persistence threshold, bistability/hysteresis
  and first-order transitions (Hopf/limit cycles at high `w`). Prior art for
  adaptive-network first-order/bistable phase diagrams; mechanism is
  susceptible rewiring with pair closure, not exact lumpable matching/budding.
  No theorem transferred.
- **Linker & Remenik (2020),** "The contact process with dynamic edges on Z,"
  *Electron. J. Probab.* 25, paper 80, DOI 10.1214/20-EJP480;
  arXiv:1905.02641v3. **Abstract/metadata fetched here; full-read ledger in
  Round-2 F1.** State-independent edge dynamics can immunise (small edge speed
  or sparse edge density) or approximate rescaled static CP; dynamic
  connectivity has no universal sign. Edges are state-independent transmission
  routes, not active-site-generated buds.
- **Schapira & Valesin (2023),** "The contact process on dynamic regular
  graphs: monotonicity and subcritical phase," arXiv:2309.17040v1.
  **Abstract/metadata fetched here; theorem statements via Round-2 F1 ledger.**
  State-independent edge switching on dynamic random `d`-regular graphs:
  critical value strictly decreasing in switching speed `v`, subcritical
  exponential tail, logarithmic extinction from all infected. Not
  active-site-created maintenance links.
- **Lashari & Trapman (2018),** "Branching process approach for epidemics in
  dynamic partnership network," *J. Math. Biol.* 76(1-2):265-294,
  DOI 10.1007/s00285-017-1147-0 (PMC5754507). **Full text read** (PMC HTML
  through Sections 1-3); author/volume/page metadata checked via Crossref.
  Dynamic partnership network with maximal partner capacity `n`; branching
  approximations can fail due to dependencies at `n=1`; asymptotically exact
  for unbounded capacity as population grows. Supports the explicit near-empty
  branching assumptions and the warning that finite-capacity matching adds
  dependencies; their SI `R0` formulas are not used.
- **Fernley, Mörters & Ortgiese (2023/2025),** "The contact process on a graph
  adapting to the infection," arXiv:2312.06251v1 (SPA 183:104596, 2025).
  **Abstract/metadata fetched here; full-read ledger in Round-2 F1/F2.**
  Negative adaptive rewiring in infected neighbourhoods shifts the phase
  transition and breaks monotonicity/self-duality; Galton-Watson/evolving
  forest approximation. Mechanism differs from positive bud protection.
- **Internal:** Round-2 F2 note/results (quadratic pairing model, exact
  finite-N tables, saddle-node formulas), F1 reference ledger, F3 persistence
  notion ledger. No external priority claim is made for the elementary
  threshold algebra or for feedback-induced bistability; the contribution is
  the exact model comparison, sign classification, exact finite-state checks
  and boundary counterexamples.

## 6. Residual risks and open directions

- Mean-field ODE and branching thresholds are not infinite-volume local
  theorems; finite-N chains all absorb a.s. No asymptotic exponent beyond
  finite-N exact slopes is proved.
- M_L positive-equilibrium uniqueness is supported by exact checks of six
  parameter sets and a 546-point diagnostic scan only; not proved. The scan is
  floating point and excludes the singular `C=0` line.
- Matching capacity one and complete-graph interaction are strong declared
  specializations. A formal linearization with `m` bud slots replaces
  `beta -> m*beta` and gives `lambda*_m -> delta_B - gamma` as `m -> infinity`
  (recorded as scope-limited algebra in `f5_results.json`); full nonlinear
  capacity-`m` dynamics is not implemented or lumped by `(a,b)`. Degree and
  locality likely change the quantitative phase diagram.
- No cost is charged for bud formation/maintenance; protection benefit is an
  assumed rate difference, not a resource tradeoff.
- The F2 recap uses F2's model and exact tables; F5 re-verified its symbolic
  threshold/saddle-node identities but did not rerun F2's full finite-N
  numerics.
- No Lean formalization, physical/quantum/gravity lift, agency or evolutionary
  selection claim is made.

## Report (<=200 words)

We compared two exactly specified active-connectivity maintenance networks on a
declared complete-graph index. Round-2 quadratic active-active pairing leaves
the linear invasion threshold at the static contact-process value `lambda=1`
but adds mean-field bistability. A new active-empty budding model has bud
formation linear in active density near extinction; its exact empty-state
Jacobian/branching threshold is
`lambda* = (delta_A*q + beta*(delta_B-gamma))/(beta+q)`, `q=gamma+omega+delta_B`.
The shift sign is exactly `sign(delta_B-delta_A-gamma)`: feedback lowers the
threshold, is neutral on `delta_B=delta_A+gamma`, raises it when harmful, and
can drive it strictly negative (positive mean-field density at zero baseline
infection). At the `lambda*=0` equality boundary the `lam=0` Jacobian has
eigenvalues `0` and `-7` for the exact `beta=3,gamma=2,omega=0,delta_A=delta_B=1`
witness: neutral, not linearly unstable. Exact lumpability (N=4-6 labelled
micro networks), exact rational finite-N absorption times (N=6-16), exact
drift equality and neutral controls support the phase diagram. Counterexamples
show feedback can raise the threshold and suppress static-supercritical
survival, and that equal thresholds need not imply equal finite-N lifetimes.
All finite chains absorb a.s.; ODE thresholds remain candidate asymptotics,
and pressure/degree-unbounded/local versions remain open.
