# A4 — Survival scaling laws: logarithmic, polynomial and exponential lifetimes

*Round 2 Program A (persistence and extinction), task A4. Additive note.
Artifacts: `experiments/spontaneous_organization/round2/a_persistence_and_extinction/a4_survival_scaling/`.
Governing vision: `DIRECTION.md`; orientation and operator scope:
`notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`.
No physical, quantum or gravitational lift is claimed. No audit loop was run.*

## Report (≤250 words)

Round 2 Program A4 analyzes lifetime scaling under size `n` in explicit
symmetric stochastic self-maintenance models, with exact finite calculations and
elementary bounds. Keeping two process measures separate is essential: under
uniform enabled-event selection (UES), uniform active-node decay has exactly
`n` events from full occupancy, while with independent rate-1 decay clocks its
mean rate-weighted lifetime is the harmonic number `H_n = ln n + gamma + O(1/n)`.
Per-capita pathway renewal (`b_k = rho k`, `d_k = k`) gives bounded, logarithmic
and exponential lifetimes at `rho<1`, `rho=1`, `rho>1`, but starting from all
active nodes changes the critical class to linear `n`; the critical contact
family gives `(1/2)ln n` from one seed yet `Theta(sqrt(n))` from macroscopic
occupancy (Doering et al.; Ball et al.). Adding any fixed basal repair rate `m`
to critical renewal changes logarithmic to polynomial `Theta(n^m)`. Exact
extinction expectations for the finite Lane-C symmetric register worlds
(K3 L=1: `38767629/6265825`; K3 L=2: 6.717...; C4 L=2: 7.117...; K4 L=1:
11.680...) confirm finite extinction obstruction; small exact values do not
determine asymptotic scaling. Counterexamples separate lifetime measures,
initial conditions and QSD/spectral timescales. Birth-death/contact asymptotics
are established prior art; the contribution is an explicit symmetric
self-maintenance synthesis, elementary bounds, exact finite register values and
counterexample map, not new general mathematics. All load-bearing computations
are exact; QSD eigenvalues are labelled numerical. No physical lift.

---

## 0. Orientation record (`AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain the causal fabric needed for its continued existence?
   A4 isolates the quantitative lifetime slice: how expected survival and
   extinction distributions scale with system size in explicit symmetric
   self-maintenance stochastic models, and which features of the mechanism
   (uniform active-node decay versus pathway renewal/repair) control the
   scaling class (logarithmic, polynomial, exponential, bounded, infinite).
2. **Alternative explanations and assumptions.** Apparent lifetime scaling may
   be produced by (i) the declared lifetime measure (event count versus
   rate-weighted duration); (ii) the initial condition (single seed versus
   macroscopic occupancy); (iii) supplied basal repair or supplied pathway
   rates; (iv) a QSD/conditioned distribution rather than an unconditioned
   single-seed run; (v) finite-`n` metastability mistaken for infinite
   persistence; or (vi) the rate normalization (fixed `rho`, critical `c/n`,
   supercritical `c>1`). Every model, parameter normalization, initial condition
   and measure is declared explicitly; the finite Lane-C register world is used
   as an exact finite reference, not as evidence for an asymptotic law.
3. **Advance, boundary, failure.** Advance for A4: an exact classification of
   lifetime scaling classes across explicit symmetric self-maintenance
   reductions; elementary lower/upper bounds (including an explicit
   supercritical exponential bracket); exact finite Lane-C extinction
   expectations and finite-horizon survival; and counterexamples separating
   measure, initial condition and spectral/QSD timescales. Boundary results:
   finite extinction obstruction; finite-`n` exponential mean is metastability,
   not eternal survival; small exact values do not identify scaling. Failure
   would be a single scalar lifetime claim without declared measure/initial
   condition, an unlabelled numerical extrapolation, or a physical/gravity lift.
4. **Avoiding count/checklist progress.** Exact tables, test counts and
   verification outputs are scaffolding. The conceptual content is the
   mechanism-to-scaling map (which rate ratios `b_k/d_k` produce which class),
   the measure/initial-condition/QSD distinctions, and the honest prior-art
   boundary. No theorem count is presented as conceptual progress.
5. **Unresolved and redirection.** Full Lane-C register models with `n` nodes
   and `L>=2` have state spaces `2^n (L+1)^{|P|}`; exact asymptotic scaling of
   their extinction time under UES is open here and should not be guessed from
   `n<=5` computations. General critical exponents on bounded-degree lattices
   and sharp `λ_c` values remain prior-art open problems. Whether a purely
   local self-maintained pathway model can realize arbitrary polynomial
   exponents without a supplied basal rate is open (our `B_n(m)` is a control).
   Infinite-system survival requires an infinite state space/limit and extra
   specification; no finite-`n` claim is made.

---

## 1. Models, measures and finite extinction obstruction

For finite `n`, state `k in {0,1,...,n}` is the number of active nodes in a
permutation-symmetric count-lumped world. Death rate is `d_k = k` (each active
node decays at rate 1). Birth/renewal rates and controls:

| Model | `b_k` (`1<=k<n`), `b_n=0` | Meaning |
|---|---|---|
| `D_n` | `0` | uniform active-node decay only |
| `R_n(rho)` | `rho k` | per-capita pathway renewal/repair |
| `C_n(c)` | `c k(n-k)/n` | complete-graph pathway conduct / contact-SIS at per-pair rate `c/n` |
| `B_n(m)` | `k+m` | critical renewal plus `m` supplied basal repair channels (control) |
| `L_n(P,L)` | full register world | symmetric Lane-C boundary-pathway/decay-maintenance world |

Two **declared process measures** are never conflated:

- **UES event count:** at each nonabsorbing state choose uniformly among
  enabled events; lifetime is the number of events until all-inactive.
- **Rate-weighted duration:** sum of independent exponential holding times
  with the declared rates `b_k,d_k`; a declared process measure, not a physical
  global clock.

**Proposition 1 (finite extinction obstruction).** Let a finite-state Markov
chain have a closed absorbing class `E` (the all-inactive state) and suppose
`E` is reachable by a positive-probability path from every reachable state.
Then extinction occurs almost surely and the expected absorption time is
finite. Conversely, if a reachable bottom SCC disjoint from `E` exists, the
probability of never entering `E` is positive.

*Proof.* Let `R` be the finite reachable set. From every `s in R` there is a
path of length at most `|R|` to `E` with positive probability. Because `R` is
finite, the minimum probability `p_min>0` over all such paths is positive;
blocking into `|R|`-step windows gives `P(T>m|R|) <= (1-p_min)^m`, hence
`E[T] <= |R|/p_min < infinity`. The converse is immediate from closedness of
the bottom SCC. ∎

For `D,R,C,B` chains, `k=0` is absorbing, `k>=1` can reach `0` (e.g. via
decays), and the finite-state condition applies. For every finite register world
`L_n(P,L)`, any nonzero state has at least one enabled decay; repeatedly
decaying active nodes and positive edge registers reaches the all-zero state in
finitely many steps with positive probability, so extinction is a.s. with
finite mean for every finite `n,L`. Exact BFS verified all-zero reachability
from every reachable state for all six register worlds in
`data/results.json`. Positive-probability eternal survival therefore requires
an infinite system (e.g. the contact process on `Z^d` above `λ_c`, cited in
Mountford et al.) or a closed non-extinction class; finite-`n` exponential
lifetimes are metastability, not eternal survival.

**Lemma 2 (exact birth-death means).** For a chain with transient states
`1..n`, rates `b_k>0` (k<n), `d_k>0`, cap `b_n=0`, absorbing `0`, set
`T(0)=0` and `u_k=T(k)-T(k-1)`. Then

```
u_n = 1/d_n,       u_k = 1/d_k + (b_k/d_k) u_{k+1}  (k=n-1,...,1),
T(m) = sum_{k=1}^m u_k,
```

and in particular `T(1)=sum_{j=1}^n (1/d_j) prod_{i=1}^{j-1} (b_i/d_i)`.

*Proof.* First-step equations give
`b_k(T(k+1)-T(k)) - d_k(T(k)-T(k-1)) = -1` for `k<n`, and at the cap
`d_n(T(n)-T(n-1))=1`; subtract consecutive equations to obtain the recurrence,
which unrolls to the product formula. ∎

This is the standard birth-death formula (Doering-Sargsyan-Sander 2005
eqs. (12)-(15); Ball-Britton-Neal 2016 Theorem 1 for exponential lifetimes).
The scaling class is governed by the products of `b_i/d_i` and the death-rate
normalization `d_j`.

---

## 2. Uniform active-node decay gives logarithmic rate-weighted lifetime, linear event count

**Proposition 3 (`D_n`).** With `b_k=0`, `d_k=k`:

- Rate-weighted: `T = max_{1<=i<=n} Exp_i(1)` from all `n` active, so
  `P(T<=t)=(1-e^{-t})^n`, `E[T]=H_n=sum_{k=1}^n1/k = ln n + gamma + O(1/n)`,
  and for large `t`, `P(T>t)=n e^{-t}+O(e^{-2t})`.
- UES event count: `T=n` deterministically from all active (`T=k` from `k`
  active), because each enabled event decays one active node.
- Elementary bounds: `ln(n+1)<H_n<=1+ln n` (`n>=1`).

Exact values: `H_4=25/12`, `H_8=761/280`, `H_16=2436559/720720`; exact table
`n=1..20` in `data/results.json`. Thus the same uniform-decay chain is
logarithmic under rate weighting and linear under UES event count. Its survival
tail is exponential in `t` for every `n`, yet `E[T]=Theta(log n)`: an
exponential tail rate alone does not determine size scaling (counterexample
CE2). The last-survivor/coupon-collector `H_n` mechanism is elementary; the
coupon-collector/Gumbel connection is discussed in Hathcock-Strogatz 2022.

---

## 3. Pathway renewal `R_n(rho)`: bounded, logarithmic and exponential classes

**Proposition 4 (`R_n(rho)`, `b_k=rho k`, `d_k=k`).** Rate-weighted:

1. `0 <= rho < 1`: `E_1(rho,n)=sum_{j=1}^n rho^{j-1}/j` increases to
   `-ln(1-rho)/rho` (bounded). From all active,
   `H_n <= E_n(rho,n) <= H_n/(1-rho)` (exact bracket).
   *Proof.* `u_k=sum_{j=k}^n rho^{j-k}/j`, so `1/k <= u_k <=
   1/(k(1-rho))`; sum `k=1..n`. ∎
2. `rho=1`: `E_1=H_n`, `E_n=n` exactly (`u_k=H_n-H_{k-1}`;
   `sum_{r=1}^{n-1}H_r=nH_n-n`). UES embedded chain with integer `rho` repair
   channels has `N_1(1,n)=2n-1` expected events. Thus critical per-capita
   renewal is logarithmic from one seed and linear from full occupancy.
3. `rho>1`: `rho^{n-1}/n <= E_1 <= rho^n/(rho-1)`, and
   `E_1 ~ rho^n/((rho-1)n)` (exponential). From all active `E_n` is also
   exponential (exact recurrence table).
   *Proof.* Lower bound is the `j=n` term; upper bound sums `1/j<=1`. For the
   asymptotic, the ratio of consecutive terms at large `j` tends to `1/rho`,
   so the geometric tail contributes factor `rho/(rho-1)` to
   `rho^{n-1}/n`. ∎

Exact examples (`data/results.json`): `E_1(1/2,8)=1.3855` (limit
`2 ln 2=1.38629...`), `E_1(1,8)=H_8=2.7179`, `E_1(3/2,8)=9.3849`,
`E_1(2,8)=39.0095`, `E_n(1,12)=12` exactly, `N_1(rho=2,8)=509` events,
`N_1(rho=3,8)=6559`. The embedded UES chain has `p_up=rho/(rho+1)`; for `rho=1`
it is a reflected critical random walk with `2n-1` jumps from state 1, while
rate-weighted duration shrinks to `H_n`.

---

## 4. Complete-graph pathway conduct `C_n(c)`: critical initial-condition split and explicit exponential bounds

**Proposition 5 (`C_n(c)`, `b_k=c k(n-k)/n`, `d_k=k`).** Rate-weighted from
one seed:

```
E_1(c,n) = sum_{j=1}^n (1/j) prod_{i=1}^{j-1} c(1-i/n).
```

1. `c<1`: `E_1 -> -ln(1-c)/c` bounded (terms bounded by `c^{j-1}/j`). From all
   active `H_n <= E_n <= H_n/(1-c)` (logarithmic), because
   `b_i/d_i=c(1-i/n)<=c`.
2. `c=1`: elementary bracket `(1/4)ln n <= E_1 <= 1+ln n` for large `n`:
   upper is `sum 1/j=H_n`; for `j<=sqrt(n)`,
   `prod_{i=1}^{j-1}(1-i/n) >= 1 - sum i/n >= 1/2`, then use
   `sum_{j<=sqrt n}1/j >= (1/2)ln n`. Sharper:
   `E_1(1,n) ~ (1/2) ln n` (Ball-Britton-Neal 2016 Lemma 3 eq. (3.13)).
   **Initial-condition split:** from macroscopic `m=floor(xn)`, `x in (0,1]`,
   `E_m(1,n) ~ 1.5687 sqrt(pi/2) sqrt(n) + log(nx) + O(1)` (Doering et al.
   Eq. (21); their `C=1.5687...`); exact/numeric table: `E_n/sqrt(n)` is
   1.434 (n=4), 1.584 (n=8), 1.694 (n=16), 1.831 (n=64), 1.900 (n=256), 1.920
   (n=512), approaching `1.966...` slowly. Same chain: logarithmic from one
   seed, polynomial `sqrt(n)` from macroscopic occupancy.
3. `c>1`: `g(c)=ln c-1+1/c>0` and for every `eps>0`, for all large `n`,
   `exp((g(c)-eps)n) <= E_1(c,n) <= n exp(n g(c))`; hence
   `log E_1/n -> g(c)` (exponential). This matches the SIS/contact asymptotic
   rate of Doering et al. Eq. (19) and Ball et al. Lemma 3 eq. (3.14).

*Explicit elementary proof of the `c>1` bracket.* Put
`T_j=(1/j)prod_{i=1}^{j-1} c(1-i/n)`, `f(x)=ln(1-x)`. Since `f` is
decreasing, for `i=1..j-1`,
`(1/n) f(i/n) <= int_{(i-1)/n}^{i/n} f(x) dx`; summing gives
`sum_{i=1}^{j-1} f(i/n) <= n int_0^{(j-1)/n} f(x) dx`. With
`z'=(j-1)/n` and
`phi(z)=z ln c - (1-z)ln(1-z) - z`,
`ln T_j <= (j-1)ln c + n int_0^{z'} f(x)dx - ln j
 = n phi(z') - ln j <= n g(c) - ln j`,
because `phi'(z)=ln(c(1-z))` has its maximum at `z*=1-1/c` with value
`g(c)=ln c-1+1/c`; hence `T_j <= e^{n g(c)}` and `E_1 <= n e^{n g(c)}`.
For the lower bound, on `[i/n,(i+1)/n]` we have
`f(x) <= f(i/n)`, so
`(1/n) sum_{i=1}^{j-1} f(i/n) >= int_{1/n}^{j/n} f(x)dx >= int_0^{j/n} f(x)dx`.
With `j*=floor(n z*)` and `z=j*/n`,
`ln T_{j*} >= (j*-1)ln c + n int_0^{z} f(x)dx - ln j*
 = n phi(z) - ln c - ln j* = n g(c) + O(ln n)`,
since `phi(z*)=g(c)` and `phi'(z*)=0`. Thus
`T_{j*} >= exp(n(g(c)-eps))` for large `n`, and the bracket follows. ∎
This elementary proof supplies the exponential class without relying on the
sharper Laplace prefactor; the exact constant is prior art.

Exact values (`data/results.json`): `E_1(1,8)=1.8157`, `E_1(2,8)=4.8510`;
`E_n(1,8)=4.4799`, `E_n(2,8)=9.7686`. At `c=2`, numeric
`log E_1/n`: 0.1974 (n=8), 0.1755 (n=16), 0.1705 (n=32), 0.1815 (n=128)
approaching `g(2)=0.193147...` slowly—a finite-size caution (Doering et al.
show the convergence is slow). The exact finite values `n<=7` in Lane F cannot
distinguish these classes; we report the asymptotic bounds instead.

---

## 5. Basal repair `B_n(m)`: logarithmic to polynomial degree `m`

**Proposition 6 (`B_n(m)`, `b_k=k+m`, `d_k=k`, supplied basal rate `m>=1`).**

```
E_1(m,n) = sum_{j=1}^n (1/j) prod_{i=1}^{j-1}(i+m)/i.
```

For integer `m>=1`,
`prod_{i=1}^{j-1}(i+m)/i = j(j+1)...(j+m-1)/m!`, so the `j`-th term
`t_j=(j+1)...(j+m-1)/m!` and
`j^{m-1}/m! <= t_j <= (j+m-1)^{m-1}/m!`; hence `E_1(m,n)=Theta(n^m)`, with
`E_1(m,n) ~ n^m/(m m!)`. Exact closed forms: `m=1: n`; `m=2: n(n+3)/4`;
`m=3: n(n^2+6n+11)/18`; verified against recurrence for `n=1..12`.
Examples (`n=8`): `E_1(1,8)=8`, `E_1(2,8)=22`, `E_1(3,8)=164/3=54.667`;
`E_1/n^m` approaches `1`, `1/4`, `1/18`.

Adding any fixed positive basal repair rate turns critical renewal from
logarithmic (`m=0`, `b_k=k`) into polynomial degree `m`. Thus polynomial
lifetimes do not require metastable exponential barriers, but here the `m`
basal channels are supplied external maintenance resources, not
self-maintained structure; this is a control isolating the exponent mechanism.

---

## 6. Exact finite Lane-C register worlds

The full symmetric Lane-C world (`register_model.py`; exact transition-set
equivalence with prior `c_world.py` verified for four small worlds) has nodes,
edge registers `0..L`, grow (XOR boundary), conduct, renew (`L>=2`), edge
decay and node decay, initial single seed, UES. Exact expected number of UES
events to the all-zero state, solved exactly on the `graph_automorphism`
orbit quotient (all quotient residuals exact; independent full-state exact
solves for K3 L=1 and K3 L=2):

| world | reachable states | orbits | transient orbits | exact expected UES events | decimal |
|---|---:|---:|---:|---|---:|
| K3, L=1 (no renew) | 64 | 20 | 19 | `38767629/6265825` | 6.187155 |
| K3, L=2 | 216 | 56 | 55 | exact rational in `results.json` | 6.717017 |
| C4, L=1 | 256 | 51 | 50 | exact rational in `results.json` | 6.540486 |
| C4, L=2 | 1296 | 213 | 212 | exact rational in `results.json` | 7.117145 |
| C5, L=1 | 1024 | 136 | 135 | exact rational in `results.json` | 6.635232 |
| K4, L=1 | 1024 | 90 | 89 | exact rational in `results.json` | 11.680431 |

K3 L=2 exact value:
`18046597195701926252622166873/2686698210013623625847248857`; all other huge
register exact rationals are stored in `data/results.json`. All worlds have
all-zero reachable from every reachable state; therefore
Proposition 1 applies (a.s. extinction, finite exact mean). Renewal `L=2`
modestly increases mean lifetime relative to `L=1` on K3 (6.187→6.717) and C4
(6.540→7.117). Exact finite-horizon survival under UES for K3 L=2:
`P(T>0)=1`, `P(T>1)=2/3`, `P(T>3)=4/9`, `P(T>5)=71/216`,
`P(T>10)=820393/3888000`, `P(T>15)=201885915279464009/1764331632000000000`
(exact rationals in `results.json`; full `h=0..15` for K3 L=1,L=2). These are exact finite calculations, **not**
evidence for an asymptotic scaling law in `n`; the full register state space
grows too quickly and the scaling question is left open.

---

## 7. Counterexamples and QSD/initial-condition distinctions

**CE1 — measure dependence.** `D_n` has rate-weighted mean `H_n=Theta(log n)`
and UES event count exactly `n` (linear). Both are exact for the same chain.

**CE2 — exponential survival tail does not imply exponential lifetime.**
`D_n` has `P(T>t)<=n e^{-t}` for all `t`, while `E[T]=H_n=Theta(log n)`.

**CE3 — initial condition changes the critical class.** `C_n(1)`:
`E_1 ~ (1/2)ln n` but `E_n ~ 1.5687 sqrt(pi/2) sqrt(n)`. The exact formula
`E_m=sum_{k=1}^m u_k` is unchanged; only the starting state differs (and
Doering et al.'s Eq. (21) requires `m/n=x=O(1)`, not `m=1`).

**CE4 — QSD/spectral timescale differs from single-seed mean.** For a finite
absorbing chain with transient generator `Q`, the QSD is the normalized left
eigenvector of the maximal-real-part eigenvalue `-lambda_1`
(Darroch-Seneta 1965 pp. 91-92 eqs. (9)-(10)); `1/lambda_1` is the QSD mean
lifetime. Numerical diagnostic (numpy; not exact): critical branching
`b_k=d_k=k` has `E_1=H_n=Theta(log n)` and `E_n=n`, while `1/lambda_1` is
3.10 (n=4), 11.41 (n=16), 44.61 (n=64), 88.88 (n=128), near `0.694 n`; QSD
mean active `k` is about `0.44n` (n=64: 28.16). Critical contact `c=1` has
`1/lambda_1` 3.75 (n=16), 7.36 (n=64), 10.35 (n=128), near `0.92 sqrt(n)`,
with QSD mean `k` 5.69 at n=64, while single-seed `E_1~(1/2)ln n`. Pure decay
has `lambda_1=1` for every `n` yet `E[T]=H_n`. Thus "the" lifetime scaling
depends on measure, initial condition and QSD conditioning; no single
spectral exponent determines all three.

**CE5 — supplied basal repair changes class.** `B_n(m)` for any fixed integer
`m>=1` has `E_1=Theta(n^m)`, whereas `m=0` (`R_n(1)`) has `E_1=H_n`. A fixed
constant repair floor changes the exponent discontinuously.

**CE6 — finite metastability is not infinite persistence.** Every finite
`C_n(c)` absorbs a.s. for every `c`, including `c>1` where
`log E_1/n -> g(c)>0`. In finite `n`, exponentially large mean lifetime is
metastability; positive probability of never going extinct occurs only in an
infinite-system limit or with a closed non-extinct class. For finite graphs,
`tau/E[tau] -> Exp(1)` in the supercritical bounded-degree regime (Mountford et
al. 2016 Theorem 1.2), and star lifetimes can be only `O(log n)` at the
`lambda=alpha/sqrt(n)` scaling (Huang-Durrett §1.4 eq. (4)).

**CE7 — finite register renewal does not evade extinction.** K3 L=2 has exact
mean UES extinction time 6.717...; all-zero is reachable from every state; a
finite exact mean, however large relative to no-renew controls, is not infinite
persistence.

---

## 8. Prior art, evidence labels and novelty

Tags: **[read]** = primary text fetched/read in this session; **[abstract]**
= abstract/metadata only; **[standard]** = classical elementary result.

1. **[read]** C. R. Doering, K. V. Sargsyan, L. M. Sander (2005),
   "Extinction times for birth-death processes: exact results, continuum
   asymptotics, and the failure of the Fokker-Planck approximation,"
   *Multiscale Model. Simul.* 3(2):283-299, DOI 10.1137/030602800;
   arXiv:q-bio/0401016. Read ar5iv HTML: §2.1 Eq. (12) exact `alpha_m`
   recurrence, Eq. (15) exact `tau_n`; §2.2 Eq. (19) supercritical
   `sqrt(2π.../N) e^{-NΦ(x_e)}`, Eq. (21) threshold
   `C sqrt(πρ(0)/(2Φ''(0)λ'(0)μ'(0))) sqrt(N) + log(Nx)/μ'(0)+O(1)`, Eq. (23)
   subthreshold `log(Nx)/(μ'(0)(1-ρ(0)))+O(1)`; §3.1 SIS table `Λ=1`:
   `1.5687 sqrt(π/2) sqrt(N) + log(Nx)+O(1)`, `Λ>1`:
   `Λ/(Λ-1)^2 sqrt(2π/N) e^{N(log Λ-1+1/Λ)}`, `Λ<1`:
   `1/(1-Λ) log(Nx)+O(1)`. Our `C_n(c)` is this SIS/contact convention.
2. **[read]** F. Ball, T. Britton, P. Neal (2016), "On expected durations of
   birth-death processes, with applications to branching processes and SIS
   epidemics," *J. Appl. Probab.* 53(1):203-215, DOI 10.1017/jpr.2015.19;
   arXiv:1408.0641. Read Theorem 1 Eq. (2.7)-(2.8)
   `E[T]=sum_{n>=1} prod_{i=0}^{n-1} α(i)/(i+1)`, `E[A_n]` product; §3.2
   Eq. (3.11) SIS `E[T^(N)]`; Lemma 3 Eq. (3.12)-(3.14): subcritical limit
   `-log(1-λ)/λ`, critical `E[T^(N)] ~ (1/2) log N`, supercritical
   `sqrt(2π)/(λ-1) exp({log λ-1+1/λ}N)/sqrt(N)`.
3. **[read]** T. Mountford, J.-C. Mourrat, D. Valesin, Q. Yao (2016),
   "Exponential extinction time of the contact process on finite graphs,"
   *Stochastic Process. Appl.* 126(7):1974-2013, DOI
   10.1016/j.spa.2016.01.001; arXiv:1203.2972. Read ar5iv HTML Theorems
   1.1-1.3: for bounded-degree trees and `λ>λ_c(Z)`,
   `inf_T log E[tau_T]/n >= c`, `tau/E[tau] => Exp(1)`,
   `P(tau_T >= e^{cn}) -> 1`; Introduction also recalls finite-box regimes
   `τ/log n -> const` (subcritical), `τ/n -> infinity`, `τ/n^4 -> 0`
   (critical), `log Eτ/n^d -> const` (supercritical).
4. **[read]** X. Huang, R. Durrett (2020), "The contact process on random
   graphs and Galton-Watson trees," *ALEA* 17:159-182, DOI
   10.30757/ALEA.v17-07; arXiv:1810.06040. Read §1.3 (i)-(iii) finite-graph
   limits and §1.4 Eq. (4): for a star with `λ=α/sqrt(n)`,
   `E_{K,1} T_{0,0} <= e^{2α²} log n`, and the conclusion that exponential-scale
   survival requires `λ>0` independent of `n`.
5. **[read]** Y. Jo (2025), "The Eyring-Kramers law for the extinction time of
   the contact process on stars," *Electron. J. Probab.* 30:1-36, DOI
   10.1214/25-EJP1393; arXiv:2405.09501v3. Read Theorem 2.1 Eq. (2.1)-(2.2):
   `E_x tau_{(0,0)} = κ_λ N^{-1/(1+2λ)} ((1+λ)^2/(1+2λ))^N (1+o(1))`,
   `(1/N)log E_x tau -> 2log(1+λ)-log(1+2λ)`; §3.1 QSD recurrence and
   modified-process construction.
6. **[read]** J. N. Darroch, E. Seneta (1965), "On quasi-stationary
   distributions in absorbing discrete-time finite Markov chains,"
   *J. Appl. Probab.* 2(1):88-100, DOI 10.2307/3211876 (PDF via
   zhanghanjun.weebly.com mirror). Read pp. 91-92 Eq. (9)-(10): stationary
   conditional distribution `d'Q = ρ d`, `ρ` maximum-modulus eigenvalue, `d`
   normalized left eigenvector; pp. 92-93 discussion of limiting conditional
   distribution and mean-ratio interpretations.
7. **[read]** D. J. Hathcock, S. H. Strogatz (2022), "Asymptotic
   absorption-time distributions in extinction-prone Markov processes,"
   *Phys. Rev. Lett.* 128:218301, DOI 10.1103/PhysRevLett.128.218301;
   arXiv:2103.08522. Read ar5iv HTML: Gaussian class under flatness Eq. (3),
   Gumbel class when rates vanish linearly near absorbing boundary (coupon
   collector), skewed `m^p` classes, and internal-sink exponential
   distributions as an open classification. Used for distribution-shape prior
   art, not as a lifetime-scaling theorem.
8. **[abstract]** D. C. Vural, G. Morrison, L. Mahadevan (2014), "Aging in
   complex interdependency networks," arXiv:1301.6375 (v3). Abstract read:
   dependency-network failures/repairs, slow damage accumulation and
   catastrophic collapse; lifetime/aging finite-size effects. Neighboring
   self-repair network motivation; not used as an exact scaling theorem.
9. **[standard]** Harmonic-number maximum of `n` i.i.d. exponential variables
   and coupon-collector/Gumbel limit; elementary order-statistics and
   birth-death first-step recurrence.

**Novelty position.** Exact birth-death expectations, critical `(1/2)log n`
and `sqrt(n)` initial-condition asymptotics, supercritical exponential rates,
contact-process exponential lifetime theorems, star Eyring-Kramers prefactors,
Gaussian/Gumbel absorption-time classes and QSD Perron theory are established
prior art (items 1-7, 9). We found no prior source for the exact finite Lane-C
register extinction expectations/horizon survival values in `results.json`;
these are new exact finite computations only (no asymptotic prioritization of
the full register model). The contribution is the explicit symmetric
self-maintenance reduction package, the elementary supercritical exponential
bracket proof, the measure/initial-condition/QSD counterexample synthesis, and
the explicit separation of uniform active-node decay from pathway
renewal/repair. No new general mathematics or priority claim is made.

---

## 9. Validation manifest, scope, residual risks

- **Changed files (all under permitted paths):**
  `experiments/spontaneous_organization/round2/a_persistence_and_extinction/a4_survival_scaling/{README.md,models.py,register_model.py,study.py,verify.py,test_a4_survival_scaling.py,data/results.json}`
  and this note.
- **Commands run (with `PYTHONDONTWRITEBYTECODE=1`):**
  `python3 study.py` (~16 s; writes deterministic `data/results.json`);
  `python3 verify.py` (PASS, 30+ check lines: formula identities, direct
  exact dense BD solves for all models at n=6, transition-set equivalence with
  `c_world.py` for K3 L=1,2 and C4 L=1,2, independent full-state exact
  register solves for K3 L=1,2, quotient equivariance/all-zero reachability,
  exact survival monotonicity, numeric QSD residual `<1e-6`);
  `python3 -m pytest test_a4_survival_scaling.py -q` (8 passed).
- **Exact vs numeric:** all expectations, tables, register exact values and
  residual checks use `Fraction`/integers. Floats are decimal renderings;
  `qsd_numeric_diagnostic` and critical/supercritical convergence checks are
  explicitly labelled numeric/diagnostic. No Monte Carlo, no random seed.
- **Scope limits:** count-lumped symmetric reductions are declared
  specializations, not full multi-type spatial dynamics; `B_n(m)` basal repair
  is supplied; full Lane-C asymptotics in `n` are open; contact-process critical
  exponents on `Z^d` and exact `λ_c` are not solved; no physical/quantum/
  gravity lift, no evolutionary-selection or agency claim; finite-`n`
  exponential lifetime is metastability, not eternal survival.
- **Residual risks:** (i) small-`n` register values may tempt over-extrapolation
  (explicitly refused); (ii) `qsd_numeric_diagnostic` is floating-point and
  only supports qualitative comparisons, with exact identities proven for the
  models where claimed; (iii) `n<=12` contact exact Fractions are exact but
  asymptotic constants rely on cited prior art plus our elementary brackets;
  (iv) Lane-C `L_n(P,L)` exact state spaces grow super-exponentially, so no
  general scaling theorem is claimed here.
