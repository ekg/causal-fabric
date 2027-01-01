# A7 — Exact and interval-certified quasi-stationary quantities and lifetime bounds

**Program:** Spontaneous Organization Round 3, Program A7 (QSD exact bounds,
under `a_extinction_scaling/qsd/`).
**Governing vision:** `DIRECTION.md`; scope:
`notes/spontaneous_organization/round3/orientation.md`.
**Artifacts:** `experiments/spontaneous_organization/round3/a_extinction_scaling/qsd/`.
No physical, quantum, gravitational, agency or evolutionary-selection claim is
made. No novelty is claimed for standard finite-chain QSD theory; the
contribution is exact/symbolic and interval-certified computation for the
declared small symmetric self-maintenance models, with explicit exact-vs-numeric
status and counterexample boundaries.

## Report (≤200 words)

Round 3 A7 supplies exact, symbolic and interval-certified quasi-stationary
quantities for small symmetric self-maintenance models, complementing
Round-2 A4's numerical-only QSD diagnostic. For the count-lumped CTMC families
`D, R, C, B` (`n <= 6`), exact integer characteristic polynomials, irreducible
minimal polynomials, QSD weights/moments in `Q(lambda)`, rational
Sturm-certified root intervals, spectral gaps and rational enclosures of
`1/lambda1`, weights, variance and QSD survival are computed; all 72 instances
pass exact normalisation and eigenvector-residual checks. Exact all-`n`
results: `D_n` has `lambda1=1` and QSD `delta_1`; infinite `R(1/2)` has
geometric QSD `2^{-k}` with decay `1/2`; UES critical renewal has
`det(rI-P)=2^{1-n}T_n(r)`, so `rho1=cos(pi/(2n))` and QSD mean event lifetime
`1/(1-cos(pi/(2n))) ~ 8n^2/pi^2`. For all 102 count-lumped QSD records
and three Lane-C register worlds `K3 L1/L2, C4 L1`, exact rational `E_i`
certify `min_i E_i <= QSD lifetime <= max_i E_i` (register worlds via
exact orbit-quotient `E_i` and rational Collatz-Wielandt brackets). Exact
small-`n` values are compared with labelled asymptotic scaling classes:
`R(1)` CTMC `1/lambda1 ~ 0.691660 n` (formal Bessel `j_{0,1}^2/4`), `C(1)`
`lambda1 ~ 1.111278/sqrt(n)` (numeric ODE shooting, DL diffusion limit),
`C(2), R(2)` exponential, `B(2), B(3)` polynomial constants numeric only. No
brute force for `n >= 7`; no physical claim.

---

## Orientation record (`AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? A7 isolates the exact quantitative slice: what the
   long-lived conditional (quasi-stationary) organization is, what lifetime
   bounds it implies beyond existential reachability, and how exact
   small-model values compare with claimed asymptotic scaling classes.
2. **Alternatives and assumptions.** Apparent QSD persistence can depend on
   (i) the declared process measure (rate-weighted holding times vs UES event
   count); (ii) finiteness, irreducibility and reducibility of the transient
   chain; (iii) initial condition vs QSD conditioning; (iv) supplied basal
   repair; (v) finite-`n` metastability read as an asymptotic law; and (vi)
   numerical eigenvalues/eigenvectors treated as exact. We declare explicit
   rate conventions, measures, initial-condition comparison and exact vs
   numeric status; no global clock, lattice, metric or physical substrate is
   assumed.
3. **Advance, boundary, failure.** Advance is exact/symbolic and
   interval-certified QSD quantities and lifetime bounds for declared small
   models, including exact all-`n` formulas (`D_n`; infinite `R(1/2)`; UES
   critical renewal `R_n(1)`), exact rational/algebraic small-`n` QSDs and a
   certified bracket theorem. Boundary results: UES pure decay and `n=1` have
   no QSD; finite exponential lifetimes are metastability; QSD lifetime and
   spectral-gap/relaxation timescales differ (`D_n` gap `1` vs `log n`
   convergence); CTMC vs UES scaling classes differ dramatically. Failure
   would be a numerical diagnostic presented as exact, a QSD existence claim
   without conditioning/irreducibility, or an unlabelled asymptotic
   extrapolation.
4. **Avoiding count/checklist progress.** Counts of checks, models and
   tamper-style gates are scaffolding. The conceptual content is the exact
   QSD structure, the exact lifetime-bracket argument, the measure/conditioning
   separation, and the honest exact-vs-asymptotic boundary map.
5. **Unresolved and redirection.** Exact all-`n` CTMC QSD for critical
   `R_n(1)` and critical `C_n(1)` remains without closed form; `B_n(m)`
   asymptotic constants are numeric only; register-world QSD probabilities are
   not certified; finite `n <= 6` exact tables do not establish asymptotic
   laws. Larger-`n` numerics and ODE constants are diagnostics only. No
   physical/quantum/gravity lift is claimed.

---

## 1. Declared models and measures

Count-lumped symmetric families on active counts `k in {1,...,n}` with `0`
absorbing, identical to Round-2 A4 (`models.py`); `b_n = 0` at the top state:

| Family | birth `b_k` (`1 <= k < n`) | death `d_k` | interpretation |
|---|---|---|---|
| `D_n` | `0` | `k` | uniform active-node decay only |
| `R_n(rho)` | `rho*k` | `k` | per-capita pathway renewal/repair |
| `C_n(c)` | `c*k*(n-k)/n` | `k` | complete-graph pathway conduct / SIS |
| `B_n(m)` | `k+m` | `k` | critical renewal + `m` supplied basal channels |

Parameter instances studied exactly: `rho in {1/2, 1, 3/2, 2}`,
`c in {1/2, 1, 3/2, 2}`, `m in {1,2,3}`, and `D_n`, all with `n = 1..6`
(72 CTMC records). `C_n(c)` with `c` the basic reproduction ratio is exactly
the closed SIS model of Nåsell (1996, §2, eqs. (2.3), p. 898) and the
birth-death example of van Doorn & Pollett (2011, p. 43, with recovery rate
`e=1`). Two **declared process measures** are kept separate:

* **rate-weighted CTMC**: transient generator `Q` on states `1..n`, with rates
  `b_k, d_k`; duration is the sum of independent exponential holding times of
  the declared rates (a declared process measure, not a physical clock);
* **UES event count**: the embedded discrete-time chain with
  `P_{k,k+1}=b_k/(b_k+d_k)`, `P_{k,k-1}=d_k/(b_k+d_k)` and
  `P_{n,n-1}=1`. For integer rate/channel counts `(b_k,d_k)` this is literal
  uniform enabled-event selection; exact UES work uses only the integer-rate
  instances `R(1), R(2), C(1), C(2), B(1), B(2)` and `D_n` boundary controls
  (`n=2..6`, 30 QSD records).

By convention, `n=1` has `b_1=0, d_1=1` (only decay enabled). Exact symbolic
work stops at `n=6`. Larger-`n` values are explicitly labelled numeric
tridiagonal eigen-diagnostics (`O(n)` time; no state-space enumeration); no
brute force is performed for `n >= 7`.

---

## 2. Exact finite birth-death QSD machinery

For a transient birth-death chain on `1..n` with generator `Q` (row
convention), let `D_k(x) = det(Q_k + x I_k)` for the leading `k`-state block.
Then `D_0=1`, `D_1=x-(b_1+d_1)` and

```
D_k(x) = (x - (b_k+d_k)) D_{k-1}(x) - b_{k-1} d_k D_{k-2}(x),
```

with `b_n=0` at `k=n`. The characteristic polynomial is `D_n(x)`; all roots
are real and (for our CTMC models) strictly positive and simple (the matrix is
symmetrizable by the reversible weight `pi_k = prod_{i<k} b_i/d_{i+1}`; the
finite transient generator has a simple Perron root `-lambda_1` with positive
left/right eigenvectors). Define

```
P_1(x) = 1,
P_k(x) = (-1)^{k-1} D_{k-1}(x) / prod_{j=2}^k d_j     (k >= 2).
```

Then `(Q^T + x I) P(x) = 0 mod D_n(x)`, the principal root `lambda_1` is the
smallest zero of `D_n`, and the QSD is

```
pi_k = P_k(lambda_1) / sum_j P_j(lambda_1) > 0.
```

This is the finite version of the Karlin-McGregor / van Doorn-Pollett QSD
formula `u_i(x)=x pi_i Q_{i-1}(x)/a_1` (van Doorn & Pollett 2011, Theorem 14,
p. 30; van Doorn 1991, Theorem 3.2, p. 690). For UES, `det(rI-P_T)` is
computed exactly (sympy rational determinant) and left-eigenvector polynomials
`V_k(r)` are built by the zero-diagonal tridiagonal recurrence
`V_{j+1}=(r V_j - P_{j-1,j}V_{j-1})/P_{j+1,j}`.

**Exact algebraic representation.** All exact QSD computations use
`Fraction`/sympy rational arithmetic. For each record the algorithm:

1. isolates all real roots with rational intervals (`sympy.Poly.intervals`,
   width `<= 2^{-44}`) and independently certifies the principal and second
   intervals with a Fraction Sturm chain (square-free check, sign change, root
   count, and no smaller positive root for CTMC / no larger root in `(0,1)`
   for UES);
2. factors the characteristic polynomial over `Q` and identifies the
   irreducible factor `f` containing the principal root (verified by exact
   root count);
3. computes exact QSD weights `w_k(x) in Q[x]/(f)` by inverting
   `S(x)=sum_k P_k(x)` modulo `f`, and reduces weights, moments
   `m_r(x)=sum_k (k+1)^r w_k(x)` and variance `m_2 - m_1^2` modulo `f`;
4. verifies exactly modulo `f` that `sum_k w_k = 1`, that
   `sum_i w_i Q_{ij} + x w_j = 0` (CTMC) or `sum_i w_i P_{ij} - x w_j = 0`
   (UES) for every state `j`, and that the reduced moments agree with the
   direct sums;
5. evaluates guaranteed rational interval enclosures from the exact
   representative polynomial on the isolating interval (exact rational
   interval arithmetic; no floating point is load-bearing);
6. for rational principal roots uses exact `Fraction` weights/moments and
   exact rational residuals directly.

**Theorem (exact lifetime bracket).** Let a finite transient chain have
principal QSD `pi` with decay parameter `alpha > 0` (CTMC `alpha=lambda_1`;
UES decay factor `rho_1` gives `alpha = 1-rho_1` in discrete steps), and let
`E_i` be the expected absorption time from state `i`. Then

```
E_pi[T] = sum_i pi_i E_i = 1/alpha,
so        min_i E_i <= 1/alpha <= max_i E_i.
```

*Proof.* Conditioned on initial law `pi`, the survival probability is exactly
`e^{-lambda_1 t}` (CTMC; van Doorn & Pollett 2011, Corollary 2, p. 12;
Nåsell 1996 eq. (4.4), p. 905) or `rho_1^t` (UES). Integrating/summing gives
`E_pi[T]=1/alpha`, and since `pi` is a probability vector this is a convex
combination of the `E_i`, hence lies between their minimum and maximum. This
argument requires only finite expectation, not irreducibility/uniqueness of
the QSD. ∎

The exact `E_i` are computed by the first-step recurrence (CTMC
`u_n=1/d_n`, `u_k=1/d_k+(b_k/d_k)u_{k+1}`, `E_i=sum_{k<=i}u_k`; UES exact
linear solve `(I-P_T)E=1`). For all 72 CTMC and 30 UES records, the bracket is
verified against the certified principal interval (`min E <= life_lower` and
`life_upper <= max E` with exact Fractions). Exact spectral-gap intervals
`lambda_2-lambda_1` are also stored for CTMC (`n>=2`), relevant to the rate of
convergence to the QSD (van Doorn 1991, Theorem 5, p. 696: decay parameter of
the conditioned process equals `xi_2-xi_1`; Darroch & Seneta 1965, pp. 92-93,
for the discrete-time `|p_2|/p_1` ratio).

---

## 3. Exact all-`n` propositions and exact algebraic examples

### 3.1 Pure decay `D_n` (exact all `n`)

`D_n`: `b_k=0`, `d_k=k`. `Q` is diagonal with eigenvalues `-1,...,-n`, so
`lambda_1=1`, `D_n(x)=prod_{k=1}^n (x-k)`, `P_1=1` and `P_k(1)=0` for
`k>=2`. Hence exactly for every `n`:

```
QSD = delta_{k=1},  mean active = 1,  variance = 0,
spectral gap = lambda_2 - lambda_1 = 1  (n>=2),
E_i^{CTMC} = H_i  (in particular E_1=1, E_n=H_n=ln n+gamma+O(1/n)),
E_i^{UES} = i  (deterministic one-node decay per event; E_1=1, E_n=n).
```

The exact CTMC conditional law from all-active is

```
P(k active at t | T>t) = C(n,k) e^{-kt}(1-e^{-t})^{n-k} / [1-(1-e^{-t})^n],
```

which converges to `delta_1`; exact convergence requires `e^{-t} << 1/n`, i.e.
time `log n`, even though the spectral gap is `1`. This is a sharp
counterexample to reading the inverse spectral gap alone as a uniform mixing
time. **UES boundary:** for `D_n` under event count, `P_T` is strictly lower
triangular (nilpotent, spectral radius `0`, reducible); conditioned on
survival the state moves deterministically `n, n-1, ..., 1`, so **no QSD
exists** (also for every family at `n=1`, where absorption takes one event).
This contrasts with the CTMC, where waiting times make `delta_1` a genuine QSD.

### 3.2 Infinite subcritical linear birth-death `R_inf(1/2)` (exact)

For `b_k=rho*k`, `d_k=k` on `k>=1` with `0<rho<1`, `u_k=(1-rho)rho^{k-1}`
satisfies `u^T Q=-(1-rho)u^T` exactly. For `rho=1/2`, `u_k=2^{-k}` (geometric,
normalised), so decay rate is `1/2`, QSD mean active is `2`, and the spectral
gap is `1/2` (van Doorn 1991, §6 eqs. (6.1)-(6.3), pp. 697-698:
`xi_1=mu-lambda`, `xi_2=2(mu-lambda)`; Liu & Zhang 2011 eqs. (29), (31),
pp. 30-31). The substitution is verified symbolically for `k=1..10` in
`special_exact_propositions`. The `x=0` left eigenvector `v_k=1/k` is also
exact (`v^T Q=0`) but is not normalisable (`sum 1/k = infinity`); it is a
`sigma`-finite stationary measure, not a QSD. Finite-`n` `R_n(1/2)` QSDs
approach this geometric law; exact `n<=6` values are in the tables/JSON and
numeric `n=64` gives `lambda_1=0.499999999999989..., 1/lambda_1=2` to display
precision (numeric diagnostic only).

### 3.3 UES critical renewal `R_n(1)` (exact all `n>=2`)

For UES `R_n(1)` (`b_k=d_k=k` for `k<n`, `b_n=0`, `d_n=n`), the transient
matrix `P_T` has `P_{k,k+1}=1/2` (`k<n`), `P_{k,k-1}=1/2` (`2<=k<=n-1`),
`P_{n,n-1}=1`, `P_{1,0}=1/2`. Direct recurrence gives

```
det(r I - P_T) = 2^{1-n} T_n(r),   T_n Chebyshev first kind,
```

verified symbolically for `n=2..10`. Therefore the Perron root is the largest
zero of `T_n`:

```
rho_1 = cos(pi/(2n)).
```

The left eigenvector weights follow from `U_m` (Chebyshev second kind):
`w_1=1`, `w_j=U_{j-1}(rho_1)` for `2<=j<=n-1`, and
`w_n=1/(2 sin(pi/(2n)))`, normalised by `sum_j w_j` (boundary condition
`2r^2 U_{n-2}(r)-r U_{n-3}(r)-U_{n-2}(r)=T_n(r)=0`, verified symbolically).
The QSD mean **event-count** lifetime is exact:

```
E_pi[T] = 1/(1-cos(pi/(2n))) ~ 8 n^2 / pi^2  (0.810569... n^2).
```

Exact expected UES event times are `E_i=i(2n-i)` (verified against exact
linear solve for `n<=6`), so `E_1=2n-1` (matching Round-2 A4's `N_1=2n-1`) and
`E_n=n^2`, and the bracket holds exactly. Exact rational/radical examples:
`n=2: rho=sqrt(2)/2`, weights `(2-2rho, 2rho-1)`, lifetime `2+sqrt(2)`;
`n=3: rho=sqrt(3)/2`, weights `(2-sqrt(3), 2sqrt(3)-3, 2-sqrt(3))`, mean
active `2`, lifetime `4+2sqrt(3)`. This exact all-`n` formula is proved
directly here; it is a standard finite reflected-random-walk eigenvector
calculation and no novelty is claimed (the general QSD eigenvector
characterisation is from Darroch-Seneta / van Doorn-Pollett; a primary source
for this exact UES formula was not located before time-boxing).

### 3.4 Exact algebraic small-`n` QSDs (CTMC)

Selected exact algebraic records (all are verified modulo minimal polynomial;
the full table is in `data/results.json`):

| model,n | minimal polynomial `f` for `lambda1` | `lambda1` (radical if deg<=2) | exact QSD weights | exact mean / variance |
|---|---|---|---|---|
| `R(1),2` | `λ^2 - 4λ + 2` | `2 - sqrt(2)` | `(λ, 1-λ)` | mean `2-λ=sqrt(2)`; var `2-3λ=3sqrt(2)-4` |
| `R(1),3` | `λ^3 - 9λ^2 + 18λ - 6` | root in interval | `(λ, -λ^2/2+λ, λ^2/2-2λ+1)` | mean `λ^2/2-3λ+3`; var `7λ^2/4-10λ+9/2` |
| `R(1/2),3` | `2λ^2 - 11λ + 6` | `(11-sqrt(73))/4` | `(λ, 3/2-2λ, λ-1/2)` | mean `3/2` exact; var `2λ-3/4` |
| `C(1),2` | `2λ^2 - 7λ + 4` | `(7-sqrt(17))/4` | `(λ, 1-λ)` | mean `(1+sqrt(17))/4`; var `2-5λ/2` |
| `C(1),3` | `9λ^3 - 66λ^2 + 127λ - 54` | root in interval | `(λ, -λ^2/2+5λ/6, λ^2/2-11λ/6+1)` | mean `λ^2/2-17λ/6+3` |
| `B(1),3` | `λ^2 - 8λ + 2` | `4 - sqrt(14)` | `(λ, 1-5λ/2, 3λ/2)` | mean `2+λ/2`; var `λ/2+1/2` |
| `R(2),3` | `λ^2 - 9λ + 2` | `(9-sqrt(73))/2` | `(λ, 1-3λ, 2λ)` | mean `2+λ`; var `2-6λ` |
| `R(3/2),2` | `λ - 1/2` | `1/2` | `(1/2, 1/2)` | mean `3/2`; var `1/4` |

The `C(1),2` row exactly reproduces Nåsell's (1996, p. 900) explicit `N=2`
solution `q_1=(T+6-sqrt(T^2+12T+4))/4` at `T=1, mu=1`: `lambda_1=q_1=(7-sqrt(17))/4`,
and QSD extinction time `1/lambda_1` matches his eq. (4.4), p. 905. The
`R(3/2),2` row is an exact rational QSD (a rarity among these families).

---

## 4. Interval-certified small-`n` results (`n <= 6`)

The full exact/interval table for all 72 CTMC and 30 UES records is in
`data/results.json`. All numbers below are certified enclosures; maximum interval
widths across the 102 records are `5.7e-14` for the principal root,
`1.4e-9` for the QSD mean lifetime, `1.4e-11` for weights/mean, `4.7e-10`
for variance and `1.2e-13` for the CTMC spectral gap (exact rational endpoints
in JSON); decimals are rounded midpoints for readability only. `E_1, E_n` are
exact rationals (displayed as decimals). `gap = lambda_2-lambda_1` is exact
certified interval for CTMC.

### CTMC at `n=4` (representative; exact n=1..6 in JSON)

| model | `lambda1` | `1/lambda1` | QSD mean active | `E_1` | `E_n` | gap |
|---|---:|---:|---:|---:|---:|---:|
| `D` | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 2.083333 | 1.000000 |
| `R(1/2)` | 0.563230 | 1.775474 | 1.662285 | 1.364583 | 2.802083 | 1.068485 |
| `R(1)` | 0.322548 | 3.100317 | 2.267195 | 2.083333 | 4.000000 | 1.423213 |
| `R(3/2)` | 0.196624 | 5.085847 | 2.692966 | 3.343750 | 5.864583 | 1.777521 |
| `R(2)` | 0.126460 | 7.907649 | 2.985811 | 5.333333 | 8.583333 | 2.136971 |
| `C(1/2)` | 0.704445 | 1.419558 | 1.360992 | 1.221680 | 2.427409 | 1.203428 |
| `C(1)` | 0.517575 | 1.932087 | 1.674884 | 1.523438 | 2.867188 | 1.428087 |
| `C(3/2)` | 0.391769 | 2.552523 | 1.940817 | 1.922852 | 3.420247 | 1.641229 |
| `C(2)` | 0.303190 | 3.298261 | 2.165597 | 2.437500 | 4.104167 | 1.846716 |
| `B(1)` | 0.175607 | 5.694523 | 2.695462 | 4.000000 | 6.416667 | 2.024497 |
| `B(2)` | 0.106400 | 9.398529 | 2.965992 | 7.000000 | 10.000000 | 2.572784 |
| `B(3)` | 0.069026 | 14.487253 | 3.151412 | 11.333333 | 15.000000 | 3.125443 |

Selected `n=6` values showing the trend: `R(1/2)`: `lambda1=0.520686`,
`1/lambda1=1.920544`, mean `1.857798`, `E1=1.382292`, `En=3.517708`,
gap `0.764742`; `R(1)`: `lambda1=0.222847`, `1/lambda1=4.487392`, mean
`3.126852`, `E1=2.45`, `En=6`, gap `0.966085`; `C(1)`: `lambda1=0.426690`,
`1/lambda1=2.343622`, mean `1.976438`, `E1=1.692387`, `En=3.739918`;
`C(2)`: `lambda1=0.186741`, `1/lambda1=5.355005`, mean `2.908633`;
`B(2)`: `lambda1=0.050203`, `1/lambda1=19.918982`, mean `4.293955`,
`E1=13.5`, `En=21`; `B(3)`: `lambda1=0.026613`, `1/lambda1=37.575833`,
mean `4.622563`, `E1=27.666667`, `En=38.5`.

All 72 CTMC and 30 UES lifetime brackets are certified. Example exact check:
`R(1),4` has certified `1/lambda1 in [3.1003167351158027,
3.100316735116229]`, while `E_1=25/12=2.083333...` and `E_4=4`, satisfying
`E_1 <= 1/lambda1 <= E_4` with room to spare. The variance intervals are
strictly positive in every nontrivial record.

### UES at `n=4` (representative; exact n=2..6 in JSON)

| model | `rho1` | `1/(1-rho1)` | QSD mean active | `E_1` | `E_n` |
|---|---:|---:|---:|---:|---:|
| `R(1)` | 0.923880 | 13.137071 | 2.613126 | 7 | 16 |
| `R(2)` | 0.977841 | 45.127706 | 2.971413 | 29 | 48 |
| `C(1)` | 0.816497 | 5.449490 | 2.020621 | 3.4375 | 8.1875 |
| `C(2)` | 0.921337 | 12.712457 | 2.361463 | 8.5 | 15.5 |
| `B(1)` | 0.965238 | 28.766752 | 2.779273 | 19 | 31.666667 |
| `B(2)` | 0.981170 | 53.107745 | 2.901209 | 39 | 56 |

Exact UES algebraic examples: `R(1),2`: `rho=sqrt(2)/2`, weights
`(2-2rho,2rho-1)`, mean `sqrt(2)`, lifetime `2+sqrt(2)`; `R(1),3`:
`rho=sqrt(3)/2`, weights `(2-sqrt(3), 2sqrt(3)-3, 2-sqrt(3))`, mean `2`,
lifetime `4+2sqrt(3)`; `C(1),4`: `rho=sqrt(6)/3`, lifetime `3+sqrt(6)`,
mean `1+5rho/4`; `R(2),3`: `rho=2sqrt(2)/3`, lifetime `9+6sqrt(2)`.
**Boundary:** `D_n` (all `n`) and every family at `n=1` have no UES QSD
(nilpotent/one-step deterministic absorption); exact `E_i` still exist and
bracket nothing because no `alpha>0` QSD exists.

---

## 5. Small Lane-C register worlds (exact orbit times + certified root)

For the actual self-maintenance register worlds of Round-1 Lane C / Round-2
A4, the finite transient orbit quotient under uniform enabled-event selection
is built read-only from `register_model.py`. We compute exact rational `E_i`
for **all** transient orbits (exact Fraction Gauss-Jordan; independently
cross-checked by sympy `DomainMatrix` LU and against A4's exact initial-state
means), and an exact rational **Collatz-Wielandt** bracket on `rho1` from a
stored rational positive left vector `v`:
`min_i (P^T v)_i/v_i <= rho(P) <= max_i (P^T v)_i/v_i`. The QSD mean event
lifetime `1/(1-rho1)` is therefore enclosed rationally and checked against
`[min_i E_i, max_i E_i]`.

| world | orbits `M` | `rho1` certified bracket (decimal) | QSD mean lifetime bracket (decimal) | `E_init` exact decimal | `min E_i`, `max E_i` |
|---|---:|---|---|---:|---|
| `K3,L=1` | 19 | `[0.8846326005479, 0.8846326005591]` | `[8.66795996746, 8.66795996829]` | 6.187154764 | 1, 13.785369205 |
| `K3,L=2` | 55 | `[0.9060316533320, 0.9060316538233]` | `[10.6418813937, 10.6418814493]` | 6.717016868 | 1, 19.400071315 |
| `C4,L=1` | 50 | `[0.9063468427894, 0.9063468428812]` | `[10.6776966179, 10.6776966283]` | 6.540486394 | 1, 19.038064652 |

Exact witness vectors, exact rational endpoints and all `E_i` are stored in
`data/results.json`. The `K3 L=1` QSD lifetime bracket `[8.66795996746,
8.66795996829]` lies inside `[1, 13.785369205]`. In all three worlds the QSD
lifetime exceeds the single-seed exact mean `E_init`; this is a quantitative
initial-condition effect, not an asymptotic claim. **Scope limitation:** the
orbit-quotient transient matrix is reducible (e.g. the one-edge-only orbit has
zero exit row); a Perron left eigenvector still exists for `rho1<1` and the
bracket argument applies to any Perron QSD, but uniqueness/minimal-class
structure is not certified here (Darroch & Seneta 1965, §9, pp. 98-99; van
Doorn & Pollett 2011, Theorems 4-5). Exact QSD probabilities for register
worlds are **not** certified; only `rho1` and the lifetime bracket are.

---

## 6. Exact `n <= 6` vs asymptotic scaling

All asymptotic statements below are scoped to the declared models. "Formal
continuum" means a heuristic diffusion limit whose constants are consistent
with exact small-`n` and labelled numeric larger-`n` diagnostics, not a
proof; "numeric" means no asymptotic theorem is claimed here.

| model / measure | exact small-`n` feature | asymptotic scaling and constant | status |
|---|---|---|---|
| `D_n` CTMC | `lambda1=1`, QSD `delta_1`, mean 1, gap 1 all `n` | QSD lifetime `1`; `E_1=1`, `E_n=H_n~ln n`; exact conditional relaxation time `log n` | **exact all-`n`** |
| `D_n` UES | `P_T` nilpotent, `E_i=i` | no QSD | **exact boundary** |
| `R_n(1/2)` CTMC | `n=2` `lambda=(7-sqrt(17))/4`; `n=3` mean `3/2` | `lambda1 -> 1-1/2=1/2`, QSD geometric `2^{-k}`, mean active `2`, gap `1/2` | infinite limit **exact+literature**; finite-n **numeric convergence** |
| `R_n(1)` CTMC | `n=2` `lambda=2-sqrt(2)`, mean `sqrt(2)`; `n<=6` exact intervals | `lambda1 ~ j_{0,1}^2/(4n) = 1.4457964907.../n`; `1/lambda1 ~ 0.6916602761 n`; QSD mean active `/n -> 0.4317548070...`; `E_1=H_n~ln n`, `E_n=n` | exact small-`n`; continuum Bessel **formal**; numeric `n<=2048` consistent |
| `R_n(1)` UES | exact all `n>=2`: `rho1=cos(pi/(2n))` | `1/(1-rho1) ~ 8n^2/pi^2 = 0.810569... n^2`; `E_1=2n-1`, `E_n=n^2` | **exact all-`n`** |
| `R_n(2), R_n(3/2)` CTMC | `R(3/2),2` rational `lambda=1/2`; `n<=6` exact | exponential class (A4/Ball-Doering): `-log(lambda1)/n -> ln 2` for `R(2)` (numeric slow trend); `1/lambda1/E_1 -> 2` numerically at `n=16..32` | exact small-`n`; class prior art; prefactor numeric |
| `C_n(1/2)` CTMC | `n<=6` exact | `lambda1 -> 1-c=1/2`, QSD mean active `->2` (fixed-`k` linear birth-death limit) | infinite limit exact/literature; finite-n numeric |
| `C_n(1)` CTMC | `n=2` `lambda=(7-sqrt(17))/4` matching Nåsell; `n<=6` exact | `lambda1 ~ mu/sqrt(n)`, `mu=1.1112779569...` (ODE shooting); `1/lambda1 ~ 0.8998648752 sqrt(n)`; DL 2005 `sqrt(N)` attenuated-Feller scaling | exact small-`n`; diffusion limit literature; `mu` numeric ODE |
| `C_n(3/2), C_n(2)` CTMC | `n<=6` exact | exponential class `-log(lambda1)/n -> g(c)=ln c-1+1/c`; `g(2)=0.193147...` (numeric slow trend) | exact small-`n`; class prior art/A4; prefactor numeric |
| `B_n(1),B_n(2),B_n(3)` CTMC | `n<=6` exact | `E_1~n^m/(m m!)` exact (A4); numeric `n^m lambda1 -> 2` (`m=2`), `->12` (`m=3`); `m=1` slower `1/(lambda1 n ln n) ~0.87` at `n=512` | exact small-`n`; asymptotic constants **numeric observation only** |
| register worlds | exact `E_i` + certified `rho1`/lifetime for `K3 L1/L2, C4 L1` | none claimed | exact/interval small worlds |

### 6.1 `R_n(1)` CTMC: formal Bessel constant

With `k=ny`, `b_k=d_k=k`, `Qf(k) ~ (y/n) g''(y)` for `f(k)=g(y)`, so
`-Q g = lambda g` becomes `-y g'' = mu g` with `mu=n lambda`. The solution
regular at `0` is `g(y)=sqrt(y) J_1(2 sqrt(mu y))` (verified symbolically:
`y g'' + mu g=0`). The top boundary `b_n=0` becomes the reflecting condition
`g'(1)=0`, which reduces to `sqrt(mu) J_0(2 sqrt(mu))=0`; hence the smallest
`mu` is `j_{0,1}^2/4`, where `j_{0,1}=2.4048255577...` is the first positive
zero of `J_0`. Thus the formal QSD decay constant is `j_{0,1}^2/4 =
1.445796490736696...` and `1/lambda1 ~ 4 n / j_{0,1}^2 = 0.69166027612258 n`.
The continuum QSD mean active fraction is
`int_0^1 g(y) dy / int_0^1 g(y)/y dy = 0.43175480701968...` (numeric
quadrature). Exact small-`n` values: `n lambda1 = 1.29019 (n=4), 1.33707
(n=6)`, `mean/n = 0.56680 (n=4), 0.52114 (n=6)`; numeric `n=2048`:
`n lambda1 = 1.445443628`, `mean/n = 0.435883` at `n=128`, consistent with
the formal limit. Van Doorn (1991, §6 third example, p. 699) explicitly notes
that for the critical linear birth-death process "no explicit expression for
`xi_1`" is known in general; our finite-`n` exact polynomials do not claim
one.

### 6.2 `C_n(1)` CTMC: attenuated-Feller scaling and numerical `mu`

Dolgoarshinnykh & Lalley (2005, Theorem 1, p. 4, eq. (8)/(18)): for
`X(0) ~ b sqrt(N)` and `beta=1+lambda/sqrt(N)`,
`X^N(N^{1/2} t)/N^{1/2} -> Y_t` with generator (at `lambda=0`)
`G f(y) = -y^2 f'(y) + y f''(y)`. Setting `k=x sqrt(n)`, `f(k)=h(x)` and
`tau=t/sqrt(n)` gives the same generator (up to the sign convention
`Lh=xh''-x^2h'`), so the QSD principal eigenvalue should scale as
`lambda1 ~ mu/sqrt(n)`, where `mu` solves `-Lh=mu h` on `x>0` with `h(0)=0`
and weighted-square-integrable decay. Numerical shooting on the analytic
series at `x=0` gives `mu = 1.11127795694...` (X=8; stable to `3e-9` at
X=6/8), so `1/lambda1 ~ 0.8998648752 sqrt(n)`. Numeric finite-`n`
`sqrt(n) lambda1`: `1.093357` (n=128), `1.104672` (n=1024), `1.110435`
(n=65536), approaching `mu`; this refines A4's rough `0.92 sqrt(n)` at
`n=128`. Exact `n=2` value matches Nåsell's explicit formula. Both the
diffusion limit and `mu` are labelled: literature theorem + numeric ODE
eigenvalue, not an interval-certified asymptotic proof.

### 6.3 Measure dependence and finite metastability

The same critical renewal process has CTMC QSD lifetime `1/lambda1 ~ 0.69166 n`
(rate-weighted) but UES QSD lifetime `1/(1-cos(pi/(2n))) ~ 0.81057 n^2`
(event count). Both are exact/symbolic in their own declared measures; neither
is "the" lifetime without a measure. For all supercritical finite models
(`R(2)`, `C(2)`, `R(3/2)`, `C(3/2)`) extinction is almost sure with finite
mean for every finite `n`; `-log(lambda1)/n -> g>0` is finite-`n`
metastability, not eternal persistence (cf. A4 CE6 and finite extinction
obstruction). In `B_n(m)` the supplied `m` basal channels change the lifetime
class; the `B_n(m)` constants are supplied-control observations, not
self-maintained structure.

---

## 7. Exact vs numerical status ledger

* **Exact rational/integer:** all characteristic-polynomial coefficients; all
  `E_i` for count-lumped CTMC/UES/register worlds; rational-branch QSD weights,
  moments and variance; all isolating-interval endpoints (Fractions); all
  polynomial representatives of QSD weights/moments in `Q(λ)` modulo their
  minimal polynomial; exact Chebyshev identities; all primary-source exact
  formulas (`C(1),2` vs Nåsell).
* **Interval-certified rational:** principal and second roots, `1/lambda1`,
  `1/(1-rho1)`, QSD weights/moments/variance, spectral gaps, QSD survival
  brackets at `t=1,2,4`, register `rho1` and QSD lifetime brackets.
  Certificates: Fraction Sturm chains, exact interval arithmetic, exact
  Collatz-Wielandt ratios, mpmath 60-digit containment checks.
* **Numerical only (not load-bearing, explicitly labelled):** all decimal
  renderings; larger-`n` tridiagonal eigenvalues and dense eigenvector means
  (`n>=7`, mainly powers of two up to 2048, `C(1)` up to 65536); `C(1)` ODE
  shooting `mu`; Bessel zero and continuum QSD mean; `B(2)/B(3)` observed
  constants; `R(2)` ratio `~2`; `C(2)` prefactor trend; all `-log(lambda1)/n`
  convergence trends. No Monte Carlo and no random seed.

---

## 8. Primary-source literature evidence

All entries below were read from fetched primary PDFs (not search snippets).
Exact bibliographic data, URLs and located statements:

1. **[read, full text pp. 88-100]** J. N. Darroch and E. Seneta (1965),
   "On quasi-stationary distributions in absorbing discrete-time finite
   Markov chains," *Journal of Applied Probability* 2(1):88-100.
   DOI `10.2307/3211876`. PDF:
   `https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/on_quasi-stationary_distributions_in_absorbing_discrete-time_finite_markov_chains.pdf`.
   Key locators: p. 90 `M=[I-Q]^{-1}` fundamental matrix; §4 pp. 91-92
   eqs. (9)-(10): stationary conditional distribution `d'Q = rho d`, `rho`
   the maximum-modulus eigenvalue, `d=v` normalised left eigenvector; p. 92
   non-cyclic limiting conditional convergence independent of initial law;
   §9 pp. 98-99: for decomposable `Q` the limiting conditional distribution
   can depend on initial law and dominant classes. Used for the QSD
   left-Perron characterisation and the reducible register-world caveat.
2. **[read, full text pp. 1-64]** E. A. van Doorn and P. K. Pollett (2011),
   "Quasi-stationary distributions," University of Twente memo/survey,
   17 June 2011. URL:
   `https://ris.utwente.nl/ws/portalfiles/portal/5094902/memo1945.pdf`.
   Key locators: Theorem 1 (pp. 10-11 of PDF): QSD equivalent to `x`-invariant
   distribution with `x=a u>0`; Corollary 2 (p. 12):
   `P_u(T>t)=e^{-\alpha_k t}` under a QSD; Theorem 3 (p. 13): finite
   irreducible unique QSD solves `uQ=-\alpha u`, with limiting conditional
   eqs. (12)-(13); Theorems 4-5 (pp. 15-16 of PDF) for reducible finite
   chains; Theorem 13 (p. 29): `\alpha=\xi_1` and spectral gap
   `\beta=\xi_2-\xi_1` as limits of smallest zeros of birth-death polynomials;
   Theorem 14 (p. 30): `u_i(x)=x \pi_i Q_{i-1}(x)/a_1`; SIS example (p. 43)
   with `\lambda_i=(c/n)i(n-i)`, `\mu_i=ei`, matching `C_n(c)`.
3. **[read, full text pp. 683-700]** E. A. van Doorn (1991),
   "Quasi-stationary distributions and convergence to quasi-stationarity of
   birth-death processes," *Advances in Applied Probability* 23(4):683-700.
   DOI `10.2307/1427670`. PDF mirror:
   `https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/quasi-stationary_distributions_and_convergence_to_quasi-stationarity_of_birth-death_processes_.pdf`.
   Key locators: Theorem 3.2 (p. 690) all QSDs `q_j(x)=a_1\pi_j Q_j(x)`;
   Theorem 4.1 (p. 693) limiting conditional; Theorem 5 (p. 696) decay
   parameter of conditioned process `\beta=\xi_2-\xi_1`; §6 examples
   pp. 697-699: linear birth-death `\lambda_n=\lambda(n+1)`,
   `\mu_n=(n+1)` has QSD geometric `q_j=(1-\lambda/\mu)(\lambda/\mu)^j`,
   `\xi_1=\mu-\lambda`, `\xi_2=2(\mu-\lambda)` eqs. (6.1)-(6.3); third
   example pp. 698-699 (critical linear rates) states no explicit expression
   for `\xi_1` is known. Used for `R_inf(1/2)`, the spectral-gap meaning and
   the honest contrast with finite QSD polynomials.
4. **[read, full text pp. 895-932]** I. Nåsell (1996),
   "The quasi-stationary distribution of the closed endemic SIS model,"
   *Advances in Applied Probability* 28(3):895-932. Stable URL
   `http://www.jstor.org/stable/1428186`. PDF mirror:
   `https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/the_quasi-stationary_distribution_of_the_closed_endemic_sis_model.pdf`.
   Key locators: §2 p. 898 eq. (2.3) rates of the SIS model; p. 899
   eq. (2.8) `q A_Q = -\mu q_1 q`; p. 900 explicit `N=2` solution
   `q_1=(T+6-\sqrt{T^2+12T+4})/4`; pp. 900-901 eqs. (2.15)-(2.18) QSD
   structure; §4 p. 905 eq. (4.4) expected extinction from QSD `E\tau=1/(\mu q_1)`;
   p. 899 recalls real distinct eigenvalues (Picard 1965). Used for model
   identification and the exact `C(1),2` cross-check.
5. **[read, full text pp. 1-8]** R. G. Dolgoarshinnykh and S. P. Lalley
   (2005), "Critical scaling for the simple SIS stochastic epidemic,"
   arXiv:math/0512252v1. URL `https://arxiv.org/abs/math/0512252` /
   `https://arxiv.org/pdf/math/0512252`. Key locators: p. 2 identifies the
   `1/\sqrt{N}` critical window and cites Nåsell's QSD scaling transition;
   Theorem 1 p. 4: for `X^N(0)\sim bN^\alpha`,
   `\beta=1+\lambda/N^\alpha`, `X^N(N^\alpha t)/N^\alpha \to Y_t`; for
   `\alpha=1/2`, attenuated Feller diffusion
   `dY=(\lambda Y-Y^2)dt+\sqrt{Y}dW` eq. (8); generator eq. (18) p. 6;
   Corollary 1 p. 5. Used for `C_n(1)` `\sqrt{n}` scaling and limiting
   diffusion; our ODE eigenvalue is a numerical diagnostic on that limit.
6. **[read, full text pp. 27-32]** W. Liu and H. Zhang (2011),
   "Quasi-stationary distributions in linear birth and death processes,"
   *Journal of Mathematics Research* 3(1):27-32.
   DOI `10.5539/jmr.v3n1p27`. PDF mirror:
   `https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/2011_quasi-stationary_distribution_in_linear_birth_and_death_processes.pdf`.
   Key locators: §3 pp. 29-31 derive the geometric QSD
   `a_j=(1-\lambda/\mu)(\lambda/\mu)^{j-1}` eqs. (29), (31) for
   `\lambda_i=i\lambda`, `\mu_i=i\mu`, `0<\lambda<\mu`. Used as secondary
   primary-source confirmation of `R_inf(1/2)`.
7. **[standard/elementary]** Chebyshev identities
   `T_n(\cos\theta)=\cos(n\theta)`,
   `U_m(\cos\theta)=\sin((m+1)\theta)/\sin\theta`, and the Sturm root-count
   theorem; all identities used here are verified symbolically / by exact
   Fraction computation in this artifact. No external theorem is relied on
   for them without verification.

Search terms and alternative terminology used: quasi-stationary distribution
birth-death explicit formula; absorbing/reflecting random walk QSD; critical
branching Bessel zeros; SIS QSD scaling; Perron-Frobenius M-matrix bounds.
Search snippets were used only as leads; the PDFs above were fetched and read.
A primary source for the exact UES reflected-random-walk closed form was not
located within the time box; the formula is proved directly and no priority
claim is made.

---

## 9. Verification and artifact manifest

Changed files (all under the permitted paths):

```
experiments/spontaneous_organization/round3/a_extinction_scaling/qsd/
  README.md
  poly_interval.py
  models.py
  symbolic_qsd.py
  study.py
  verify_qsd.py
  test_qsd.py
  data/results.json
  data/verification.json
notes/spontaneous_organization/round3/A7_qsd_exact_bounds.md
```

Commands run from the qsd directory (with `PYTHONDONTWRITEBYTECODE=1`):

```
python3 study.py
  -> wrote data/results.json
  -> summary {'ctmc_exact_instances': 72, 'ues_exact_instances': 30,
              'ctmc_lifetime_brackets_certified': 72,
              'ues_lifetime_brackets_certified': 30,
              'register_worlds': 3, 'register_brackets_certified': 3}

python3 verify_qsd.py
  -> VERIFY PASS: 3557 exact checks, 0 errors

python3 -m pytest -q test_qsd.py
  -> 11 passed in 2.09s
```

Verification independence: `verify_qsd.py` recomputes characteristic
polynomials by sympy determinant, exact QSD residuals/normalisation/moments by
sympy polynomial remainder, register `E_i` by sympy `DomainMatrix` LU (and
cross-checks Round-2 A4 exact values), every isolating interval with an
independent Fraction Sturm count, every reported interval enclosure by
60-digit mpmath evaluation, and every register Collatz-Wielandt bracket from
the stored exact rational witness. `data/verification.json` records
`status: PASS`, 3557 checks, 0 errors and category counts.

No file outside the permitted directories was modified; no staged files were
created (verify with `git status` at handoff).

---

## 10. Scope, residual risks, open items

* **Proved/verified:** exact symbolic QSD weights/moments for all 72 CTMC and
  30 UES record `n<=6`; exact all-`n` `D_n`, `R_inf(1/2)`, UES `R_n(1)`
  formulas; exact lifetime bracket theorem and all 105 bracket checks; exact
  register orbit times and interval-certified `rho1`/QSD lifetime for three
  small worlds; exact Nåsell `N=2` and pure-decay identities.
* **Not claimed:** novelty of general finite-chain QSD theory (Darroch-Seneta
  / van Doorn-Pollett); exact closed-form CTMC QSD for critical `R_n(1)` or
  `C_n(1)` for general `n`; proofs of the Bessel/attenuated-Feller asymptotic
  constants (formal continuum / numeric ODE only); `B_n(m)` asymptotic
  constants (numeric observation); uniqueness of register-world QSD; exact QSD
  weights for register worlds; full Lane-C asymptotics in `n`; any physical,
  quantum, gravitational, agency or evolutionary-selection claim.
* **Residual risks:** (i) `n<=6` exact algebra grows fast; larger-`n` values
  are numeric only; (ii) interval certification width is `<=2^-44` at root
  level and moment enclosure depends on interval evaluation (both verified by
  mpmath containment, but exact interval endpoints are the authoritative
  certificate); (iii) `C(1)` ODE `mu` depends on weighted-decay boundary
  condition selection and is a numeric shooting value, not an interval
  certificate; (iv) `B(2)/B(3)` observed constants are finite-size
  extrapolations; (v) register quotient is reducible, so QSD uniqueness
  remains open; (vi) no exact UES all-`n` formula found in external literature
  before time-boxing, so priority is explicitly unknown even though the
  derivation is elementary.
