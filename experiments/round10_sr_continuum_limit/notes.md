# Round-10 lane `sr-continuum-limit` — continuum Lorentz/Poincaré recovery and obstruction

Owner: `round10-sr-continuum-limit`
(`experiments/round10_sr_continuum_limit/`, `tests/test_round10_sr_continuum_limit.py`).

Status labels: **proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  All exact statements below use exact rational
arithmetic (`fractions.Fraction`), exact cyclotomic arithmetic `Q(zeta_m)` for
`m in {1,2,3,4,6,12}`, or exact formal power series with rational coefficients.
Floating point appears only in Section 9, which is labelled
**numerically supported** and is supporting evidence only.

Reproduce from the repo root:

```
python3 -m experiments.round10_sr_continuum_limit.run_all
python3 -m pytest -q tests/test_round10_sr_continuum_limit.py
```

## 1. Declared 1+1D QCA family (fixed rule, not input-dependent)

- Local Hilbert space: `H_site = C^2` (two chiral components, `d = 2`).
- Lattice: infinite line `Z`; finite ring `Z_N` used only in the finite-size
  obstruction study.  Boundary: infinite (periodic for the ring).
- Dynamics: one-step shift-invariant unitary `U` of finite neighborhood radius
  `r = 1`, symbol
  ```
  U(k) = S_2 C(theta) S_1 C(theta),
      S_1 = diag(z, 1),  S_2 = diag(1, z^{-1}),  z = exp(i k a),
      C(theta) = [[nu, -mu], [mu, nu]],  mu = sin(theta),  nu = cos(theta),
      mu^2 + nu^2 = 1.
  ```
  This is the split-step coin+shift 1+1D Dirac QCA with two equal-angle coins;
  it is the coordinate convention shared with lane `qca-dirac`.
  Rational parametrisation `t = 1/2`: `mu = 2t/(1+t^2) = 4/5`,
  `nu = (1-t^2)/(1+t^2) = 3/5`.  All certificates use `(mu,nu) = (4/5,3/5)`
  unless stated.
- Fourier/dispersion convention: eigenvalues of `U(k)` are
  `exp(+- i omega(k) tau)`; `y := omega * tau`, `x := k * a`.
- Continuum parameters: `a > 0` lattice spacing, `tau > 0` time step,
  `c := a/tau`; scaling schedules declared in Sections 4 and 6.
- Arithmetic: exact rational `Q`; cyclotomic `Q(zeta_m)`; formal power series
  over `Q`.
- Bloch momentum: `k` in the Brillouin zone `(-pi/a, pi/a]`, `x in (-pi, pi)`.
- Branch: positive dispersion branch
  `y(x) = 2 arcsin(sqrt(mu^2 + nu^2 sin^2(x/2)))` in `(0, pi)` with
  `y(0) = 2 arcsin(mu)`; the second eigenvalue is `exp(-i y)`.

## 2. Exact symbol and dispersion relation (proved)

Closed form of the symbol (verified exactly against `S_2 C S_1 C`):

```
U(k) = [[ nu^2 z - mu^2,        -nu mu (z + 1)      ],
        [ nu mu (1 + z^{-1}),    nu^2 z^{-1} - mu^2 ]]
```

Exact Laurent-polynomial certificates (`core.symbol_certificate`):

- `U U^* = U^* U = I` identically on `|z| = 1` (`*` is `z -> z^{-1}` with real
  rational coefficients);
- `det U = (mu^2 + nu^2)^2 = 1`;
- `tr U = nu^2 (z + z^{-1}) - 2 mu^2`, so the characteristic polynomial is
  `lambda^2 - tr U * lambda + 1` and the exact eigenvalue dispersion relation is
  ```
  cos y = nu^2 cos x - mu^2,      equivalently
  sin^2(y/2) = mu^2 + nu^2 sin^2(x/2).
  ```
- `U` has Laurent radius `r = 1`.

Exact cyclotomic checks: for `m in {1,2,3,4,6,12}` and `x = 2 pi n/m`
(`z = zeta_m^n`), `U(z)` is evaluated exactly in `Q(zeta_m)`; unitarity,
`det = 1` and `tr U(z) = 2(nu^2 cos x - mu^2)` are checked exactly at all
`28` points (`cyclotomic_dispersion` in `results.json`, 0 failures).
Rational-cos points include `x = pi/3` (`cos y = -23/50`, trace `-23/25`),
`x = 2 pi/3` (`cos y = -41/50`), `x = pi/2` (`cos y = -16/25`), `x = pi`
(`cos y = -1`).

## 3. Exact Taylor series with rational coefficients (proved)

Let `y0 = 2 arcsin(mu)`; for rational `mu in (0,1)` and rational
`nu = sqrt(1-mu^2)`, both `sin(y0) = 2 mu nu` and `cos(y0) = nu^2 - mu^2` are
rational, and `sin^2(y/2) = G^{-1}` gives exact rational recurrences.
The Taylor expansion with **all** coefficients in `Q` is obtained equivalently
as (i) the exact dispersion relation `cos y = nu^2 cos x - mu^2` (rational in
`cos y, cos x`), (ii) the bivariate series `y(x,mu)^2 in Q[[x,mu]]`
(Section 3.2), or (iii) `y(x) - y0 in Q[[x^2]]` at fixed `mu`.  At fixed
algebraic `mu` the constant `y0 = 2 arcsin(mu)` is transcendental (for rational
`mu in (0,1)` with rational `nu`), so coefficients of `y(x)^2` are exact
rational-linear expressions `a + b y0` rather than pure rationals; both forms
are recorded with exact rationals `a,b`.

### 3.1 Fixed rational coin `(mu,nu) = (4/5,3/5)` (proved)

`y(x) = y0 + sum_{n>=1} r_{2n} x^{2n}` with exact rational `r_{2n}`:

```
r2  = 3/16
r4  = -43/4096
r6  = 8221/7864320
r8  = -3822463/28185722880
r10 = 3186307321/162349763788800
r12 = -4178362872883/1371530804487782400
```

`y(x)^2 = y0^2 + sum_{n>=1} (a_n + b_n y0) x^{2n}` with exact rationals:

```
c2 = (3/8) y0                       (a_1 = 0, b_1 = 3/8)
c4 = 9/256 - (43/2048) y0           (a_2 = 9/256, b_2 = -43/2048)
c6 = -129/32768 + (8221/3932160) y0
```

General formulas: `r2 = nu/(4 mu)`, `c2 = 2 y0 r2 = (nu/(2 mu)) y0`,
`c4 = r2^2 + 2 y0 r4`.  `y0 = 2 arcsin(4/5)` is transcendental (if
`arcsin(4/5)` were algebraic, `exp(i arcsin(4/5))` would be both algebraic and,
by Lindemann–Weierstrass, transcendental).  Hence `c4 != 0` exactly, and any
rational-linear expression `a + b y0` is zero iff `a = b = 0`.

### 3.2 Exact bivariate series in `(x, mu)` (proved)

Write
`G(t) := 4 arcsin^2(sqrt(t)) = sum_{n>=1} g_n t^n`,
`g_n = 2^{2n+1}/(n^2 binom(2n,n)) > 0`, `sum_n g_n = G(1) = pi^2`.
With `F(x,mu) := mu^2 + (1-mu^2) sin^2(x/2)`,
`y(x,mu)^2 = G(F(x,mu))` has exact rational Taylor coefficients in `Q[[x,mu]]`.
Exact truncated series (total degree `<= 8`, `dispersion_bivariate_series`):

```
y^2 = x^2 + 4 mu^2 + (4/3) mu^4 - (1/3) mu^2 x^2 - (2/15) mu^4 x^2
      - (1/180) mu^2 x^4 - (1/1260) mu^4 x^4 + (32/45) mu^6 - (8/105) mu^6 x^2
      - (1/7560) mu^2 x^6 + (16/35) mu^8 + O(deg 10).
```

The pure-`x` part is exactly `x^2` to every computed order: at `mu = 0` the
dispersion is exactly massless (`y^2 = x^2`), and every Lorentz-violating term
carries a factor `mu^2`.

## 4. Continuum recovery theorem with explicit remainder bounds (proved)

### 4.1 Fixed rational coin, declared band `|x| <= 1/2` (and `|k| <= 1/(2a)`)

`h(x) := y(x)^2 = G(F(x))` is analytic on the complex disk `|z| <= 1`:
`|sin(z/2)| <= sinh(1/2) < 21/40`, so
`|F(z)| <= 29569/40000 < 3/4 <= 49/64`, hence `sqrt(|F|) <= 7/8`, and
`|G(F)| <= 4 arcsin^2(7/8) <= 4*(107/100)^2 = 11449/2500 =: M_G`.
With `R = 1`, evenness of `h`, and the Cauchy remainder estimate:

```
|y(x)^2 - (y0^2 + c2 x^2)|          <= (11449/1250) |x|^4 <= 10 |x|^4
|y(x)^2 - (y0^2 + c2 x^2 + c4 x^4)| <= (11449/1250) |x|^6 <= 10 |x|^6
```

for all `|x| <= 1/2`.  Equivalently, with `x = k a`, `omega = y/tau`,
`Omega0 := y0/tau`, `c_eff^2 := c^2 c2 = c^2 (3/8) y0`:

```
|omega(k)^2 - (Omega0^2 + c_eff^2 k^2)| <= (11449/1250) c^2 a^2 k^4
```

for `|k| <= 1/(2a)`.  Thus in dimensionful form
`omega^2 = c_eff^2 k^2 + m_eff^2 c_eff^4 + O((a k)^4)` with `s = 2`, where
`m_eff := Omega0/c_eff^2`.  The leading Lorentz-violating coefficient is exact:
`c4 = 9/256 - (43/2048) y0 != 0`.

### 4.2 Scaling schedule `mu = beta a`, `x = p a`, `a -> 0` (massive, fixed physical mass)

Declare `mu = beta a`, `x = p a` (physical momentum `p`, mass scale `beta`),
`m := 2 beta/c`.  Using `G(F) = 4F + (4/3)F^2 + tail` with
`|tail| <= 10 F^3` (because `sum_{n>=3} g_n F^n <= F^3 sum_n g_n = pi^2 F^3 < 10 F^3`)
and exact rational polynomial expansion:

```
y^2 = p^2 a^2 + 4 beta^2 a^2 + a^4 ((4/3) beta^4 - (1/3) beta^2 p^2) + E,
omega^2 = c^2 p^2 + 4 beta^2 c^2
          + c^2 a^2 ((4/3) beta^4 - (1/3) beta^2 p^2) + (c^2/a^2) E.
```

Since `4 beta^2 c^2 = m^2 c^4` and
`(4/3) beta^4 - (1/3) beta^2 p^2 = m^2 c^2 (m^2 c^2 - p^2)/12`:

```
omega^2 = c^2 p^2 + m^2 c^4
          + c^2 a^2 m^2 c^2 (m^2 c^2 - p^2) / 12 + O(a^4).
```

Explicit rigorous remainder bound on the declared box
`|beta| <= 1`, `|p| <= 2`, `0 < a <= 1/8` (so `mu <= 1/8`, `|x| <= 1/4`):

```
|y^2 - (p^2 a^2 + 4 beta^2 a^2 + a^4 ((4/3)beta^4 - (1/3)beta^2 p^2))|
    <= C6 * a^6,          C6 = 761580037/8847360 ~ 86.08,
```

decomposed exactly as `C6 = C_polynomial + C_sin_truncation + C_tail` with
`C_polynomial = 10338817/1769472`, `C_sin_truncation = 32/135` (from the
exact alternating series `sin^2(u) = u^2 - u^4/3 + (2/45)u^6 - ...`, giving
`|sin^2(pa/2) - (p^2a^2/4 - p^4a^4/48)| <= |p|^6 a^6/1440`),
`C_tail = 80`.  Equivalently
`|omega^2 - (c^2 p^2 + m^2 c^4 + c^2 a^2 m^2 c^2 (m^2 c^2 - p^2)/12)| <= c^2 C6 a^4`.
This is the formal asymptotic statement of the declared scaling schedule with an
explicit proved remainder bound; it is proved for the declared box, not for
arbitrary `p, beta` or arbitrary QCA.

### 4.3 Massless case `mu = 0, nu = 1`

`U(k) = diag(z, z^{-1})` is diagonal (two decoupled chiral shifts); the signed
eigenvalue branches are exactly `y = +x`, `y = -x`, so `y^2 = x^2` exactly and
`omega = +- c k` on `|x| < pi` (no remainder; `s = infinity` in the signed
sense).  The positive-frequency energy `omega(k) = c |k|` is not real-analytic
at `k = 0` (one-sided derivatives `-c` and `+c`).  This exact relativistic
dispersion is a trivial decoupled model with no mixing (Section 7.1).

## 5. Group-velocity bound (proved)

Differentiating `cos y = nu^2 cos x - mu^2` on smooth points gives
`dy/dx = nu^2 sin(x) / sin(y)`.  Two exact polynomial identities in `u = cos x`:

```
1 - (nu^2 u - mu^2)^2 - nu^4 (1 - u^2) = 2 mu^2 nu^2 (1 + u)
1 - (nu^2 u - mu^2)^2 = nu^2 (1 - u^2) + mu^2 nu^2 (1 + u)^2
```

so `sin^2(y) = nu^2 [sin^2(x) + mu^2 (1 + cos x)^2]` and

```
(dy/dx)^2 = nu^2 sin^2(x) / [sin^2(x) + mu^2 (1 + cos x)^2] <= nu^2 <= 1.
```

Hence `|d omega/dk| = c |dy/dx| <= nu c <= c = a/tau` on the whole Brillouin
zone.  For `0 < mu < 1` the inequality is strict on `|x| < pi` and the supremum
`nu c` is approached at the zone boundary with `|y'(pi)| = nu`; the bound
`|v_g| <= c` is saturated only in the massless limit `mu -> 0` (`nu -> 1`).
Under `mu = beta a`, `nu = sqrt(1-mu^2) -> 1` and the bound approaches `c`.
The low-momentum effective speed `c_eff/c = sqrt((3/8) y0)` and the true maximum
`nu` differ at finite `mu` (`0.8339 vs 0.6` at `(4/5,3/5)`, numerically
supported), showing that `c_eff` is a curvature-derived scale, not a maximum
speed, at fixed `mu`; they agree to `O(mu^2)` in the scaling limit.

## 6. Effective Poincaré generators and algebra error (proved + asymptotic)

In the continuum momentum representation with physical momentum `p = k`:

```
P = p (multiplication),      H = omega(p) (multiplication),
K = i/(2 c^2) (omega(p) d_p + d_p omega(p))   (symmetric boost generator).
```

Exact commutators:

```
[P, H] = 0,
[K, P] = i H / c^2                       (exact by construction),
[K, H] = i P + i ( (y^2)'(x)/2 - x ) / a .
```

The residual `Delta(x) := (y^2)'(x)/2 - x` is an explicit even-power series with
exact rational coefficients linear in `y0`:

```
Delta(x) = ( (3/8) y0 - 1 ) x + ( 9/128 - (43/1024) y0 ) x^3
           + ( -387/32768 + (8221/1310720) y0 ) x^5 + ...
```

The series vanishes identically iff `y^2 = x^2 + const`, i.e. iff the
dispersion is exactly Lorentzian; for `(4/5,3/5)` its leading coefficient
`(3/8)y0 - 1` is nonzero (`y0` transcendental).  Under the scaling
`mu = beta a, x = p a`, `Delta = O(a^3)`, so the boost commutator error is
`O(a^2)` and the 1+1D Poincaré algebra holds to leading order with explicit
remainder, while exact closure fails at finite `a`.

## 7. Exact obstruction theorems (proved)

### 7.1 Finite range => Laurent polynomial, periodicity, no exact Lorentz dispersion

A finite-range translation-invariant QCA symbol is a Laurent polynomial matrix
in `z = exp(i k a)`: `U(k) = sum_{|n|<=r} U_n z^n`.  Hence `U(k)` is entire in
`k` and `2 pi/a`-periodic; so is `det(lambda I - U(k))` and its eigenvalue
multiset.  `U` has bounded spectrum; the characteristic polynomial
`lambda^2 - tr U(z) lambda + 1` is analytic on the unit circle.

- **Massive case**: in the determinant-one 2x2 class, `cos y = tr U / 2` with
  `y = omega tau`.  Exact `omega(k)^2 = c_*^2 k^2 + M^2` (`M != 0` rest frequency) for all
  `k` would force `tr U(k) = 2 cos(tau sqrt(c_*^2 k^2 + M^2))`.  The left
  side is a Laurent polynomial in `z` (entire and `2 pi/a`-periodic in `k`),
  while the right side has square-root branch points at
  `k = +/- i M/c_*` in the complex `k`-plane and is not entire.  More
  generally the coefficients of `det(lambda I - U(k))` are Laurent polynomials
  in `z`, so all spectral data are periodic in `k` and cannot reproduce an
  unbounded massive branch.
- **Massless case**: exact positive-energy dispersion `omega(k) = c_* |k|` is
  not real-analytic at `k = 0`; the signed eigenvalue branches `e^{+- i y}` are
  analytic, but `|y|` has a cusp (one-sided derivatives `+- c_*`, verified in
  the massless boundary certificate).
- **Exact signed dispersion exception**: if `y(k) = +- lambda x` is an exact
  eigenvalue branch on the BZ, then `tr U = 2 cos(lambda x)`, and a trigonometric
  polynomial can equal `2 cos(lambda x)` only when `lambda in Z` (integer Fourier
  modes).  Then `U` is isospectral to `diag(z^lambda, z^{-lambda})`, i.e. a
  decoupled chiral shift up to a constant unitary basis change (trivial; `lambda = 0`
  is `U = I`).  For the massive `(4/5,3/5)` family the exact `x^4` coefficient
  `c4 = 9/256 - (43/2048) y0 != 0` witnesses failure of quadratic dispersion.

### 7.2 Lattice anisotropy: only discrete symmetry, no continuous O(1,1)

The exact dispersion curve `cos y = nu^2 cos x - mu^2` has discrete symmetries
`x -> -x`, `y -> -y` (band exchange), translations by `2 pi`.  It has no
continuous one-parameter group of linear automorphisms: if `M = [[a,b],[c,d]]`
generated `exp(tM)` preserving `F = cos y - nu^2 cos x + mu^2 = 0`, then on the
curve `(a x + b y) nu^2 sin x = (c x + d y) sin y`.  Evaluating at `x = 0`
gives `d = 0` (since `sin y0 = 2 mu nu = 24/25 != 0`); adding the equations at
`x = +pi/2` and `x = -pi/2` gives `a*pi*nu^2 = 0`, so `a = 0`; subtracting them
gives `b*y1*nu^2 = (c*pi/2)*sin y1` with `y1 = arccos(-mu^2) > 0`, while letting
`x -> 0` gives `c = b*y0*nu^2/sin y0`; a nonzero `b` would therefore force
`y0*sin y1 = (2/pi)*y1*sin y0`, which is false by exact rational enclosures
(`y0 = arccos(-7/25) = 1.85459..`, `y1 = arccos(-16/25) = 2.21429..`; the two
quotients `y0/sin y0` and `2*y1/(pi*sin y1)` lie in disjoint rational intervals).
Hence `b = 0`, then `c = 0`, and `M = 0`.  (Repair: an earlier proof text added
the `x = +-pi/2` equations to get `2 b y1 nu^2 = 0`; the correct sum gives
`a*pi*nu^2 = 0`. The conclusion `M = 0` is unchanged; see `sr-adv` `ADV-16`.)
Independent exact slope witnesses are `y'(0) = 0` and
`(y'(pi/2))^2 = nu^4/(1-mu^4) = 9/41 != 0`, showing the curve is not a straight
line.  For a boost generator `V = -y d_x - x d_y`
(`c = 1`), the residual on the curve is

```
G(x) := V F |_{F=0} = -nu^2 y(x) sin x + x sin y(x)
     = (24/25 - (9/25) y0) x + (-3/25 + (3/50) y0) x^3 + ...
```

with nonzero leading coefficient `2 mu nu - nu^2 y0 = 24/25 - (9/25) y0`
(nonzero because `y0` is transcendental).  Hence no exact continuous boost or
`O(1,1)` symmetry.

### 7.3 Finite size, regulator, and what exact Poincaré symmetry requires

- Ring `Z_N`: `x_n = 2 pi n/N`, `k_n = 2 pi n/(N a)`.  Continuum recovery
  requires `N -> infinity` and `a -> 0` with `N a -> infinity` (thermodynamic
  limit first); with `N` fixed and `a -> 0`, all `k_n -> infinity`.  Exact
  cyclotomic ring checks pass for all sampled `(m,n)` (Section 2); exact
  rational-cos points give e.g. `x = pi/3 => cos y = -23/50`,
  `x = 2 pi/3 => cos y = -41/50`, `x = pi/2 => cos y = -16/25`.
- Finite-dimensional Poincaré representations with Hermitian generators
  `P, H, K` satisfying `[P,H]=0`, `[K,P]=iH/c^2`, `[K,H]=iP` are trivial:
  take a common eigenvector `v` of `P,H` with eigenvalues `p,h`; then
  `0 = <v,[K,H]v> = <v,iP v> = i p`, so `p = 0`; hence `P = 0`, then `H = 0`.
  Nontrivial exact continuum Poincaré symmetry therefore requires an
  infinite-dimensional representation and unbounded generators.
- On the lattice, finite-range shift-invariant operators are multiplication
  operators (trigonometric polynomials in `k`); the boost generator is an
  unbounded first-order derivative operator, nonlocal in position, and cannot
  lie in the finite-range lattice algebra.  Exact `O(1,1)` is replaced by the
  singular limit `a -> 0`: the BZ radius `pi/a -> infinity`, `mu = beta a -> 0`,
  and exact boost invariance is recovered only asymptotically with explicit
  `O(a^2)` errors.

### 7.4 Naive finite-difference counterexamples (proved)

Exact rational Taylor coefficients and exact point evaluations rule out exact
Lorentz dispersion for naive schemes (dimensionless `y = omega tau`, `x = k a`):

- central-difference Klein–Gordon: `y^2 = mu^2 + 4 sin^2(x/2)`
  `= mu^2 + x^2 - x^4/12 + x^6/360 - ...`; `x^4` coefficient `-1/12 != 0`; at
  `x = pi`, `y^2 = mu^2 + 4` (central difference; `sin^2(pi/2)=1`) versus quadratic prediction `mu^2 + pi^2 > mu^2 + 9 > mu^2 + 4` (forward difference gives `y^2 = mu^2`).
- forward-difference Weyl: `y^2 = mu^2 + sin^2(x)` `= mu^2 + x^2 - x^4/3 + ...`;
  `x^4` coefficient `-1/3 != 0`; at `x = pi` it has `y^2 = mu^2` (zone-edge
  doubling of the massless mode).
- quarter-Laplacian Weyl `y^2 = 4 sin^2(x/2)` already fails at `x^4` (`-1/12`).

## 8. Exact finite certificates and bounded counts

- Symbol certificate: exact Laurent unitarity/determinant/trace, radius 1.
- Cyclotomic evaluation: 28 exact checks over `m in {1,2,3,4,6,12}`, 0 failures.
- Fixed-`mu` series: exact rational coefficients through `x^12`
  (`delta_coefficients` and `y_sq_coefficients`).
- Bivariate series: exact `Q[[x,mu]]` coefficients through total degree 8,
  pure-`x` part verified equal to `x^2`.
- Remainder bounds: exact rational `sinh(1/2) < 21/40` verified, `F_disk <= 29569/40000 < 49/64`,
  `arcsin(7/8) <= 107/100` verified, `M_G <= 11449/2500`, Cauchy
  `C4 = C6 = 11449/1250 <= 10`.
- Scaling expansion: exact polynomial residual after `a^4` cancels identically
  through `a^4`; `C6 = 761580037/8847360` on the declared box.
- Group velocity: both polynomial identities verified exactly.
- Boost/commutator residual series: exact rational/y0 coefficients through
  `x^7` (boost) and `x^5` (commutator).
- Finite ring: exact cyclotomic values for all `28` points; rational-cos points
  listed; `0` failures.
- Naive finite-difference witnesses: exact rational coefficients and exact
  `x = pi` evaluations.
- Numerical support (Section 9), declared tolerance `1e-12`.

## 9. Numerical support (labelled numerically supported only, never a proof)

For `(mu,nu) = (4/5,3/5)`, float eigenvalue checks of the 2x2 symbol:

- small band grid `|x| <= 1/2`, 17 points: max unitarity residual `4.4e-16`,
  max det residual `2.2e-16`, max dispersion-angle residual `2.2e-16` (tolerance
  `1e-12`);
- full BZ grid, 2001 points: max `|v_g|/c` = `0.6` matching the exact bound
  `nu = 3/5` (using the stable exact square formula);
- scaled Taylor remainders on `|x| <= 1/2`: `max |h - (y0^2+c2 x^2)|/x^4 =
  0.0038 <= 9.1592`, `max |h - (y0^2+c2x^2+c4x^4)|/x^6 = 5.96e-5 <= 9.1592`;
- supporting decimals: `y0 = 1.854590436...`, `c2 = 0.6954714135...`,
  `c4 = -0.00378290466...`, `c_eff/c = 0.8339492871...`, `nu = 0.6`;
- ring `N = 6` numerical trace matches exact `-23/25` to `1.1e-16`.

These floats are deterministic on the declared grids and are supporting evidence
only; all continuum and obstruction claims are carried by the exact certificates.

## 10. Limitations, assumptions, and negative results

- The exact recovery theorems are for the declared 1+1D, `d = 2`, radius-1
  split-step family and the declared rational coin point; they are not claims
  about arbitrary QCA or higher-dimensional lattices.
- The fixed-`mu` continuum expansion has `O(x^4)` Lorentz violation with exact
  `c4 != 0`; fixing `mu = 4/5` gives a divergent mass `Omega0 = y0/tau` as
  `a -> 0`.  A finite physical mass requires the declared double scaling
  `mu = beta a`, where the `O(a^4)` (`x^4`) coefficient is traded for `O(a^2)`
  corrections in `omega^2`.
- The scaling statement `omega^2 = c^2 p^2 + m^2 c^4 + O(a^2)` is a formal
  asymptotic theorem in the declared scaling schedule with explicit remainder
  bound on the declared box, not an exact identity at finite `a`.
- Exact Lorentz dispersion at finite `a` is impossible for any nontrivial
  massive/mixing finite-range model; the only exception is the trivial
  decoupled chiral shift `diag(z^lambda, z^{-lambda})` (`lambda in Z`), whose
  positive-energy `|k|` dispersion is non-analytic at `k = 0`.
- The boost generator is defined in the continuum momentum representation; it is
  not an element of the finite-range lattice algebra.  The finite-dimensional
  triviality theorem assumes a unitary representation with Hermitian
  generators.
- Bounded grids and finite truncation orders never establish asymptotic claims
  by themselves; the exact statements rely on the analyticity and rational
  remainder bounds proved in Sections 4–7.
- No physical constants, hardware claims, experimental predictions, or claim of
  a completed theory of nature are made.

## 11. Next step

- Hand the shared symbol and continuum notation to `qca-dirac` and compare the
  2+1D/3+1D extensions, fermion doubling and chirality corrections against the
  1+1D exact certificates here.
- Extend the exact obstructions to multi-band (`d > 2`) and anisotropic shift
  families, and test whether any finite-range symbol achieves a higher-order
  cancellation of `R(x,mu)` beyond the mass factor proven here.
- Independent adversarial replication of Sections 4–7 (exact rational/cyclotomic
  arithmetic) is the natural verification gate before synthesis.
