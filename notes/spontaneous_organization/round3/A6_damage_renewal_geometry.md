# A6 — Damage/renewal rates, causal geometry, and lifetime scaling

*Round 3 Program A lane (`a_extinction_scaling`), task A6. Additive note.*
*Artifacts: `experiments/spontaneous_organization/round3/a_extinction_scaling/`.*
*Governing vision: [`DIRECTION.md`](../../../DIRECTION.md); orientation and
operator scope: `notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`
and `notes/spontaneous_organization/round3/orientation.md`. No physical,
quantum, gravitational, agency or evolutionary-selection claim is made. No
audit loop was run. Evidence labels: **[read]**, **[secondary-read]**,
**[metadata]**, **[elementary]**; see `LITERATURE.md`.*

## Report (≤200 words)

Round 3 A6 studies lifetime scaling under damage/renewal rates and causal
geometry in explicit symmetric models, using exact rational formulas and a
matched-budget normalization. For a count chain with damage `δ k^β` and
renewal `ρ k^α`, the exact mean
`E₁=(1/δ)Σ_{j≤n} j^{−β} ∏_{i<j}(λ i^{α−β})`, `λ=ρ/δ`, places lifetimes in a
trichotomy governed by `γ=α−β`: bounded for every `λ>0` when `γ<0`;
superexponential (`log E₁/(n log n)→γ`) when `γ>0`; and at `γ=0`,
bounded for `λ<1`, polynomial/log/bounded at `λ=1` (`Θ(n^{1−α})` for
`α<1`, `log n` for `α=1`, bounded for `α>1`), exponential for `λ>1`. Fixed basal
repair `m` shifts critical scaling to `Θ(n^m)` without moving `λ=1`. For
contact-type renewal on finite graphs, exact lumped/orbit-quotient formulas and
labelled micro checks give matched-budget thresholds (`B=2β|E|/n`): star `0`,
complete `1`, path/ring `2λ_c(Z)` in units of `δ`. Exact tables show
finite-size crossings, and that per-edge comparisons confound geometry with
total capacity. Boundaries separate finite-`n` metastability from declared
infinite measures: finite graphs absorb a.s.; single-seed `ℤ^d` survival needs
`λ>λ_c(ℤ^d)` and critical extinction is a.s.; full-occupancy `ℤ^d` has global
survival `P^V(τ=∞)=1` for every `λ≥0`, with vanishing local density for
`λ≤λ_c(ℤ^d)` and convergence to a nontrivial stationary distribution with
positive fixed-site density for `λ>λ_c(ℤ^d)` (not necessarily full occupancy).
No physical lift is claimed.

---

## 0. Orientation record (`AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? A6 isolates the quantitative lifetime slice: how do
   damage and renewal rates, and the causal geometry over which renewal
   propagates, determine whether lifetimes are bounded, logarithmic,
   polynomial, exponential or truly infinite, and which of these are genuine
   persistence rather than finite-size metastability?
2. **Alternatives and assumptions.** Apparent scaling may be produced by (i)
   the declared process measure (rate-weighted duration versus uniform
   enabled-event count); (ii) the initial condition (uniform single seed versus
   full occupancy); (iii) the budget normalization (fixed per-edge rate
   confounds geometry with total edge capacity; matching average per-node
   capacity `B` removes that total-capacity confound but does not match
   average degree, degree distribution or per-edge rate across graphs);
   (iv) parameters scaled with `n` (`K_n` with `β=c/n`,
   stars with `β=α/√n`); (v) finite-`n` exponential expectations mistaken for
   infinite persistence; (vi) importing a physical lattice, metric or global
   clock. Declared assumptions: finite simple supplied potential graph `G`,
   constant damage rate `δ` per active site, renewal rate `β` per
   active–inactive edge, no spontaneous nucleation, empty set absorbing, and
   explicit infinite-volume hypotheses where invoked. "Geometry" here means
   the declared potential interaction graph and the realized active boundary;
   no physical space, dimension, metric or curvature is identified with it.
3. **Advance, boundary, failure.** Advance for A6: an exact exponent-class
   theorem for the symmetric monomial renewal/failure count chain; explicit
   exact lumped/orbit-quotient formulas and exact rational tables for
   star, complete, path, ring and grid geometries under a matched budget; a
   threshold ordering and matched-average-capacity comparison (which does not
   equalize average degree or degree distribution) isolating geometry
   effects; and a declared-measure boundary catalogue. Boundary results:
   finite-state extinction obstruction; exponential finite-`n` mean is
   metastability; full-occupancy infinite-lattice survival is global and not
   local; per-edge comparison is budget-confounded; star results do not define
   an infinite star process. Failure would be a single scalar lifetime claim
   without measure/initial condition, an unmatched budget comparison, or a
   physical/gravity lift.
4. **Avoiding count/checklist progress.** Exact tables, test and verification
   counts are scaffolding. The conceptual content is the mechanism-to-class map
   (rate exponents and geometry/budget ratios), the exact matched-budget
   comparison, and the separation of finite metastability from declared
   infinite measures. No theorem count is presented as conceptual progress.
5. **Unresolved and redirection.** Exact `λ_c(ℤ^d)` (dimension-indexed;
   `λ_c(Z)` is the `d=1` specialization used for the path/ring thresholds)
   remains a numerical/nonclosed
   constant; critical exponents in finite boxes are quoted from prior art, not
   solved here; heterogeneous/adaptive geometry under matched cost and
   sharp large-deviation prefactors remain open. A6 redirects the next round
   toward budget-matched adaptive geometry, explicit infinite-locally-finite
   host graphs, and distinguishing global from local persistence in any
   candidate "persistent organization" claim.

---

## 1. Models and declared measures

### 1.1 Declared measures (kept separate everywhere below)

- **(M1) Finite rate-weighted time.** A finite graph `G=(V,E)` (or count state
  `0..n`), an initial set `A`, rates `δ>0` (damage) and `β>0` (renewal per
  active–inactive edge if contact, or per active unit if count-lumped). The
  law is the continuous-time Markov chain with those rates; `τ` is the
  absorption time at the empty/all-inactive state; `E_τ` is expected
  rate-weighted duration (a declared process measure, not a global clock).
- **(M2) Finite unit-rate UES event count.** One death event channel per active
  site and one renewal event channel per directed active–inactive edge, chosen
  uniformly among enabled channels (equivalently the embedded jump chain at
  `β=δ=1`). The event count differs from (M1) whenever holding rates differ.
- **(M3) Infinite graph, finite initial set.** A declared locally finite
  infinite graph `Γ` (e.g. `ℤ^d`) and declared law `P^A` from a finite
  nonempty `A`; the object is `P^A(τ=∞)` (global survival) and, where relevant,
  local/strong survival (each site re-infected infinitely often).
- **(M4) Infinite graph, full-occupancy law.** The declared initial law
  `P^V` with every site active. This is a different measure from (M3).
- **(M5) Finite-`n` sequence with `n`-dependent parameters.** For each finite
  `n` the law `P_n` absorbs a.s. Events such as `P_n(τ_n>t_n)→1` are
  statements about a sequence, not a probability on any fixed infinite graph;
  `lim_n` and `t→∞` do not commute.
- **(M6) Quasi-stationary/spectral measure.** For a finite transient block `Q`
  the Perron eigenvalue/QSD gives a conditional timescale `1/λ₁`, which differs
  in general from single-seed and full-occupancy means (Round-2 A4 CE4;
  Darroch–Seneta 1965). Not used as a survival probability here.

### 1.2 Exact birth–death formula (prior art)

For a birth–death chain on `0,1,...,n` with `0` absorbing, `b_n=0`, and positive
rates `b_k,d_k` (`1≤k≤n`), first-step equations give

```
u_n = 1/d_n,     u_k = 1/d_k + (b_k/d_k) u_{k+1}    (k=n−1,...,1)
T(m) = Σ_{k=1}^m u_k,     T(1) = Σ_{j=1}^n (1/d_j) ∏_{i=1}^{j−1}(b_i/d_i).
```

This is the standard exact formula (Doering–Sargsyan–Sander 2005 Eqs. (12)–(15);
Ball–Britton–Neal 2016 Theorem 1 Eq. (2.7)); the recurrence is exact and
reproduced in `models.py`. No priority is claimed.

### 1.3 Symmetric monomial renewal/failure chain `Mpow`

On active count `k∈{0,...,n}`, `0` absorbing, for `k<n`:

```
b_k = ρ k^α,   d_k = δ k^β,   b_n = 0,   α,β ≥ 0, ρ,δ>0.
```

`k` is the number of active sites/functions in a permutation-symmetric
count-lumped world; symmetry is declared, not derived. The factor `ρ` is a
renewal-rate scale, `δ` a damage-rate scale; `λ=ρ/δ` is the only ratio entering
`T`.

### 1.4 Critical renewal plus `m` basal repair `B_n(m)`

```
b_k = λ k + m  (k<n),  b_n=0,   d_k = k.
```

This extends Round-2 A4 `B_n(m)` (`λ=1`) and isolates how a fixed supplied
repair floor changes critical polynomial degree without moving the threshold
(controlled comparison; the `m` channels are supplied, not self-maintained).

### 1.5 Causal-geometry contact/renewal model `CP(G;β,δ)`

For a finite graph `G=(V,E)`, `A⊆V` is the active set. Damage: each active
site deactivates at rate `δ`. Renewal: each active–inactive edge activates the
inactive endpoint at rate `β`, i.e. an inactive `v` with `j` active neighbours
activates at rate `β j`. Empty set absorbing; no spontaneous nucleation. This
is the standard contact process (Harris 1974) with recovery `δ` and per-edge
infection `β`, written in the operational language of local events. Complete
graph `K_n` is exactly count-lumped (`b_k=βk(n−k)`, `d_k=δk`); the star with
`N` leaves is exactly lumped by hub status and leaf count; ring, path and grid
are exactly lumped by their graph automorphism orbits. "Causal geometry" is
thus the declared potential graph and the active–inactive boundary on it.

---

## 2. Exact symmetric monomial formulas and threshold classification

### 2.1 Exact formula and exponent trichotomy (**[elementary]**)

For `Mpow(n;α,β,ρ,δ)`, set `λ=ρ/δ` and

```
t_j = (1/(δ j^β)) ∏_{i=1}^{j−1} (λ i^{α−β}),      E_1(n) = Σ_{j=1}^n t_j,
```

which is the exact `T(1)` formula above. Then

```
t_{j+1}/t_j = λ j^{α−β} (j/(j+1))^β.
```

**Theorem 1 (exponent class theorem).** Let `γ=α−β`.

1. **`γ<0` (renewal exponent below damage exponent).** For every `λ>0`,
   `E_1(n)` increases to a finite limit as `n→∞`: lifetimes are bounded.
   *Proof.* `t_{j+1}/t_j → 0`, so for some `j₀`, ratio `≤1/2` for `j≥j₀`;
   the positive series converges. ∎
2. **`γ>0`.** For every `λ>0`, `E_1(n)` is superexponential:
   `(1/(n log n)) log E_1(n) → γ`.
   *Proof.* `t_{j+1}/t_j → ∞`; eventually ratio `≥2`, so `E_1(n)` lies between
   `t_n` and `2t_n`. `log t_n = (n−1)log λ + γ log((n−1)!) − β log n − log δ
   = γ n log n − γ n + O(n + log n)`; divide by `n log n`. ∎
3. **`γ=0`.** Then `t_j = λ^{j−1}/(δ j^α)` and:
   - `λ<1`: `E_1` is bounded and increases to
     `(1/(δλ)) Li_α(λ) = (1/δ) Σ_{j≥1} λ^{j−1}/j^α` (since
     `t_{j+1}/t_j = λ(j/(j+1))^α → λ<1`); the `1/λ` factor is required
     because `Li_α(λ) = Σ_{j≥1} λ^j/j^α`;
   - `λ=1`: `E_1=(1/δ)Σ_{j=1}^n j^{−α}` with classes
     - `0≤α<1`: `Θ(n^{1−α})` (polynomial);
     - `α=1`: `H_n/δ = (log n + γ_E + O(1/n))/δ` (logarithmic);
     - `α>1`: bounded (`→ ζ(α)/δ`);
   - `λ>1`: `E_1` is exponential: `t_{j+1}/t_j→λ>1`, last term dominates,
     `E_1 ~ (1/δ)(λ/(λ−1)) λ^{n−1} n^{−α}` and
     `(1/n) log E_1 → log λ`.

At `α=β=0`, `δ=1`, `λ=1/2`, the exact finite values are
`E_1(n)=(1/δ)Σ_{j≤n}λ^{j−1}=2(1−2^{−n})→2`; omitting the `1/λ` factor would
incorrectly give `Li_0(λ)/δ=λ/(δ(1−λ))=1`. The exact finite values and the
symbolic limits `2`, `log4=2log2`, `π²/6−(log2)²` for `α=β=0,1,2`, `λ=1/2` are
recorded in `data/results.json` (`subcritical_limit_checks`) and checked in
`verify.py` check 7 and `test_a6.py`.

*Proofs.* All are immediate from the ratio and standard partial-sum classes;
exact finite checks for `α,β∈{0,1,2}`, `λ∈{1/2,1,2}`, `n∈{4,8,16}` are in
`data/results.json` and independently verified (`verify.py` checks 1–5). ∎

**Reading of Theorem 1.** Damage and renewal rates do not enter only through
the ratio `λ`: the *exponents* `α,β` decide whether any finite ratio can
sustain a growing lifetime. `γ<0` collapses every `λ` to bounded lifetime;
`γ>0` is superexponential for every `λ`. Only at the balanced exponent
`γ=0` does a sharp per-capita threshold appear at `λ=1`, and the exponent
`α` then interpolates the critical class from polynomial (`α<1`) through
logarithmic (`α=1`) to bounded (`α>1`). This is a boundary result: a scalar
`λ` alone is not sufficient to classify lifetime scaling.

Representative values at `λ=2` (decimals are renderings; exact fractions in
`data/results.json`):

| `α` | `β` | `γ` | class | `E₁(8)` | `E₁(16)` |
|---:|---:|---:|---|---:|---:|
| 0 | 0 | 0 | exponential supercritical | 255 | 65 535 |
| 0 | 1 | −1 | bounded all `λ` | 3.19365079365 | 3.19452804926 |
| 0 | 2 | −2 | bounded all `λ` | 1.62617543777 | 1.62617543975 |
| 1 | 0 | +1 | superexponential all `λ` | 695 483 | 4.43312622209e16 |
| 1 | 1 | 0 | exponential supercritical | 39.009523810 | 4 422.89799090 |
| 1 | 2 | −1 | bounded all `λ` | 1.84184051398 | 1.84193575526 |
| 2 | 0 | +2 | superexponential all `λ` | 3.285052723e9 | 5.61585193838e28 |
| 2 | 1 | +1 | superexponential all `λ` | 87 956.323810 | 2.77714083638e15 |
| 2 | 2 | 0 | exponential supercritical | 7.27945578231 | 305.095364285 |

Critical identities at `λ=1`: `E₁(n;0,0)=n` (linear), `E₁(n;1,1)=H_n`
(`H₈=761/280`), `E₁(n;2,2)=Σ_{j≤n}j^{−2}` (`<2`; `π²/6` limit). For `γ<0`
the table is already close to the infinite-series limit (`(e²−1)/2 =
3.194528049...` for `(0,1)`), whereas `γ>0` explodes; exact certificates are in
`verify.py` (e.g. `E₁(16;0,1,2)<4`; `t₁₆ ≤ E₁(16;2,1,2) ≤ 3 t₁₆`).

### 2.2 Basal repair at `γ=0` (**[elementary]**, extending Round-2 A4)

For `B_n(m)` (`b_k=λk+m`, `d_k=k`):

```
t_{j+1}/t_j = (λ j + m)/(j+1) → λ.
```

- `λ<1`: bounded for every fixed `m` (geometric tail certificate in
  `verify.py`; e.g. `λ=1/2,m=3,n=16` gives `E₁≈20.82` while the exact bound
  `Σ_{j≤9}t_j+4t_{10}` holds because the ratio is `<3/4` for `j≥10`).
- `λ=1`: `∏_{i<j}(1+m/i)= j(j+1)...(j+m−1)/m!`, so
  `t_j=(j+1)...(j+m−1)/m!`, and `E₁(n)=Θ(n^m)` with leading `n^m/(m·m!)`.
  Exact closed forms for `m=1,2,3`:
  `E₁=n`, `n(n+3)/4`, `n(n²+6n+11)/18` (verified for all `n≤16`; values at
  `n=16`: 16, 76, 322.667).
- `λ>1`: exponential with `(1/n)log E₁→log λ` (e.g. `λ=2,m=1,n=16`:
  `E₁≈19012.5`).

Thus a fixed basal floor changes the *critical* polynomial degree `m` (and
prefactor `m/λ` in the subcritical power-law correction) but does not move the
threshold `λ=1`.

### 2.3 Damage/renewal rate change and measure covariance

Substituting `λ=ρ/δ` gives the exact identities

```
E_1(n;α,β,ρ,δ) = δ^{−1} E_1(n;α,β,λ,1),
E_G(τ;β,δ) = δ^{−1} E_G(τ;β/δ,1).
```

Hence absolute damage/renewal scale only sets the time unit; *ratios* and
*exponents* set the scaling class. Under (M2) UES, common scaling of all rates
leaves the event-count law unchanged, while (M1) rate-weighted time scales as
`1/δ`; the two measures must be declared. Exact example: ring `n=6` at unit
rates (`β=δ=1`, matched budget `B=2`) has rate-weighted uniform-seed mean
`4727/1292 ≈ 3.659` but UES expected event count `91039/5168 ≈ 17.616`.

---

## 3. Causal geometry: exact formulas and matched budgets

### 3.1 Exact finite-geometry formulas

**Complete graph `K_n`.** Exactly count-lumped:
`b_k=βk(n−k)`, `d_k=δk`; with `λ_B=βn/δ` this is the SIS convention of
Doering et al. and Ball et al.:

```
E_1^{K_n} = (1/δ) Σ_{j=1}^n (1/j) ∏_{i=1}^{j−1} λ_B(1 − i/n),
λ_B = β n/δ.
```

Classes as `n→∞` for fixed `λ_B` (`δ=1` in the displayed class limits;
general `δ` multiplies by `1/δ`; Doering et al. §2.2; Ball et al. Lemma 3):
`λ_B<1` bounded to `−log(1−λ_B)/λ_B`; `λ_B=1` `~(1/2)log n` from one seed
(`~1.5687√(π/2)√n` from macroscopic occupancy, Doering Eq. (21)); `λ_B>1`
`(1/n)log E_1→log λ_B−1+1/λ_B>0` (exponential).

**Star `S_N` with `N` leaves.** Exact lumped states `(o,k)`: hub status
`o∈{0,1}` and `k∈{0,...,N}` infected leaves; `(0,0)` absorbing. Write
`A_m=E(1,m−1)` (`m=1,...,N+1`) and `B_m=E(0,m)` (`m=1,...,N`), with `B_0=0`.
First-step equations give the explicit exact linear system

```
(δm + β(N−m+1)) A_m = 1 + δ B_{m−1} + δ(m−1) A_{m−1} + β(N−m+1) A_{m+1},
m(δ+β) B_m = 1 + δm B_{m−1} + βm A_{m+1},
```

with zero-coefficient boundary terms omitted. Hub seed `(1,0)` is `A_1`, leaf
seed `(0,1)` is `B_1`, all-infected `(1,N)` is `A_{N+1}`, and the uniform
single-seed mean is `(A_1 + N B_1)/(N+1)`. The system is solved exactly
(no approximation) by rational linear algebra in `models.py`; star lumping is
verified against all `2^n` labelled micro transition rates for `N=4`.

*Asymptotics (prior art + elementary bridge).* With `λ=β/δ` fixed, Jo (2025)
Theorem 2.1 Eq. (2.1) gives, for `x∈{0,1}×[εN,N]`,
`E_x τ = δ^{−1} κ_λ N^{−1/(1+2λ)} ((1+λ)²/(1+2λ))^N (1+o(1))` and
`(1/N)log E_x τ → c_λ = 2log(1+λ)−log(1+2λ)>0` (Eq. (2.2)).
The theorem is stated for macroscopic leaf occupancy; the single-seed bridge
needs a subexponential, not constant, hitting probability. Let
`q_N(K)=P_{(1,0)}(reach K active leaves before first hub recovery)`,
`K=⌊λN/(λ+1)⌋`, `p_*=λ/(1+λ)`. First-step equations give the exact recurrence
`(λN+1)q_0=λN q_1`,
`(λ(N−k)+k+1)q_k=λ(N−k)q_{k+1}+k q_{k−1}` (`1≤k<K`, `q_K=1`).
Suppressing leaf deaths yields the pure-birth probability
`U_N(K)=∏_{k=0}^{K−1} λ(N−k)/(λ(N−k)+1)`. Because suppressing
downward moves only makes reaching `K` easier, monotone coupling gives
`q_N(K) ≤ U_N(K)`: this is an exact **upper** bound, not a lower bound
(equality at `K=1`). At `N=32`, `λ=1`, `K=16`, `U_N(K)=17/33≈0.5152`
while the exact recurrence gives
`q_N(K)=9502720/27544209≈0.344999<25/68<e^{−1}≈0.367879` (exact rational
certificate `e<68/25` by a finite Taylor sum); the earlier claimed `e^{−1}`
lower bound is therefore false.

A valid lower bound is subexponential. With `T_K` the pure leaf-process hitting
time of `K` leaves and `p(t)=p_*(1−e^{−(1+λ)δt})`, `L_t~Bin(N,p(t))`, we have
`q_N(K)=E[e^{−δT_K}] ≥ e^{−δt}P(L_t≥K)` for every `t>0`. Choosing
`e^{−(1+λ)δt_N}=1/(2p_*√N)` gives `Np(t_N)=Np_*−√N/2`, hence
`P(L_{t_N}≥K)≥P(Bin(N,p(t_N))≥Np_*)→1−Φ(1/(2√(p_*(1−p_*))))=:a_λ>0` (CLT),
so `q_N(K) ≥ a_λ(2p_*√N)^{−1/(1+λ)} = c'_λ N^{−1/(2(1+λ))} = e^{−o(N)}`.
Since `q_N(K)≥e^{−o(N)}`, strong Markov at `T_K` together with Jo's uniform
lower estimate from the macroscopic state `(1,K)` gives
`E_{(1,0)}τ≥exp(N(c_λ−o(1)))`; monotonicity gives the matching upper bound
`E_{(1,0)}τ≤E_{(1,K)}τ`. From a leaf seed, the hub is
infected before leaf recovery with probability `λ/(λ+1)`; the resulting
hub-plus-one-leaf state lies between the hub-seed and macroscopic states, so
monotonicity and the same bridge give matching bounds. Hence the single-seed
and uniform-seed means have the same log rate `c_λ`. Exact probabilities and
the upper-bound comparison for several `(N,λ,K)` are stored in
`data/results.json` (`star_single_seed_bridge`) and independently recomputed in
`verify.py`. **[elementary bridge + read Jo Thm 2.1]**

*Sparse-budget star.* Huang–Durrett (2020) Lemma 4 / §1.4: with `N` leaves and
`λ=α/√N`, `E_{K,1}T_{0,0} ≤ e^{2α²} log N` at `K≈λN/(λ+1)`, and the time to
reach `K` from full occupancy is `O(log N)`; hence star survival is only
`O(log N)` at `λ=α/√N`. Exponential star lifetime therefore requires `λ>0`
independent of `N`; the crossover is at `λ≍1/√N`. **[read]**

**Path `P_n`, ring `C_n`, grid `2×3`.** No count lumping; exact orbit-quotient
chains under graph automorphisms (dihedral for `C_n`, reflection for `P_n`,
row-swap/column-reversal for the grid). Quotient invariance is checked on every
micro state; full `2^6` labelled micro solves match stored values. Classes for
path/ring: threshold is `λ_c(Z)`, the contact-process critical value on `ℤ`
(per-neighbour convention). For `λ<λ_c(Z)`: from full occupancy on finite boxes
`τ/log n→const>0` in probability (Mountford et al. §1 citing DL88);
from a single finite seed extinction is fast/bounded. At `λ=λ_c`: for boxes started from full occupancy,
`τ/n→∞` and `τ/n^4→0` in probability (Mountford et al. §1, where
`τ=τ^{\underline{1}}` is full occupancy; `λ_c` extinction is a.s. from any
finite seed, Bezuidenhout–Grimmett). For `λ>λ_c(Z)`: full-occupancy
exponential lifetimes uniformly over bounded-degree trees and graphs with a
bounded-degree spanning tree (Mountford et al. Theorems 1.1–1.3; `P_n` is a
tree, `C_n` has spanning tree `P_n`); for path/ring a single-seed exponential
lower bound follows by the standard positive-probability growth-to-full-
occupancy bridge and attractiveness, not by a critical transfer.
The finite-box scaling statements are at fixed `λ=β/δ` and full occupancy on
path boxes `P_n` (`d=1` of Mountford et al.); for `C_n` the supercritical
class follows from the bounded-degree spanning tree `P_n`, while at fixed
critical `λ=λ_c` only the monotone lower bound `τ/n→∞` transfers by
`P_n⊂C_n` (the ring upper bound is not separately claimed). Under matched
`B`, `β_n` is `n`-independent for the ring (`β=B/2`) but size-dependent for
the path (`β_n=B n/[2(n−1)]`), which matters at `b=b_c` (see §3.3). **[read + secondary-read for BG]**

### 3.2 Matched budget normalization

At fixed per-edge rate `β`, graphs with different edge counts have different
total renewal capacity: `|E(K_n)|/|E(C_n)|=(n−1)/2`. Comparing them at equal
`β` therefore confounds geometry with total budget. Define the **average
per-node potential renewal capacity**

```
B = 2 β |E| / n.
```

Equivalently, `B` is the expected initial total activation rate from a
uniformly random single active seed: `(1/n) Σ_v β deg(v) = B`. Matching `B`
across graphs removes the edge-count confound; `β = B n/(2|E|)`:

| geometry | `|E|` | average degree `2|E|/n` | `β` at matched `B` |
|---|---:|---:|---:|
| ring `C_n` | `n` | `2` | `B/2` |
| path `P_n` | `n−1` | `2−2/n` | `B n/(2(n−1))` |
| star `S_{n−1}` | `n−1` | `2−2/n` | `B n/(2(n−1))` |
| complete `K_n` | `n(n−1)/2` | `n−1` | `B/(n−1)` |
| grid `2×3` | 7 | `7/3` | `3B/7` |

Dimensionless budget is `b=B/δ`. The matched quantity is
`B=β·(2|E|/n)=β·average degree`, the average per-node potential renewal
capacity (equivalently the expected initial total activation rate from a
uniformly random single active seed); matching `B` does **not** match average
degree, degree distribution, maximum degree or per-edge rate. In particular,
ring `C_n` and star `S_{n−1}` do **not** have the same average degree: ring has
`|E|=n`, average degree `2` and `β=B/2`, while star has `|E|=n−1`, average
degree `2−2/n` and `β=B n/(2(n−1))`. At `n=8` these are average degrees
`2` versus `7/4` and per-edge rates `B/2` versus `4B/7` (ratio `8/7`). Path
`P_n` shares `|E|=n−1`, average degree `2−2/n` and matched `β` with the star
but differs in degree distribution (maximum degree `2` versus `n−1`) and
diameter (`n−1` versus `2`). Thus ring-versus-star at matched `B` equalizes
average per-node capacity and the uniform-seed initial activation rate, while
retaining residual average-degree (`2/n`) and per-edge (`n/(n−1)`) differences
that vanish as `n→∞`; it is a matched-average-capacity low-diameter-versus-
geometric comparison, not a matched-average-degree one. Exact accounting is in
`data/results.json` (`degree_budget_accounting`) and verified in `verify.py`
check 23. (**Note:** the unit-rate UES table in `results.json` has one channel
per edge, i.e. it is *per-edge* matched, not `B`-matched; complete has `n/2`
times more capacity and its huge event counts at `n=8`—27 399 versus ring
20.64—are a budget-confounding illustration, not a matched comparison.)

### 3.3 Matched-budget threshold classification

Using `b=B/δ`:

| geometry | exact/normalized threshold | lifetime scale from one seed | full-occupancy scale |
|---|---|---|---|
| star `S_{n−1}` | `b_c=0` (exp for every fixed `b>0`); crossover `b≍2/√n` | `exp(c_λ n)` with `λ→b/2` (Jo); `O(log n)` at `b=Θ(1/√n)` (Huang–Durrett) | same exp scale |
| complete `K_n` | `b_c=1` (`λ_B=b n/(n−1)→b`) | `b<1` bounded; `b=1` critical `~(1/2)log n`; `b>1` `exp(n g(b))`, `g(b)=log b−1+1/b` | `b<1` `Θ(log n)`; `b=1` `Θ(√n)`; `b>1` same exp scale |
| ring `C_n` | `b_c=2λ_c(Z)`; `β=b/2` (size-independent) | `b<b_c` bounded (finite seed); `b=b_c` finite seed dies out a.s. on `ℤ` at fixed `β=λ_c` (no finite-box single-seed critical law asserted); `b>b_c` `exp(Θ(n))` | `b<b_c` `Θ(log n)`; `b=b_c` fixed-rate `β=λ_c`: path-box critical law `τ/n→∞`, `τ/n^4→0` cited; `P_n⊂C_n` transfers only the lower bound `τ/n→∞` to the ring; `b>b_c` `exp(Θ(n))` |
| path `P_n` | `b_c=2λ_c(Z)`; `β_n=b n/[2(n−1)]→b/2` (size-dependent) | `b<b_c` bounded (eventually subcritical); `b=b_c` fixed-`λ_c` extinction a.s. on `ℤ` from finite seed, but matched `β_n=λ_c n/(n−1)>λ_c` at every finite `n` (no finite-box single-seed critical law asserted); `b>b_c` `exp(Θ(n))` | `b<b_c` `Θ(log n)`; `b=b_c` matched `β_n=λ_c n/(n−1)>λ_c` and finite-n critical budget `2λ_c(n−1)/n<b_c`: only monotone lower bound `τ_n/n→∞` (and `Eτ_n/n→∞`) transfers from fixed-`β=λ_c` full-occupancy box; `τ_n/n^4→0` not transferred/claimed; coarse upper `Eτ_n=exp(O(n))`; `b>b_c` `exp(Θ(n))` |

Ordering: `b_c(star)=0 < b_c(complete)=1 ≤ b_c(path/ring)=2λ_c(Z)`.
The right inequality is rigorous from the standard branching/first-moment bound
`λ_c(Z)≥1/2`; it is strict under the standard numerical estimate
`λ_c(Z)≈1.6489` (per-neighbour convention; orientation only, not load-bearing),
giving `2λ_c(Z)≈3.2978`. Thresholds are stated in units of `δ`; since
`E_{δ,β}=δ^{−1}E_{1,β/δ}`, increasing `δ` at fixed `b=B/δ` leaves the table
unchanged and only rescales time.

**Path matched-rate qualification.** At matched budget the ring and path share
the limit threshold `b_c=2λ_c(Z)` but not the finite-`n` critical rate. Set
`δ=1` for the displayed rates (general `δ` rescales `β` and time as in §2.3
while `b=B/δ` is unchanged). For the path,
`β_path(n)=b n/[2(n−1)]=(b/2)n/(n−1)`, so at `b=b_c` one has
`β_path(n)=λ_c n/(n−1)=λ_c+λ_c/(n−1)>λ_c` for every finite `n`; equivalently
the finite-`n` critical budget is `b_c^{path}(n)=2λ_c(n−1)/n<b_c` (exact
algebra in `data/results.json`, `matched_rate_boundary`, verified in
`verify.py` check 24; `c=3/2` there is an arbitrary rational placeholder for
`λ_c`, not a numerical estimate). The fixed-rate critical finite-box statement
of Mountford et al. §1 is at fixed `λ=λ_c(Z)` and full occupancy
`τ=τ^{\underline{1}}` on boxes `{0,…,n}^d` (`d=1` is the path): `τ/n→∞` and
`τ/n^4→0` in probability. Let `τ_n^{P_n}(β)` be the full-occupancy extinction
time on the path at rate `β`. For the matched path at `b=b_c`, monotone
coupling gives `τ_n^{P_n}(β_path(n))≥τ_n^{P_n}(λ_c)` pathwise, so
`τ_n/n→∞` in probability—and, for nonnegative variables, `Eτ_n/n→∞`—transfers
from the fixed-rate critical law; the upper bound `τ_n/n^4→0` does **not**
transfer (`β_path(n)>λ_c`) and is not claimed. A coarse upper bound
`Eτ_n=exp(O(n))` follows by comparison with any fixed `β'>λ_c` for large `n`
(supercritical finite-box regime). At any fixed `b<b_c` or `b>b_c`, the path
rate satisfies `β_path(n)→b/2` strictly below or above `λ_c`, so comparison
with fixed subcritical/supercritical rates applies for large `n` (log scale /
`exp(Θ(n))`). For the ring at `b=b_c`, `β=b/2=λ_c` is fixed and
size-independent; the cited box statement is literally for path boxes, and
`P_n⊂C_n` transfers only the monotone lower bound `τ/n→∞` to `C_n`; the ring
upper bound is not separately claimed. No finite-box single-seed critical law
is asserted in either geometry.

**Important qualification.** A lower threshold does not imply a larger
exponential rate at every budget. At matched `B=4` (`δ=1`), complete graph
rate `g(4)=log4−1+1/4≈0.6363` exceeds star rate
`c_2=2log3−log5≈0.5878`, and exact values at `n=16` already show complete
`E_1≈11 468` greater than star `E_1≈5 470`; at `B=2` star (`≈40.5`) exceeds
complete (`≈24.3`). Geometry changes thresholds and rates differently across
the budget axis.

**Critical initial-law boundary.** Mountford et al. explicitly define
`τ=τ^{\underline{1}}` as the extinction time from full occupancy; the critical
finite-box bounds `τ/n→∞` and `τ/n^4→0` are therefore full-occupancy
statements, not single-seed statements. At the fixed critical rate
`λ=λ_c(Z)` on `ℤ`, a single finite seed dies out a.s.
(Bezuidenhout–Grimmett, §5.2), so no critical single-seed
infinite-volume persistence exists; by contrast the full-occupancy law on `ℤ`
has `τ=∞` a.s. for every `λ≥0` (§5.3). The same initial-law sensitivity is
already visible in the exact finite complete-graph model: at matched critical
budget `b=1` (`λ_B=n/(n−1)→1`), one seed gives `~(1/2)log n` whereas
macroscopic occupancy gives `Θ(√n)` (Doering et al. Eq. (21); Ball et al.
Lemma 3). Exact `K_n` values at `B=1` for `n=8,16,32,64` are in
`data/results.json` (`initial_law_boundary`) and checked in `verify.py`
check 8. Thus critical lifetime scaling is indexed by the declared initial
distribution and limit order (M3–M5), not by `b` alone.

---

## 4. Exact finite tables and matched-budget comparisons

All values below are exact rationals in `data/results.json` (decimals shown
only for readability). `δ=1`.

**Geometry, `n=8`, matched budget `B`; uniform single seed (`E_uni`) and all
infected (`E_all`):**

| geometry | `B` | `β` | `E_uni` | `E_all` |
|---|---:|---:|---:|---:|
| ring `C₈` | 1/2 | 0.250 | 1.301660674 | 3.418531934 |
| ring `C₈` | 1 | 0.500 | 1.763360142 | 4.408181981 |
| ring `C₈` | 2 | 1.000 | 3.912482304 | 8.365469185 |
| ring `C₈` | 4 | 2.000 | 34.88273038 | 51.99007887 |
| path `P₈` | 1/2 | 0.2857 | 1.299728112 | 3.417113587 |
| path `P₈` | 1 | 0.5714 | 1.746225484 | 4.385591627 |
| path `P₈` | 2 | 1.1429 | 3.621256078 | 7.938952467 |
| path `P₈` | 4 | 2.2857 | 24.96154748 | 39.22963516 |
| complete `K₈` | 1/2 | 0.07143 | 1.345816927 | 3.508767791 |
| complete `K₈` | 1 | 0.14286 | 2.040620830 | 4.917720508 |
| complete `K₈` | 2 | 0.28571 | 6.776139194 | 12.80164409 |
| complete `K₈` | 4 | 0.57143 | 98.46988075 | 133.7748904 |
| star `S₇` | 1/2 | 0.2857 | 1.388493211 | 3.610448613 |
| star `S₇` | 1 | 0.5714 | 2.166337280 | 5.171379957 |
| star `S₇` | 2 | 1.1429 | 6.627420263 | 12.70519409 |
| star `S₇` | 4 | 2.2857 | 64.85498568 | 93.44532515 |

Observations (exact values in JSON; no finite-`n` claim is substituted for the
asymptotic theorems):

- `E_all ≥ E_uni` in every row (monotonicity in initial set; verified exactly).
- Degree/budget accounting at `n=8`: ring `C_8` has average degree `2` and
  `β=B/2`; star `S_7` has average degree `7/4` and `β=4B/7` (per-edge ratio
  `8/7`, `|E|=7` vs `8`). Path `P_8` shares average degree `7/4` and
  `β=4B/7` with star but has degree distribution `{1:2,2:6}` and diameter `7`
  vs star `{1:7,7:1}` and diameter `2`. `B=2β|E|/n` matches average capacity,
  not average degree; exact rows in `degree_budget_accounting`.
- At `B=1/2` all geometries are finite and modest; asymptotically complete is
  subcritical bounded and ring subcritical bounded/log, while star (fixed
  `λ≈B/2`) is exponential but with tiny rate `c_{1/4}=2log(5/4)−log(3/2)≈0.0408`
  per leaf, so `n=8` cannot display its eventual dominance.
- At `B=2` (above the complete threshold `1`, below the ring threshold
  `≈3.30`), star `6.63` and complete `6.78` exceed ring `3.91` and path
  `3.62`; by `n=16`, star `40.47` exceeds complete `24.31`, and complete's
  `B=2` ratio is still supercritical-with-small-rate.
- At `B=4` (above all thresholds) complete exceeds star at `n=16`, consistent
  with the rate comparison `g(4)>c_2` above.
- Star hub versus leaf seed at `n=8, B=2`: hub `9.658`, leaf `6.195`, uniform
  average `6.627`; initial-site heterogeneity is real but both orbital seeds
  have the same exponential log rate (single-seed bridge in §3.1).
- Exact small-`n` values do not determine asymptotic class; the classification
  comes from exact formulas plus cited theorems, and the tables are consistency
  and boundary illustrations. This repeats the Round-2 A4 caution.

**Unit-rate UES event counts (declared measure M2, per-edge channels, `n=6`,
not matched-`B`):** ring `91039/5168≈17.616`, path `≈10.241`, star
`4406/273≈16.139`, grid `≈31.897`, complete `651`. Complete has `n(n−1)/2`
edge channels versus `n` for ring; the event counts illustrate both the
different declared measure and the per-edge budget confound. At `n=8`
complete UES uniform-seed count is `27 399` versus ring `20.645`.

**Monomial exact table** is in §2.1; full 81-row table and basal 18-row
table are in `data/results.json`. Every stored value is recomputed in
`verify.py` by independent product-sum/dense solves.

---

## 5. Boundary: finite metastability vs true infinite persistence

### 5.1 Finite graphs always absorb a.s.

For any finite graph `G` and `β,δ>0`, the empty set is absorbing and reachable
from every state by repeatedly choosing deaths (probability positive). The
finite-state absorption argument (Round-2 A1/A2; classical finite Markov chain)
gives `P(τ<∞)=1` and `E[τ]<∞` for every finite `n`, `β,δ`. This includes every
`K_n` with `β=c/n`, every star at any fixed `β`, and every finite path/ring at
any `λ`. Hence exponential or larger finite-`n` means (e.g. complete `c>1`,
star fixed `β`, path/ring `β>λ_c(Z)`) are **metastability**, never infinite
persistence. Conversely, a finite closed non-extinct class (e.g. the no-decay
variants of Round-2 A1) yields positive survival only by removing the damage
channel; that is a degenerate model boundary, not persistence under damage.

### 5.2 Infinite graph, finite seed (M3)

On `ℤ^d`, Harris (1974) established `0<λ_c(ℤ^d)<∞`; from any finite nonempty
seed `A`, `P^A(τ=∞)>0` iff `λ>λ_c(ℤ^d)`; at `λ=λ_c(ℤ^d)` extinction is a.s.
(Bezuidenhout–Grimmett 1990; stated for all `d≥1` via Velasco 2026 §2.2).
For `λ>λ_c(ℤ^d)`, survival is strong (`P(∀x,∀t,∃t'>t: x infected)>0`, Mountford
et al. §1). On the infinite `(d+1)`-regular tree with `d≥2` there are two
thresholds `λ₁<λ₂`: `λ≤λ₁` dies out; `λ∈(λ₁,λ₂]` survives **weakly**
(`P(τ=∞)>0` but each fixed site eventually permanently healthy a.s.);
`λ>λ₂` survives strongly (Pemantle 1992, as recalled in Mountford et al. §1 and
Huang–Durrett p.160). Thus "survives" on an infinite graph must be declared as
global versus local/strong; a positive `P(τ=∞)` can coexist with local
extinction.

### 5.3 Infinite graph, full-occupancy law (M4) — an elementary boundary

**Claim.** On an infinite locally finite graph (e.g. `ℤ^d`), under the
full-occupancy initial law `P^V`, `P^V(τ=∞)=1` for every `λ≥0`, while for
`λ≤λ_c(ℤ^d)` the fixed-site infection probability tends to 0.

*Proof.* At `λ=0`, each site recovers independently at rate 1: recovery times
`T_x` are i.i.d. `Exp(1)`. For any `t≥0`, infinitely many sites have `T_x>t`
a.s. (Borel–Cantelli), so the infected set at time `t` is infinite a.s. and
`τ=∞` a.s. By monotonicity in `λ` (couple Harris systems by adding infection
arrows), `P^V(τ=∞)=1` for every `λ≥0`. For `λ≤λ_c(ℤ^d)`, self-duality gives
`P^V(x infected at time t) = P^{ {x} }(τ>t)`, which tends to 0 as `t→∞` because
a finite seed dies out a.s. at and below `λ_c(ℤ^d)`. ∎ **[elementary]**

This is a **global** survival statement under a different (non-finite,
translation-invariant) initial law; it is compatible with subcritical local
extinction and with finite-box `τ/log n→const` (Mountford et al. §1). It must
not be cited as localized persistence of an organization. Likewise, for
`λ>λ_c(ℤ^d)` the full-occupancy law converges to a nontrivial stationary distribution
(Harris 1974, as stated in Huang–Durrett p.160), not necessarily to a
delta-distribution on full occupancy.

### 5.4 Limit-order and no-legal-measure cautions (M5)

- **`K_n` with `β=c/n`, `c>1`.** For each finite `n`, `P_n(τ=∞)=0`; yet
  `E_n` is exponential with rate `g(c)=log c−1+1/c`, and
  `P_n(τ>e^{bn})→1` for suitable `b` **for the declared macroscopic/full-
  occupancy initial law** `P_n`. A single finite-seed law has a fixed positive
  early-extinction probability and therefore does not give `P(τ>e^{bn})→1`
  without conditioning or an explicit survival-probability factor. There is no
  locally finite infinite
  graph whose contact process is the `K_n` limit; the mean-field ODE/density is
  a moment closure, not a probability measure. One may state the finite-`n`
  event, not "the infinite complete graph survives".
- **Star fixed `β>0`.** Every finite `S_N` absorbs a.s.; Jo's Theorem 2.1 gives
  finite but exponentially large expectation for macroscopic initial states,
  and our subexponential-probability bridge gives the same log rate for single
  seeds. The initial-law discussion must distinguish a **hub seed** from a
  **leaf seed**. At unit rates (`β=δ=1`) a single hub seed `(1,0)` has
  first-event extinction probability `1/(N+1)` (hub recovery before any of the
  `N` leaf infections; `1/(1+λN)` for general `λ=β/δ`), whereas a leaf seed
  `(0,1)` has first-event extinction probability `1/2` (`1/(1+λ)` generally),
  independent of `N`. Conditional on the hub surviving any fixed positive
  interval `[0,t]`, the leaves evolve as independent two-state chains: the
  number infected at time `t` is `Bin(N,p_t)` with
  `p_t=(β/(β+δ))(1−e^{−(β+δ)t})>0`, so
  `P(L_t≥εN | hub survives [0,t])→1` for every `0<ε<p_t` (law of large
  numbers/Chernoff). Thus a macroscopic leaf population forms with high
  probability given positive hub survival; macroscopic initialization is
  **not** necessary for hub-seed high-probability exponential survival, and
  the earlier necessity claim is withdrawn. For a leaf seed the fixed positive
  first-event extinction probability `1/(1+λ)` precludes an unconditional
  `P_n(τ>e^{bn})→1`: `P_n(τ>e^{bn}) ≤ λ/(1+λ)+e^{−(β+δ)e^{bn}}` without
  conditioning or a survival factor (Jo's Theorem 2.1 itself is stated for
  macroscopic leaf occupancy). Exact first-event and conditional binomial
  values are in `data/results.json` (`star_initial_law_boundary`) and
  `verify.py`. There is no standard locally
  finite infinite star graph: with infinitely many leaves an active hub has
  unbounded total activation rate. A declared infinite construction is
  required before any "infinite star persistence" claim. The legitimate
  locally finite infinite analogue of hub-driven threshold collapse is a
  Galton–Watson tree with subexponential offspring, where `λ₂=0`
  (Huang–Durrett Theorem 1.4, p. 163), while bounded-degree regular trees keep
  `λ₂>0`.
- **Path/ring finite `n→∞`.** For `β>λ_c(Z)`, `E_n` is exponential and
  `P_n(τ=∞)=0` for each `n`; on `ℤ` from a finite seed `P(τ=∞)>0`. The limit
  `lim_n (1/n)log E_n` is a metastability rate, not `log P(τ=∞)`; one cannot
  interchange `lim_n` and `t→∞` or read infinite survival off a finite-`n`
  expectation. For `β<λ_c(Z)`, finite-box full-occupancy `τ_n~c log n`
  diverges while the infinite full-occupancy law has `τ=∞` a.s.; both are
  consistent because the order of `n→∞` and `t→∞` differs. Under matched `B`
  the path rate is `β_n=B n/[2(n−1)]`, not fixed; at `b=b_c=2λ_c` (δ=1
  units) it is `β_n=λ_c n/(n−1)>λ_c` for every finite `n`, so the fixed-rate
  critical finite-box bounds are not transferred directly (only the monotone
  `τ/n→∞` lower bound is; §3.3).
- **QSD/spectral.** A finite transient generator's Perron eigenvalue gives a
  conditional QSD timescale `1/λ₁`, distinct from single-seed and
  full-occupancy expectations (Round-2 A4 CE4; Darroch–Seneta 1965). It is not
  a survival probability and is not used as one here.

### 5.5 Summary of legal infinite-persistence criteria

A claim of "true infinite persistence" in this family is legal only if it
declares (i) an infinite locally finite graph or an explicit limiting
sequence; (ii) the initial law (finite seed, full occupancy, product measure,
etc.); (iii) the graph/parameter scaling if any; and (iv) whether persistence
is global (`P(τ=∞)>0`), strong local, or stationary-measure persistence. Under
those declarations the sharp thresholds available here are: `λ>λ_c(ℤ^d)` for
single-seed `ℤ^d` (critical extinction a.s.); `λ>λ₂` for strong local survival
on regular trees (`λ∈(λ₁,λ₂]` weak); and the finite-`n` exponential rates of
`K_n`, star and path/ring are metastability only. No physical-lift claim is
made from any of these.

---

## 6. Prior art, evidence labels and novelty

Full ledger with URLs and equation/page locators: `LITERATURE.md`.

- **[read]** Doering, Sargsyan & Sander (2005), arXiv:q-bio/0401016, ar5iv HTML:
  §2.1 Eqs. (10)–(15) exact birth–death mean; §2.2 Eqs. (19), (21), (23)
  supercritical/critical/subcritical asymptotics; §3.1 SIS table and Eqs.
  (24)–(27). Used for exact mean and SIS classes.
- **[read]** Ball, Britton & Neal (2016), arXiv:1408.0641 HTML: §2 Theorem 1
  Eqs. (2.7)–(2.9); §3.2.1 Eq. (3.11); Lemma 3 Eqs. (3.12)–(3.14). Used for
  exact SIS mean, refined asymptotics and products.
- **[read]** Mountford, Mourrat, Valesin & Yao (2016), arXiv:1203.2972 HTML:
  §1 finite graphs die out, `ℤ^d` critical value and survival iff supercritical,
  tree thresholds `λ₁<λ₂` with weak survival `(λ₁,λ₂]`, finite-box regimes
  (`τ/log n→const` subcritical; `τ/n→∞`, `τ/n⁴→0` critical; exponential
  supercritical); Theorems 1.1–1.3 for bounded-degree trees and graphs with
  bounded-degree spanning trees. Used for path/ring classes and tree
  boundary. The finite-box critical bounds are at fixed `λ=λ_c(Z)` and full
  occupancy `τ=τ^{\underline{1}}` on path boxes; they are not near-critical
  statements for `λ_n↓λ_c` and are not directly transferred to the matched
  path rate `β_n=λ_c n/(n−1)>λ_c` (§3.3).
- **[read]** Huang & Durrett (2020), ALEA 17:159–182 PDF: pp. 159–164
  Harris `λ_c(ℤ^d)`, star state/rates, Lemma 4, sparse-star `λ=α/√n` upper bound,
  Galton–Watson `λ₂=0`; pp. 164–166 finite-graph regimes and star crossover.
  Used for star sparse budget and infinite-tree boundary.
- **[read]** Jo (2025), arXiv:2405.09501 HTML: §2 star model and Theorem 2.1
  Eqs. (2.1)–(2.2). Used for star exponential rate `c_λ`; our single-seed
  bridge is elementary and labelled as such.
- **[secondary-read]** Bezuidenhout & Grimmett (1990), Ann. Probab.
  18:1462–1482 (scanned PDF not text-extractable); theorem statement read from
  Velasco (2026), ALEA 23:43–61 §2.2 p. 46 **[read]** and Huang–Durrett p.164
  **[read]**. Used for extinction at `λ_c(ℤ^d)` (all `d≥1`; `d=1`
  specialization `λ_c(Z)`).
- **[metadata + read statements]** Harris (1974), Ann. Probab. 2:969–988;
  `0<λ_c(ℤ^d)<∞` and nontrivial stationary limit read in Huang–Durrett pp. 159–160.
  Used for the `ℤ^d` threshold.
- **[elementary]** full-occupancy `P^V(τ=∞)=1` argument; `λ_c(ℤ^d)≥1/(2d)`
  first-moment/branching bound (`d=1` specialization `λ_c(Z)≥1/2`); all
  exponent-class proofs; all exact tables and
  lumping/orbit-quotient checks.

**Novelty position.** The exact birth–death mean, SIS asymptotics, contact
process thresholds and finite-graph exponential-lifetime theorems, star
Eyring–Kramers rate and critical extinction are established prior art. The A6
contribution is the explicit exact synthesis: the exponent-class theorem for
the symmetric monomial chain (`γ=α−β`), the matched-budget normalization and
exact finite tables for five geometries with independent micro checks, the
threshold ordering and finite-size/rate-crossing observations, and the
declared-measure boundary catalogue. No broad priority claim and no new
general infinite-volume theorem is claimed.

---

## 7. Validation, scope, residual risks

**Files** (all under permitted paths):
`experiments/spontaneous_organization/round3/a_extinction_scaling/{models.py,study.py,verify.py,test_a6.py,README.md,LITERATURE.md,data/results.json}`
and this note.

**Commands run** (with `PYTHONDONTWRITEBYTECODE=1`, workspace directory):

- `python3 study.py` → writes deterministic `data/results.json` (~10 s);
  self-consistency failures: 0.
- `python3 verify.py` → `VERIFY A6 PASS`, 24 exact check groups: independent
  product-sum/dense birth–death recomputation of all monomial and basal rows,
  exact boundedness/domination certificates, symbolic/exact subcritical-limit
  factor verification, critical-threshold initial-law boundary recomputation,
  exact star single-seed bridge recomputation (independent dense first-step
  solves; suppressed-death product verified as an upper bound, not a lower
  bound; exact `N=32, λ=1, K=16` probability `9502720/27544209<25/68<e^{−1}`),
  star initial-law boundary recomputation (hub vs leaf first-event extinction
  and conditional binomial leaf tail), matched-budget identity, full
  recomputation of stored geometry rows (ring/path/grid quotient, complete
  product formula, star local dense equations), orbit-invariance on every
  micro state, star lumping on all 32 labelled N=4 micro states, independent
  `2^6=64`-state full micro solves for all five geometries (time and UES
  events), rate-rescaling identities, measure-distinction check, numeric flags,
  degree/budget accounting (ring vs star at `n=8`: average degree `2` vs
  `7/4`, `β=B/2` vs `4B/7`, ratio `8/7`; path shares star's average degree
  `7/4` but differs in degree distribution/diameter), and matched-rate boundary
  (ring `β=b/2` size-independent; path `β_n=b n/[2(n−1)]` size-dependent;
  at `b_c` path rate `>λ_c` and finite-`n` critical budget `<b_c`; only the
  monotone full-occupancy `τ/n→∞` lower bound transfers).
- `python3 -m pytest -q -p no:cacheprovider test_a6.py` → 15 passed.

**Exact vs numeric.** All expectations, tables, lumping/orbit checks and
residual identities use `Fraction`/sympy `QQ`. Decimals are renderings.
Numeric fields are explicitly labelled diagnostics: Ball/Doering SIS large-`n`
ratios (subcritical/supercritical near 1 at `n=256`), and small-`n` star
`(1/N)log E_all` compared with Jo `c_λ` (within `0.2` at `n≤16`); neither is
load-bearing.

**Scope limits / residual risks.**

- Exact computations are finite: the main geometry tables use `n≤16` (ring
  `n≤10`, path `n≤8`); the monomial subcritical-limit and complete-graph
  initial-law boundary checks extend to `n≤64`. Asymptotic classes rest on
  cited theorems plus Theorem 1, not on small-`n` fits. Small-`n` tables show
  crossings and finite-size caution.
- `λ_c(ℤ^d)` is not solved; thresholds are dimension-indexed, with the A6
  path/ring (`d=1`) thresholds stated in terms of `λ_c(Z)` (orientation
  numeric `≈1.6489` is non-load-bearing). Critical finite-box exponents are
  quoted from Mountford et al.'s account of prior art, with citation keys not
  independently expanded; those critical bounds are full-occupancy statements
  (Mountford et al. define `τ=τ^{\underline{1}}`) and are not transferred to
  single seeds.
- Bezuidenhout–Grimmett primary PDF was a non-extractable scan; theorem status
  rests on accessible peer-reviewed restatements (Velasco §2.2; Huang–Durrett
  p.164). Pemantle (1992) original PDF was blocked (HTTP 403); tree thresholds
  are read from Mountford et al. §1 and Huang–Durrett p.160.
- The star single-seed bridge is asymptotic and elementary; Jo's theorem is
  stated for macroscopic leaf occupancy. Suppressed leaf deaths give only an
  upper bound, not a lower bound; the valid lower bound uses the exact
  recurrence and a binomial-time estimate giving a polynomial probability
  `q_N(K)≥c N^{−1/(2(1+λ))}=e^{−o(N)}`, sufficient for the exponential log
  rate. We claim only the exponential log rate for single seeds, not the sharp
  polynomial prefactor.
- `m` basal channels are supplied external maintenance, not self-maintained
  structure; `B` matching is one natural budget choice, not the only possible
  one. Matched `B` equalizes average per-node capacity but not average degree
  or degree distribution: at `n=8`, ring `C_8` and star `S_7` have average
  degrees `2` and `7/4` (per-edge rates `B/2` and `4B/7`). Path matched-rate
  `β_n=b n/[2(n−1)]` is size-dependent; at `b_c` the fixed-rate critical
  upper bound `τ/n^4→0` is not transferred and no finite-box single-seed
  critical law is asserted. Adaptive/heterogeneous geometry under matched cost
  remains open.
- No infinite star process is defined; no physical/quantum/gravity lift,
  evolutionary-selection or agency claim is made.
