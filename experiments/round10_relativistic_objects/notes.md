# Round-10 lane `relativistic-objects` — localized QCA modes, group velocity, velocity addition, and the Round-9 moving-object link

Owner: `round10-relativistic-objects` (`experiments/round10_relativistic_objects/`,
`tests/test_round10_relativistic_objects.py`). Round 10.

Status labels used below: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.  Every number in
`data/results.json` is exact rational (`Q`), Gaussian rational (`Q(i)`),
Laurent polynomial over `Q` in `z = exp(i k)`, or a truncated formal power
series over `Q`; no floating point is used anywhere in the lane.  Bounded
scans are finite statements and are never presented as asymptotic proofs.

## 1. Declared model and conventions

- **Local Hilbert space / lattice:** `H_site = C^2` (d=2 coin/spinor); infinite
  line `Z` for the Fourier/Bloch symbol and dispersion; periodic ring `Z_N`
  (`N = 8, 16, 64`) for exact finite evolution.
- **One-step unitary (coin then conditional shift):**
  `U = S (C tensor I)` with coin
  `C(theta) = [[cos theta, -sin theta], [sin theta, cos theta]]`,
  `S = |0><0| tensor T_+ + |1><1| tensor T_-`,
  `(T_+ psi)_j = psi_{j-1}` (right shift), `(T_- psi)_j = psi_{j+1}`
  (left shift).  The canonical massive coin is
  `cos theta = 3/5`, `sin theta = 4/5`, `theta in (0, pi/2)`; the massless
  Weyl special case is `theta = 0` (`C = I`).
- **Boundary condition:** periodic ring for finite exact evolution; Bloch
  (infinite-line) modes for symbol/dispersion.
- **Bloch / Fourier convention:** `psi_j = z^j v`, `z = exp(i k)` (lattice
  momentum `k` radians per site).  Symbol
  `U(k) = diag(z^{-1}, z) C`.  Eigenvalues are labelled
  `lambda = exp(-i omega(k) tau)`; `U(k)` is 2x2 with unit determinant.
- **Dispersion convention and bands:**
  `cos(omega(k) tau) = cos(theta) cos(k)`; `det U(k) = 1`, so
  `lambda = cos(omega tau) +- i sin(omega tau)` and the two bands are
  `omega_+(k) tau = +arccos(cos theta cos k)`,
  `omega_-(k) tau = -arccos(cos theta cos k)`, with the branch `arccos in [0, pi]`
  declared on `k in [0, pi]` (and extended evenly in `k`).
- **Continuum parameters:** lattice spacing `a > 0`, time step `tau > 0`,
  `c = a/tau`, physical momentum `p = hbar k / a`, physical energy
  `E = hbar omega`, mass parameter `theta = m c^2 tau / hbar` (so that
  `omega(0) = m c^2 / hbar`).  Scaling schedule: `a, tau -> 0` with `c`,
  `m`, `p` fixed, i.e. `theta -> 0` and `k = theta q` with
  `q = p / (m c) = gamma beta` fixed.
- **Rule fixed vs input:** fixed shift-invariant unitary QCA (no external
  input).  Cost/clock/interface accounting is not part of this lane.

All arithmetic lives in `experiments/round10_relativistic_objects/core.py`.

## 2. Exact symbol and dispersion

### 2.1 Exact symbol identities (proved)

In Laurent polynomials over `Q` in `z = exp(i k)`:

```
U(k) = [[ (3/5) z^{-1},  -(4/5) z^{-1} ],
        [ (4/5) z,       (3/5) z     ]]
```

- **Unitarity:** `U(k)^dagger U(k) = I` exactly as a Laurent-matrix identity
  (checked for the massive coin and the massless Weyl coin).
- **Determinant:** `det U(k) = cos^2 theta + sin^2 theta = 1` exactly.
- **Trace:** `Tr U(k) = cos(theta) (z + z^{-1}) = 2 cos(theta) cos(k)`.
- **Cayley–Hamilton:** `U(k)^2 - Tr U(k) U(k) + I = 0` exactly.
- **Characteristic polynomial:** `lambda^2 - 2 cos(theta) cos(k) lambda + 1 = 0`,
  hence the exact dispersion `cos(omega(k) tau) = cos(theta) cos(k)`.

At the four special momenta `k in {0, pi/2, pi, -pi/2}` (`z in {1, i, -1, -i}`,
all valid on `Z_8` since `z^8 = 1`) the eigenvalues lie in `Q(i)`:

| `k` | `Tr U(k)` | eigenvalues `lambda` | `v_g^2/c^2` |
|---|---|---|---|
| `0` | `6/5` | `(3 +- 4i)/5` | `0` |
| `pi/2` | `0` | `+i`, `-i` | `9/25` |
| `pi` | `-6/5` | `(-3 +- 4i)/5` | `0` |
| `arctan(4/3)` (`cos k=3/5`, `sin k=4/5`) | `18/25` | roots of `lambda^2 - (18/25)lambda + 1` in `Q(sqrt(34),i)` | `9/34` |

For `k = pi/2`, the eigenvalue `lambda = -i` ((`omega tau = +pi/2`) has exact
real eigenvector `v = (1, -1/2)` (verified `U(pi/2) v = -i v`); the exact coin
action on it is `C v = (v_0, -v_1)`.  Direct ring evolution of exact plane
waves on `Z_8` for all four momenta and both eigenvalues matches
`lambda * psi` identically at all 8 sites and both components (128 exact
site-component checks, 0 failures).

### 2.2 Exact dispersion and group-velocity series (proved)

Let `g(k) = omega(k) tau - theta`; the branch with `g(0) = 0` is the unique
formal solution of `cos(theta + g) = cos(theta) cos(k)`.  Solving
coefficient-by-coefficient in exact `Q` series (for
`cos theta = 3/5`, `sin theta = 4/5`):

```
g(k)        = (3/8) k^2 - (43/512) k^4 + (8221/245760) k^6
              - (3822463/220200960) k^8 + ...
v_g(k)/c    = g'(k) = (3/4) k - (43/128) k^3 + (8221/40960) k^5
              - (3822463/27525120) k^7 + ...
```

The general closed form used is

```
v_g(k)/c = d(omega tau)/dk = cos(theta) sin(k) / sqrt(1 - cos^2(theta) cos^2(k)),
```

derived by implicit differentiation; the exact series of the closed form equals
`g'(k)` coefficient-by-coefficient (checked through degree 12).  The first
nonzero coefficient `g_2 = 3/8 = cot(theta)/2` and `v_g` linear coefficient
`A = cot(theta) = 3/4` are exact rationals.

## 3. Group velocity bound and phase-velocity witnesses

### 3.1 Band bound (proved)

For `0 < theta < pi/2` and every `k`:

```
v_g^2 / c^2 = cos^2(theta) (1 - cos^2 k) / (1 - cos^2(theta) cos^2 k)
            <= cos^2(theta) = (3/5)^2 = 9/25 < 1.
```

Proof: the denominator is positive; the inequality is equivalent to
`1 - cos^2 k <= 1 - cos^2(theta) cos^2 k`, i.e. `1 >= cos^2(theta)`, with
equality iff `cos k = 0`.  Therefore `|v_g(k)| <= (3/5) c < c` for every
`k`, strictly subluminal (the identity
`1 - cos^2(theta)cos^2 k - cos^2(theta)sin^2 k = sin^2(theta) = 16/25 > 0`
shows the gap is exact).  The maximum `v_g = +3c/5` is attained exactly at
`k = pi/2` on the `lambda = -i` band (`omega tau = +pi/2`).  At the
Pythagorean momentum (`cos k = 3/5`, `sin k = 4/5`),
`v_g^2/c^2 = 9/34`, so `v_g = c sqrt(9/34) < c`.

### 3.2 Phase velocity versus group velocity (proved exact witnesses)

Define phase velocity `v_p = omega / k_phys = c (omega tau)/k` for
`k in (0, pi]`.  All comparisons below are exact rational/algebraic
arguments (no numerical approximation is used):

- **`k = pi/2`:** `omega tau = pi/2`, so `v_p/c = (pi/2)/(pi/2) = 1`
  (`pi` cancels exactly), while `v_g/c = 3/5`.  Phase and group velocity
  differ by the exact rational `2/5 c`; the phase velocity equals `c` even
  though `|v_g| <= 3c/5`.
- **Pythagorean momentum `cos k = 3/5`, `sin k = 4/5`:** on the
  `omega_+` band, `cos(theta) cos(k) = 9/25 < 3/5 = cos(k)`; since `arccos`
  is strictly decreasing, `omega tau = arccos(9/25) > arccos(3/5) = k`,
  hence `v_p/c > 1` **exactly**, while `v_g^2/c^2 = 9/34 < 1`.
- **Small `k`:** `v_g/c = (3/4) k + O(k^3) -> 0`, while on the massive
  `omega_+` band `v_p/c = theta/k + O(k) -> +infinity` as `k -> 0+`
  (`theta > 0` fixed).  Phase velocity is unbounded and not a signal
  velocity; the exact light-cone support theorem (Section 6) bounds all
  information transport by `c`.

## 4. Localized wavepackets and exact finite-ring evolution

### 4.1 Exact first-step centroid lemma (proved)

Let `v` be the exact eigenvector of `U(pi/2)` with eigenvalue `lambda = -i`
(`v = (1, -1/2)` for the declared coin).  Then `C v = (v_0, -v_1)`.  Define a
finite-ring packet `psi_j = e_j z^j v` with `z = i` and `e_j` a real even
envelope around an integer site (`e_{-j} = e_j`).  After one step
`U = S(C tensor I)`:

- component 0 at site `j` is `e_{j-1} i^{j-1} v_0`,
- component 1 at site `j` is `e_{j+1} i^{j+1} (-v_1)`.

Site probabilities are `p_j = e_{j-1}^2 |v_0|^2 + e_{j+1}^2 |v_1|^2`
(no cross-component interference).  Evenness of `e` gives
`sum_j j e_{j-1}^2 = |v_0|^2 sum_m m e_m^2 + |v_0|^2 sum_m e_m^2 = N_0`
and `sum_j j e_{j+1}^2 = -N_1`, so the exact first-step centroid is

```
<X>(1) = (|v_0|^2 - |v_1|^2) / (|v_0|^2 + |v_1|^2).
```

For `v_1/v_0 = (cos theta - 1)/sin theta = -tan(theta/2) = -1/2`, this ratio
equals `(1 - tan^2(theta/2))/(1 + tan^2(theta/2)) = cos theta = 3/5`
exactly.  Thus the exact centroid displacement at `t = 1` equals
`v_g(pi/2)/c = 3/5` for every declared even envelope; verified exactly on
`Z_64` for binomial envelopes of widths `3,5,7,9,11,13,17,21` (8 checks,
0 failures).  State vectors are exact `Q(i)` and are unnormalized; centroids
and variances are normalized by the exact rational norm.

### 4.2 Multi-step wavepacket scan (exact finite evidence; bounded)

For the same packets on `Z_64`, `T = 6` (support stays inside `|j| <= 16 < 32`,
no wrap):

- exact centroid `X(6)` and exact average `X(6)/6` were recorded for widths
  `3..21`; the exact absolute deviation `|X(6)/6 - 3/5|` is strictly decreasing
  over the declared widths (`11171416/48828125` for width 3 down to
  `6542732748976/163004638671875` for width 21, exact rationals, 7 monotonicity
  checks);
- the exact variance strictly grows from `t=1` to `t=6` for every declared
  width (dispersive spreading), while the centroid moves in the
  `v_g > 0` direction.

This width scan is a finite bounded statement (8 declared widths) and is not
a proof of asymptotic convergence to `v_g`; the only exact multi-step
centroid identity proved here is the `t = 1` lemma above.

### 4.3 Massless Weyl rigid packet (proved)

For `theta = 0` (`C = I`) the right-moving component `(1,0)` shifts exactly by
`+1` site per step: `(U^t psi)_j = psi_{j-t}`.  On `Z_64` for a width-5
rational envelope and `t = 0..6`, the evolved state equals the exact
`t`-site translation at every site/component (7 checks), the exact centroid
is `<X>(t) = t` (so `v_g = +c` exactly; 7 checks), and the exact variance is
constant `4/7` (7 checks).  This is the exact saturating comparison case.

### 4.4 Momentum-zero control (proved finite)

For the `k = 0` eigenmode (`lambda = (3 - 4i)/5`, `v = (1, i)`) and an even
width-9 envelope on `Z_64`, the exact centroid is `0` for `t = 0..4` while the
exact variance grows (`16/15 -> 7968128/2578125`), showing a zero-group-velocity
mode that still spreads (no rigid motion).

## 5. Velocity composition, boosts, and continuum limit

### 5.1 Rational null-coordinate boosts (proved)

In lattice units `a = tau = 1`, `c = 1`, null coordinates are `u = j - n`
(right-moving), `w = j + n` (left-moving).  A rational Doppler/dilation boost

```
B_r: (u, w) -> (r u, w/r),   r = p/q > 0 rational,
```

preserves the null cone, is invertible (`B_{1/r}`), and composes as
`B_{r1} o B_{r2} = B_{r1 r2}`.  Its frame velocity is the exact rational

```
beta(r) = (r^2 - 1)/(r^2 + 1) in (-1, 1),
```

and composition satisfies the **exact relativistic velocity-addition law**

```
beta(r1 r2) = (beta1 + beta2) / (1 + beta1 beta2),
```

verified in exact rational arithmetic on the declared pairs
`(r1,r2) in {(3,2), (5,3), (2,2), (3/2,4/3)}` (0 failures).  Example:
`r1 = 3` (`beta1 = 4/5`) and `r2 = 2` (`beta2 = 3/5`) give `r12 = 6` and
`beta12 = 35/37 = (4/5 + 3/5)/(1 + 12/25)` exactly.

For every linear Lorentz transformation of the dimensionless pair
`(u, w) = (omega tau, k)` (chain rule), the group velocity
`x = d(omega tau)/dk` transforms by the exact rational map

```
x' = (x - beta)/(1 - beta x),
```

and composing two such maps equals the single map with
`beta12 = (beta1 + beta2)/(1 + beta1 beta2)` (exact rational identity, 8
sample checks, 0 failures).  **Finite-lattice obstruction for boosts:** for
`r != 1`, `B_r` maps `(1,0)` or `(0,1)` off the integer lattice `Z^2`; the
only dilation preserving all of `Z^2` is `r = 1` (identity).  For rational
`r = p/q` in lowest terms, `B_r` maps the sublattice `q Z x p Z` bijectively
onto `p Z x q Z` (exact bounded enumeration, 0 failures), so discrete boosts
exist only on declared rational sublattices, not on the full integer lattice.

### 5.2 Nonlinear lattice dispersion: exact rational obstructions (proved)

The declared massive coin has exact band-velocity set
`[-3c/5, 3c/5]` (Section 3.1).  Let `v1 = v2 = 3c/5`, exact at `k = pi/2`.

- **Galilean addition fails:** `v1 + v2 = 6c/5 > c` and `6c/5 > 3c/5`
  (both exact rational inequalities); no lattice band velocity attains it.
- **Exact relativistic addition fails to close on the band:** relativistic
  sum `(3/5 + 3/5)/(1 + 9/25) = 30/34 = 15/17`, and `15/17 > 3/5`
  (`75 > 51` exact); `15c/17` exceeds the band maximum and is not a lattice
  group velocity for this coin.
- **Series expansion with momentum-additive composition `k1 + k2`:**
  writing `v_g(k)/c = A k + B k^3 + O(k^5)` with
  `A = cot(theta) = 3/4` and
  `B = -cot(theta)(1/6 + cot^2(theta)/2) = -43/128`, one has
  `3B + A^3 = -75/128 != 0` exactly.  At `k1 = k2 = k`:
  - `x(2k) - (x(k)+x(k)) = 6 B k^3 + O(k^5) = -(129/64) k^3 + O(k^5)`,
  - `x(2k) - (x(k)+x(k))/(1+x(k)^2) = 2(3B + A^3) k^3 + O(k^5)
    = -(75/64) k^3 + O(k^5)`.

  So neither Galilean nor exact relativistic addition holds for the nonlinear
  lattice dispersion under additive Bloch-momentum composition; both fail at
  order `k^3` with explicit nonzero rational coefficients, for every
  `0 < theta < pi/2` (the general coefficient `3B + A^3 = -cos(theta)/(2 sin^3(theta))`
  is nonzero on that range).

### 5.3 Continuum limit recovery with explicit error (proved formal leading order)

Scaling: `a, tau -> 0` with `c = a/tau`, `m`, `p` fixed; define
`theta = m c^2 tau/hbar`, `k = theta q` with `q = p/(mc) = gamma beta` fixed.
On the lattice, `omega tau = arccos(cos theta cos(theta q))`; the continuum
target is `omega_cont tau = sqrt(theta^2 + k^2) = gamma theta` with
`gamma = sqrt(1+q^2)`.  Exact formal series (coefficients in `Q` whenever
`1 + q^2` is a rational square):

```
omega tau = gamma theta - (q^2 / (6 gamma)) theta^3 + O(theta^5),
v_g/c     = beta - (41/250) theta^2 + O(theta^4)   [for q = 3/4, beta = 3/5],
```

The exact dispersion relation is verified to hold identically through formal
degree 12 (all residual coefficients zero) for `q in {3/4, 4/3, 35/12}`
(the rational Pythagorean values for which `gamma in Q`).  For the witness
`q = 3/4`, `gamma = 5/4`, `beta = 3/5`:

- `E = hbar omega = gamma m c^2 - (3/40) m^3 c^6 tau^2/hbar^2 + O(tau^4)`,
  so the physical energy error relative to
  `E_rel = sqrt(m^2 c^4 + p^2 c^2) = gamma m c^2` is
  `-(3/40) m^3 c^6 tau^2/hbar^2 + O(tau^4) = O(a^2)` (explicit leading
  coefficient `-3/40`);
- `v_g/c = beta - (41/250) theta^2 + O(theta^4)`, explicit leading velocity
  error `-41/250` in `theta^2 = (m c^2 tau/hbar)^2`;
- the physical velocity-addition law is recovered to leading order: the exact
  boost map `x' = (x-beta)/(1-beta x)` composed with two rational boosts
  gives the relativistic addition law exactly, and the lattice group velocity
  approaches the continuum `beta` with the displayed `O(theta^2)` correction.

**Two-boost wavepacket composition (proved formal leading order):** take
`r1 = 3` (`beta1 = 4/5`, `q1 = 4/3`) and `r2 = 2` (`beta2 = 3/5`, `q2 = 3/4`);
the composed frame has `r12 = 6`, `beta12 = 35/37`, `q12 = 35/12`, and the
exact continuum law gives `(4/5 + 3/5)/(1 + (4/5)(3/5)) = 35/37`.  The exact
lattice scaling velocities are
`x(eps; q) = beta + a(q) eps^2 + O(eps^4)` with
`a(4/3) = -68/375`, `a(3/4) = -41/250`, `a(35/12) = -52955/303918`; propagating
the two input `eps^2` corrections through the relativistic addition map gives
coefficient `-3283/41070`, while the composed-frame lattice packet has
`a(35/12) = -52955/303918`.  The difference at order `eps^2` is exactly
`a(35/12) - (-3283/41070) = -23884/253265 != 0`.  Thus the QCA velocity-addition
law matches the relativistic addition at leading order (`eps^0`) and fails at
order `eps^2` with this explicit rational error coefficient.

**Non-invariance residual (proved formal leading order):** Lorentz
transforming a lattice dispersion point with the exact frame velocity
`beta = 3/5` (`q = 3/4`, `gamma = 5/4`) gives
`R(theta) = cos(u') - cos(theta) cos(w') = (3/32) theta^4 - (3/512) theta^6 + ...`
(first nonzero degree 4, coefficient `3/32` exact rational).  Thus the
nonlinear lattice dispersion has no exact boost symmetry at finite `theta`;
the residual vanishes in the declared continuum limit, leaving the continuum
Lorentz-invariant dispersion.  These are exact formal leading-order
statements; no certified uniform Taylor remainder radius on a declared
`theta`-interval is claimed.

## 6. Link to Round-9 moving objects and no-signaling

### 6.1 Exact finite reproduction of Round-9 velocities (independently reproduced)

| object | rule | declared finite instance | exact velocity | causal? | source |
|---|---|---|---|---|---|
| single car `10` | 184 | zero-padded line, seed `{0}`, `t=0..16` | `+1` site/step (`d=1,p=1`) | yes (saturates `c`) | Round-9 `object-rule184` notes |
| glider defect | 54 | ring `N=16`, ether `0001`, flipped `{1,2}`, `t=0..5` | defect `D_t={1+t,2+t}`, `+1` (`d=1,p=1`); window words alternate `11,00` (period 2) | yes (saturates `c`) | Round-9 `object-rule54` notes |
| selected glider | 110 | ring `N=112` (`14*8`), ether `00010011011111`, seed `0111` at offset 12, `t=0..14` | lab `2/3` (`q=3,d=2` minimal in scan `q=1..6, d=-4..4`; `X_{t+3}=shift_2(X_t)` 12/12 checks) | yes (`2/3 < 1`) | Round-9 `object-rule110` notes |
| Rule-110 ether pattern | 110 | period-14 ring | `F(w) = shift_10(w)`, temporal period 7, phase velocity `10` cells/step | **no** (`10 > 1`, non-causal) | Round-9 notes |
| Rule-110 glider in ether frame | 110 | block frame | `d - s q = 2 - 10*3 = -28` per 3 steps, velocity `-28/3` | **no** (`|v| > 1`) | Round-9 notes |

The Round-9 full certificates (rings `N=1120`, horizon 60, hashes) are cited
from the Round-9 notes; this lane independently reproduces the velocity and
translation identities on the smaller declared instances above.  One-step
velocity refutation tables for Rule 184 confirm only `v=+1` matches; Rule 110
block scan confirms `(q,d)=(3,2)` minimal (`(6,4)` is a multiple; no `q<3`
solution).

### 6.2 Velocity definitions are not the same object (refuted naive claims)

- **Definition map.**  A classical CA object velocity is a discrete
  spacetime-symmetry velocity `v_CA = (a/tau) d/p` of a rigid Boolean pattern
  (temporal period `p`, displacement `d`).  Radius-one causality implies
  `|d| <= p` for a causal rigid pattern (the value at `(i+d, t+p)` lies in
  the radius-`p` backward cone of `i+d`), i.e. `|v_CA| <= c`.  A QCA wavepacket
  velocity is a band derivative `v_g = (a/tau) d(omega tau)/d(ka)` of a unitary
  Fourier symbol; it is bounded by `|v_g| <= c`, and for the declared massive
  coin strictly by `3c/5`.
- **Naive claim "pattern displacement/period equals QCA group velocity":**
  **refuted** as a general statement.  The two live in different mathematical
  objects (deterministic Boolean spacetime pattern with no amplitudes,
  superposition, or dispersion vs. complex-amplitude unitary band derivative).
  The values coincide only in special saturating cases: Rule 184 `+1` and
  Rule 54 `+1` match the massless Weyl (`theta=0`) band `v_g = +c`.  For the
  declared massive coin, the Rule-110 glider velocity `2/3` exceeds the band
  maximum `3/5`, so no band velocity matches it at all; changing `theta`
  changes that comparison, so a numerical coincidence is coin-dependent and
  not a structural identity.
- **Naive claim "superluminal signal":** **refuted** by the exact
  finite-propagation support theorem below.  The phase-velocity witnesses
  `v_p > c` (Section 3.2) and the non-causal Rule-110 ether phase pattern
  (`10 cells/step`) are not signal velocities; phase patterns carry no
  controllable information.

### 6.3 Exact finite-propagation / no-signaling checks (proved)

For the radius-one coin+shift QCA, `(U^t psi)_j` depends only on initial
amplitudes at sites `i` with `|i-j| <= t`.  Proof by induction: one step reads
only `j-1` (component 0) and `j+1` (component 1).  Exact finite checks:

- **Basis-state cone support:** from every single-site single-spin basis state
  on `Z_8` (`T=1,2,3`) and `Z_16` (`T=1,2,3,4`), all amplitudes outside the
  radius-`t` cone are exactly zero (8,320 site checks, 0 failures).
- **No influence from outside the backward cone:** on `Z_8` (`T=1,2`) and
  `Z_16` (`T=3`), varying every outside-cone site amplitude over `{0,1}`
  leaves the target site amplitude exactly unchanged (552 assignments, 0
  failures); a positive control varying an inside-cone site changes the
  amplitude (proving the check is non-trivial).
- **Wavepacket support:** exact zero amplitude outside the explicit expanding
  support for all declared massive and massless packets.

## 7. Negative controls

- **Static mode:** `k = 0` group velocity is `0` exactly; the even-envelope
  `k = 0` packet has centroid exactly `0` at all checked `t` while variance
  grows (dispersive spreading without transport).
- **Wrong velocity:** `v_g(k=0) = 0 != 3/5`; Rule-184 candidate `v=2` fails
  the one-step match; Rule-110 `(q=3,d=3)` fails the block scan (only `d=2`).
- **Dispersive vs rigid:** massive width-21 packet variance grows exactly
  (`100/39` at `t=0` to `32906795644385686612/9705661541748046875` at `t=4`);
  massless rigid packet variance stays exactly `4/7` at all `t`; deterministic
  CA window words (Rule 184 `10`, Rule 54 `11/00`) have zero stochastic spread.
- **Superluminal signal:** exact support/no-influence checks above; the
  `v_p > c` witness is paired with exact zero outside-cone amplitudes.

## 8. Exact finite scope, caps, counts

- Exact arithmetic only: `Fraction`, `Gauss` (`Q(i)`), Laurent polynomials
  over `Q`, truncated `Q`-power series (degree 12).  No floating point in
  core or results.
- Caps (`data/results.json` `scope.caps`): series degree 12; wavepacket ring
  `N=64`, `T=6`, widths `{3,5,7,9,11,13,17,21}`; basis support rings
  `Z_8` (`T=1..3`), `Z_16` (`T=1..4`); no-influence `(N,T,target) =
  (8,1,0),(8,2,0),(16,3,0)`; Rule 184 horizon 16; Rule 54 ring 16 horizon 5;
  Rule 110 ring `14*8=112` horizon 14, `(q,d)` scan `q=1..6, d=-4..4`;
  boost sublattice pairs `(2,1),(3,2),(5,3)`; deterministic seed
  `20241010` is declared for scans only (no random sampling is used).
- Totals (`data/results.json` `totals`): **9087 exact checks, 0 failures**.
  Key counts: symbol unarity/det/Cayley–Hamilton 6; plane-wave site-component
  checks 128; dispersion series/derivative checks 5; band/phase checks 6;
  wavepacket first-step centroid 8 + cone/variance 16 + massless rigid 22 +
  momentum-zero 6; basis cone support 8,320; no-influence 552; Doppler
  composition 4 + map composition 8 + sublattice 3 + `Z^2` obstruction 6;
  two-boost wavepacket composition 3;
  scaling series 3 x 5 + boost residual 2; classical Rule 184/54/110 checks
  including 12 Rule-110 spacetime identities and 54 scan entries; negative
  controls 15.

## 9. Limitations and open risks

- The continuum recovery is an exact **formal** leading-order expansion
  (explicit rational coefficients through degree 12); no certified uniform
  remainder radius is proved for a declared `theta` interval, and the
  formal `O(theta^k)` statements are asymptotic, not non-asymptotic bounds.
- The multi-step wavepacket width scan is finite (8 widths) and does not
  prove convergence of the centroid to `v_g`; only the exact `t=1` centroid
  lemma is proved for all even envelopes.
- The finite exact checks are on rings `Z_8`, `Z_16`, `Z_64` and the declared
  classical rings; they are bounded instances, not proofs about all sizes.
- The massive coin is one declared rational choice (`cos theta = 3/5`,
  `sin theta = 4/5`); qualitative claims (strict subluminality, obstruction
  nonzero) hold for all `0 < theta < pi/2`, but exact numerical coefficients
  are coin-specific.
- The Round-9 link reproduces velocities on smaller declared instances and
  cites the Round-9 full certificates; it does not re-run the `N=1120`
  Rule-110 certificate or claim a general ECA-object taxonomy.
- No claim of physical energy, protocol cost, hardware runtime, completed
  theory of nature, or experimental prediction; continuum parameters and
  units are declared conventions.

## 10. Next step

- Sibling lanes can reuse: the exact symbol/dispersion series and rational
  coin (`core.py`) for Dirac-QCA continuum derivations (`qca-dirac`), the
  exact support/no-influence checks for `qca-nosignal`, and the rational
  null-boost composition/sub-lattice obstruction for `sr-discrete-boost`.
- Independent adversarial replication should re-derive the first-step centroid
  lemma and the exact obstruction coefficients (`3B + A^3 = -75/128`,
  boost residual `3/32`, scaling errors `-3/40`, `-41/250`) from an
  alternative encoding, and should check the `O(theta^k)` remainder status
  explicitly before synthesis.

## Reproduction

```
python3 -m experiments.round10_relativistic_objects.run_all
python3 -m pytest -q tests/test_round10_relativistic_objects.py
```

`data/results.json` is deterministic; `manifest.json` records
`results_sha256` and repo-relative `source_sha256` for `__init__.py`,
`core.py`, `run_all.py`, `notes.md`, `claims.tsv`, and the test file.
