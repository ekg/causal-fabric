# Round-10 lane `sr-discrete-boost` — discrete Lorentz/frame transformations on null-coordinate lattices

Owner: `round10-sr-discrete-boost` (`experiments/round10_sr_discrete_boost/`,
`tests/test_round10_sr_discrete_boost.py`).  Status labels: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.  All arithmetic here is exact rational `Q` (`fractions.Fraction`)
or integer `Z`; no floating point or SVD is used in any check or claim.
Bounded scans are supporting evidence with declared caps and are never used as
proofs of asymptotic/continuum statements.

This lane is kinematic only.  It defines exact discrete frame/boost maps on
1+1D null-coordinate lattices, their rational group, an exact lattice
obstruction, a modular/ring analogue, and an exact contrast with the Round-9
Galilean shear.  It makes **no** claim about QCA dynamics, continuum limits,
physical energy, or a finished theory of nature.

## 1. Conventions (declared once)

- **Units.** `c > 0` is a declared rational (default `c = 1`); `x` is in
  spatial units, `t` in time units.  No physical constants are assigned.
- **Null coordinates.** `u = c*t + x`, `v = c*t - x`; inverse
  `t = (u + v)/(2c)`, `x = (u - v)/2`.
- **Minkowski form.** `q(u,v) = u*v = c^2 t^2 - x^2` (signature `(1,1)`,
  timelike positive).  Light cone `q = 0`.
- **Causal cone.** `|x| <= c|t|` iff `u*v >= 0`; future cone (`t > 0`) iff
  `u >= 0` and `v >= 0`; past cone (`t < 0`) iff `u <= 0` and `v <= 0`;
  spacelike iff `u*v < 0`.
- **Boost.** For rational `lambda = p/q > 0` (`p, q` coprime positive
  integers)
  `B_lambda(u,v) = (lambda*u, lambda^{-1}*v)`.
  In continuum notation `lambda = sqrt((1+beta)/(1-beta)) = exp(eta)` with
  rapidity `eta = log(lambda)` and `|beta| < 1`; equivalently `beta = tanh(eta)`.
  In `(ct, x)`:
  `ct' = gamma*(ct + beta*x)`, `x' = gamma*(x + beta*ct)` with
  `gamma = (lambda + lambda^{-1})/2`, `gamma*beta = (lambda - lambda^{-1})/2`
  — both rational whenever `lambda` is rational.  The associated passive frame
  velocity is `V = -beta*c`, giving
  `ct' = gamma*(ct - (V/c)*x)`, `x' = gamma*(x - V*t)`.
- **Galilean (Round-9) comparison.** `t' = t`, `x' = x - V*t` (lattice units
  `x = a*i`, `V = v*a/tau` with integer lattice velocity `v`; see
  `experiments/round9_renorm_frame/notes.md` Sec. 3.3).
- **Lattice for obstruction statements.** `Z^2` in null coordinates `(u, v)`,
  i.e. integer null coordinates.  In `(ct, x)` with `c = 1` this is the
  union of the integer-`(t,x)` lattice (`u = v mod 2`) and its half-integer
  coset (`u != v mod 2`); other lattice conventions are separate.

All conventions are returned in `data/results.json["conventions"]` and fixed in
`core.CONVENTIONS`.

## 2. Cone equivalence and exact definitions (proved + finite scan)

**Lemma 1 (cone/interval equivalence).** *For all rational `t, x` and rational
`c > 0`:* `|x| <= c|t|` *iff* `u*v >= 0`; *for* `t >= 0`, `|x| <= c t` *iff*
`u >= 0 and v >= 0`; *for* `t <= 0`, `|x| <= c(-t)` *iff* `u <= 0 and v <= 0`.
*Proof.* `u*v = c^2 t^2 - x^2 = (c|t| - |x|)(c|t| + |x|)`; the second factor is
nonnegative and vanishes only at `t = x = 0`, where the first also vanishes.
For `t >= 0`, `u + v = 2ct >= 0`, so `uv >= 0` forces `u, v >= 0`; conversely
`u, v >= 0` gives `uv >= 0`.  The past case is symmetric.  Exact bounded scan
`core.cone_equivalence_scan` (grid `t,x in k/2`, `|k| <= 6`, `c in {1,2}`):
`338` cone-equivalence checks, `182` future-cone checks, `182` past-cone
checks, `0` failures.  Round trip `tx_from_null(null_from_tx(t,x)) = (t,x)` and
`q(null) = c^2 t^2 - x^2`: `338 + 338` checks, `0` failures
(`tx_null_roundtrip_scan`).

## 3. Exact rational boosts: group law and cone preservation (proved)

**Theorem 1 (rational boosts form a group; cone/interval preservation).**
*Let `lambda, mu in Q_{>0}` and `B_lambda(u,v) = (lambda*u, lambda^{-1}*v)`.*
1. *(group law)* `B_mu o B_lambda = B_{mu*lambda}`; `B_1 = id`;
   `B_lambda^{-1} = B_{1/lambda}`.  Hence `lambda -> B_lambda` is a group
   isomorphism `(Q_{>0}, *) -> {diag(lambda, lambda^{-1})}`.
2. *(form)* `q(B_lambda(u,v)) = (lambda u)(lambda^{-1} v) = u*v`.
3. *(orientation and cone)* `lambda > 0` preserves the signs of `u` and `v`
   individually, hence preserves the future/past light cone, the timelike
   (future/past) classes and the spacelike class.  The form `u'*v'` is
   exactly constant (`= u*v`), so the timelike/spacelike sign is preserved
   and future/past orientation is preserved.
4. *(metric form)* In `(ct,x)`, `q = c^2 t'^2 - x'^2 = c^2 t^2 - x^2`, and
   `null(t',x') = B_lambda(null(t,x))`.

*Proof.* Matrix multiplication is immediate:
`diag(mu, mu^{-1}) diag(lambda, lambda^{-1}) = diag(mu lambda, (mu lambda)^{-1})`;
inverse and identity follow; `u'v' = (lambda u)(lambda^{-1} v) = uv`; signs of
`u` and `v` are preserved because `lambda, lambda^{-1} > 0`; the `(ct,x)` form
is the linear change of basis between `(u,v)` and `(ct,x)` with determinant 1.

Exact finite scan `core.rational_boost_scan` (8 rational `lambda` values
`{1, 1/2, 2, 3/2, 2/3, 3, 4/5, 5/4}`, null points `[-3,3]^2`, 49 points):
`64` matrix group-law checks, `3136` point group-law checks, `16` identity,
`16` inverse, `392` form-invariance, `392` cone-class preservation, `392`
sign-preservation checks, all `0` failures.  Exact `(t,x)` scan
`core.boost_tx_form_scan` (`t,x in k/2`, `|k| <= 6`, `c in {1,2}`, 8 lambdas):
`2704` tx checks, `2704` form checks, `2704` null-consistency checks, `0`
failures.

**Note on intervals.** In light-cone coordinates `u` and `v` are null
coordinates; `u' = lambda u` and `v' = lambda^{-1} v` dilate each null axis
reciprocally.  Along a hyperbola `uv = K` the boost translates the point;
the sign of `uv` (time/space class) and the sign of `u` and `v` (future/past)
are exact invariants, while the coordinate interval `[0, u]` maps to
`[0, lambda u]` with exact rational scale `lambda`.  For a rational point with
`u, v in Q`, the image is in `Q` and all interval lengths scale exactly.

## 4. Rational parameterization of rapidities and exact approximation (proved)

**Theorem 2 (Cayley rational parameterization).** *The maps*
`s = (lambda - 1)/(lambda + 1) in Q cap (-1,1)` *and*
`lambda = (1 + s)/(1 - s) in Q_{>0}` *are mutually inverse bijections
`Q_{>0} <-> Q cap (-1,1)`.  Under `s = tanh(eta/2)` (so `lambda = exp(eta)`),
for rational `s`:*
`beta = 2s/(1+s^2)`, `gamma = (1+s^2)/(1-s^2)`, `gamma*beta = 2s/(1-s^2)`, *and
`M = [[gamma, gamma*beta],[gamma*beta, gamma]]` satisfies `M^T J M = J`
(`J = diag(1,-1)` in `(ct,x)`) and `det M = 1`, with rational entries.*

*Proof.* Algebraic identities; `s in (-1,1)` makes `1 - s > 0` so `lambda > 0`,
and `lambda > 0` makes `|s| < 1`; for `s = tanh(eta/2)`,
`lambda = (1+s)/(1-s) = exp(eta)`, and the half-angle formulas give the
displayed expressions.  Exact scan `core.cayley_scan` (`s = k/5`, `k=-4..4`):
`81` checks, `0` failures.  Examples: `s = -4/5 -> lambda = 1/9`,
`beta = -40/41`; `s = 0 -> lambda = 1, beta = 0`.

**Theorem 3 (rapidity transcendence).** *For rational `lambda > 0` with
`lambda != 1`, the rapidity `eta = log(lambda)` is transcendental; `eta = 0`
iff `lambda = 1`.*

*Proof.* If `eta != 0` were algebraic, then by the Lindemann–Weierstrass
theorem `exp(eta) = lambda` would be transcendental, contradicting
`lambda in Q`.  (Only the standard Lindemann–Weierstrass theorem is used; it
is not reproved here.)  Thus exact rational boosts with `lambda != 1` have
no exact rational or algebraic rapidity.  Rapidity addition is nonetheless
exact at the group level: `eta(lambda mu) = eta(lambda) + eta(mu)`
formally, and `lambda` (not `eta`) is the rational coordinate.

**Theorem 4 (exact rational bracket for `exp(eta)`).** *Let `eta in Q`,
`eta >= 0`, `n >= 0` with `eta < n + 2`, and
`E_n(eta) = sum_{j=0}^n eta^j/j!`.  Then in exact rational arithmetic*
`E_n(eta) <= exp(eta) <= E_n(eta) + eta^{n+1}/(n+1)! / (1 - eta/(n+2))`.
*For `eta < 0` apply the reciprocal to `e^{-eta}`.*  Consequently for any
rational `lambda` chosen inside the bracket `[lo, hi]`,
`|lambda - exp(eta)| <= hi - lo` and
`|log(lambda) - eta| <= log(hi/lo) <= (hi - lo)/lo` (exact rational bound).
*Proof.* Exponential series has nonnegative terms for `eta >= 0`; the tail is
bounded by the geometric series ratio `eta/(n+2)`; the logarithm inequality is
`log(1 + x) <= x`.

Exact computed brackets (`core.rapidity_scan`, midpoint choice, `0` failures):
- `eta = 1, n = 6`: `[1957/720, 31967/11760]`, width `1/4410`,
  relative width `8/95893`, midpoint `lambda = 95897/35280`; bracket contains
  the rational `27181/10000` (exact comparison).
- `eta = 1/2, n = 6`: width `1/604800`, relative width `8/7977165`.
- `eta = -1, n = 8`: reciprocal bracket, relative width `10/8877681`.
- `eta = 0, n = 3`: exact `[1, 1]`, `lambda = 1`, zero error.

No floating point is used for these values.

## 5. Exact lattice obstruction (proved) and rational refinement

**Theorem 5 (no non-trivial diagonal boost on `Z^2`).** *Let
`B_lambda = diag(lambda, lambda^{-1})` with `lambda in R\{0}`.  Then
`B_lambda(Z^2) = Z^2` iff `lambda in {+1, -1}`.*  In particular, for positive
`lambda` only `lambda = 1`.

*Proof.* `B_lambda(e_1) = (lambda, 0) in Z^2` forces `lambda in Z`;
`B_lambda(e_2) = (0, lambda^{-1}) in Z^2` forces `lambda^{-1} in Z`.  A nonzero
rational is an integer together with its reciprocal iff `lambda = +-1`.
Conversely `+-I` clearly preserve `Z^2`.  (Since `det B_lambda = 1`, the
condition `B_lambda(Z^2) subset Z^2` alone already forces equality.)

Exact scan `core.diagonal_lattice_obstruction_scan`: all coprime `p in
[-6,6]\{0}`, `q in [1,6]` (`46` pairs); the only integral images are
`lambda = 1/1` and `-1/1`; `0` failures.

**Theorem 6 (exact integral Lorentz group in null coordinates).** *The
integer matrices `M = [[a,b],[c,d]] in M_2(Z)` preserving `q(u,v) = u v`
(i.e. `q(M(u,v)) = q(u,v)` for all `(u,v)`) are exactly*
`{ I, -I, S, -S }`, *with `S = [[0,1],[1,0]]` the coordinate swap; they form
the Klein four-group `Z_2 x Z_2`.*  In `(t,x)` with `c = 1`: `I`, `-I`,
spatial reflection `diag(1,-1)` (`S`), and time reversal `diag(-1,1)` (`-S`).
There is no non-trivial boost.

*Proof.* `q(M(u,v)) = ac u^2 + (ad+bc) uv + bd v^2`, so preservation of `uv`
for all rational `(u,v)` is equivalent to `ac = 0`, `bd = 0`, `ad + bc = 1`.
Over `Z`: if `a != 0` then `c = 0`; `ad + bc = 1` forces `d != 0`; `bd = 0`
then forces `b = 0`; so `ad = 1`, i.e. `a = d = +-1` and `M = +-I`.  If `a = 0`
then `bc = 1`, so `b, c = +-1`; `bd = 0` forces `d = 0` and `M = +-S`.  Closure
is immediate (the set is a group of order 4).  Exact scan of all integer
matrices with entries in `[-2,2]` (`625` tuples) finds exactly these 4, with
`16` group-closure checks and `0` failures (`core.integral_lorentz_scan`).

**Theorem 7 (rational boosts refine the lattice commensurably).** *For coprime
positive integers `p, q`, `lambda = p/q`, the image lattice
`Lambda_{p,q} = B_{p/q}(Z^2) = (p/q)Z x (q/p)Z` satisfies:*
1. `Lambda_{p,q} subset (1/(p q)) Z^2` (indeed `(1/q)Z x (1/p)Z`).
2. `Lambda_{p,q} cap Z^2 = pZ x qZ`.
3. `Z^2 + Lambda_{p,q} = (1/q)Z x (1/p)Z`, the minimal common refinement.
4. `[Z^2 : Lambda cap Z^2] = p q = [Z^2 + Lambda : Z^2]`.
5. The preimage of `Z^2` under `B_{p/q}` is `qZ x pZ`, and `B_{p/q}` maps
   `qZ x pZ` bijectively onto `pZ x qZ`.
Thus a rational boost is a lattice isomorphism between commensurable
sublattices of index `p q`; passing between the two frames costs an exact
refinement of denominator `p q`, not an integral change of `Z^2`.

*Proof.* `B_{p/q}(u,v) = (p u/q, q v/p)`; writing `x = p u/q`, we have
`x in (p/q)Z cap Z` iff `q | u` iff `x in pZ`; symmetrically for `y`;
`Z + (p/q)Z = (1/q)Z` by Bezout since `gcd(p,q) = 1`; the indices are
`[Z^2 : pZ x qZ] = pq` and `[(1/q)Z x (1/p)Z : Z^2] = pq`; and
`B_{p/q}(q a, p b) = (p a, q b)` has inverse `B_{q/p}(p a, q b) = (q a, p b)`.  Exact bounded checks
`core.rational_lattice_image_examples` (box `[-4,4]^2` plus sum-lattice rows):
- `lambda = 2/3`: `Lambda = (2/3)Z x (3/2)Z subset (1/6)Z^2`,
  `Lambda cap Z^2 = 2Z x 3Z`, sum `(1/3)Z x (1/2)Z`, both indices `6`;
  basis images `e_1 -> (2/3, 0)`, `e_2 -> (0, 3/2)`;
  `177` point checks + `22` sum-lattice checks, `0` failures.
- `lambda = 3/2`: `Lambda = (3/2)Z x (2/3)Z subset (1/6)Z^2`,
  `Lambda cap Z^2 = 3Z x 2Z`, sum `(1/2)Z x (1/3)Z`, both indices `6`;
  `177 + 22` checks, `0` failures.
- `lambda = 2/1`: `Lambda = 2Z x (1/2)Z subset (1/2)Z^2`, cap `2Z x Z`,
  sum `Z x (1/2)Z`, indices `2`; `207 + 14` checks, `0` failures.
- `lambda = 1/2`: `Lambda = (1/2)Z x 2Z`, cap `Z x 2Z`, sum `(1/2)Z x Z`,
  indices `2`; `207 + 14` checks, `0` failures.

## 6. Modular/ring boosts (proved + finite scans; separated from the integral case)

**Proposition 8 (diagonal unit boosts over `Z_N`).** *For every `N >= 2` and
every `lambda in (Z/NZ)^x`, `B_lambda(u,v) = (lambda u, lambda^{-1} v)` mod
`N` is a bijection of `(Z/NZ)^2`, preserves `u v mod N`, and obeys the exact
group law `B_mu B_lambda = B_{mu lambda}`.  Thus the obstruction of Theorem 5
is an integrality phenomenon, not a Lorentz-algebraic one.*

*Proof.* `lambda` a unit gives inverse `lambda^{-1}` mod `N`;
`(lambda u)(lambda^{-1} v) = uv mod N`; the group law is matrix
multiplication over the commutative ring `Z/NZ`.  Exact scan
`core.modular_boost_scan` over `N in {3,4,5,6,7,8,9,10,12}`, all units:
`34` bijection checks, `2234` `uv`-invariance checks, `10252` group-law checks,
`0` failures.  Exact finite example `N = 5, lambda = 2`:
`B_2(u,v) = (2u, 3v) mod 5`; the 25 points are permuted and `u v mod 5` is
preserved; the diagonal unit boosts form a cyclic group of order
`phi(5) = 4`.

**Finite scan `core.modular_orthogonal_scan`** (all `N^4` tuples for
`N in {3,4,5,6,7,8,9,11,13}`, `58518` tuples) counts all matrices over `Z_N`
with `ac = 0`, `bd = 0`, `ad + bc = 1 mod N` (the exact condition for
preserving `uv mod N` identically):

| `N` | prime | form-preserving matrices | `phi(N)` | `2 phi(N)` (odd prime formula) | diagonal+swap | extras |
|---|---|---|---|---|---|---|
| 3 | yes | 4 | 2 | 4 | 4 | 0 |
| 4 | no | 4 | 2 | - | 4 | 0 |
| 5 | yes | 8 | 4 | 8 | 8 | 0 |
| 6 | no | 8 | 2 | - | 4 | 4 |
| 7 | yes | 12 | 6 | 12 | 12 | 0 |
| 8 | no | 8 | 4 | - | 8 | 0 |
| 9 | no | 12 | 6 | - | 12 | 0 |
| 11 | yes | 20 | 10 | 20 | 20 | 0 |
| 13 | yes | 24 | 12 | 24 | 24 | 0 |

Every form-preserving matrix found is invertible mod `N` (`0` failures).
This invertibility is also proved in general: if a prime `p | gcd(det, N)`
then reducing `ad = bc` and `ad + bc = 1` mod `p` gives `2bc = 1 mod p`;
`p = 2` is impossible, and for odd `p` we get `bc` a unit, so `ac = 0` forces
`a = 0` and `bd = 0` forces `d = 0`, contradicting `ad = bc` with `bc` a unit.
For odd primes the count `2(p-1)` is proved: `ac = 0` and `bd = 0` over a field
split into `b = c = 0` (so `ad = 1`: `p-1` diagonal unit boosts) and
`a = d = 0` (so `bc = 1`: `p-1` anti-diagonal maps).  For composite `N=6`
the scan finds `4` extra invertible solutions beyond diagonal/swap, e.g.
`[[2,3],[3,2]]` (`det = -5 = 1 mod 6`): `(2u+3v)(3u+2v) = 6u^2 + 13uv + 6v^2
= uv mod 6` for all `36` pairs (recorded in
`results.json["modular_orthogonal_scan"]["rows"]`).  Composite classifications
are finite-scan observations only, not proved formulas.

## 7. Exact contrast with the Round-9 Galilean boost (proved + formal series)

Round-9 Galilean shear (lattice `x = a*i`, integer lattice velocity `v`,
`V = v a/tau`): `t' = t`, `x' = x - V t`.  In null coordinates with
`beta = V/c`:
`u' = u - (beta/2)(u+v)`, `v' = v + (beta/2)(u+v)`; matrix
`[[1 - beta/2, -beta/2],[beta/2, 1 + beta/2]]` with determinant 1 (unipotent,
not diagonal).

**Proposition 9 (Galilean shear is not a Lorentz boost).**
1. The Galilean shear preserves every `t`-slice exactly (`t' = t`) and has
   determinant 1, but is unipotent (not diagonalisable, not a one-parameter
   subgroup of diagonal hyperbolic boosts).
2. Exact form deviation:
   `u' v' - u v = (beta/2)(u^2 - v^2) - (beta^2/4)(u^2 + v^2) - (beta^2/2) u v`.
   For `beta != 0` it is not zero in general.
3. Lightlike vectors are not preserved (causality violation).  Witnesses in
   `results.json["galilean_contrast_scan"]["witnesses"]` at `beta = 1/2`:
   `(u,v) = (1,0)` (`future_lightlike`, `uv = 0`) maps to
   `(3/4, 1/4)` (`future_timelike`, `uv = 3/16`); `(0,1)` maps to
   `(-1/4, 5/4)` (`spacelike`, `uv = -5/16`).
4. Light speed is not invariant: `(t,x) = (1,1)` (speed `c = 1`) maps to
   `(1, 1 - beta)` (speed `1 - beta = 1/2` at `beta = 1/2`).
5. Composition: Galilean parameters add, `V_total = V_1 + V_2` (equivalently
   `beta_1 + beta_2`), while Lorentz boosts compose by the relativistic law
   `beta_total = (beta_1 + beta_2)/(1 + beta_1 beta_2)` (rapidities add:
   `lambda_total = lambda_1 lambda_2`).  Exact rational witness:
   `beta_1 = beta_2 = 3/5` gives `beta_lorentz = 15/17` (`lambda = 4`,
   `lambda_1 = lambda_2 = 2`) while Galilean `beta_1 + beta_2 = 6/5 > 1`
   exceeds the speed limit.  `beta_1 = 3/5, beta_2 = 4/5` gives
   `beta_lorentz = 35/37` (`lambda = 6 = 2*3`) vs Galilean `7/5`.
   `core.velocity_addition_checks`: `11` exact checks, `0` failures.

Exact finite scan `core.galilean_contrast_scan` (`beta in {1/2, 1/3, 2/3}`,
grid `[-3,3]^2`): `147` t-slice/null-consistency checks, `147` shear/null
checks, `147` deviation-identity checks, `0` failures.

**Proposition 10 (exact `1/c` formal series; limit is the Galilean shear).**
*With `s = 1/c`, frame velocity `V` fixed, and exact truncated formal power
series over `Q[V][[s]]` (order 6), the passive Lorentz boost is*
`t' = gamma(s)*(t - V x s^2)`, `x' = gamma(s)*(x - V t)`,
*with*
`lambda(s) = sqrt((1 - V s)/(1 + V s))`,
`gamma(s) = (lambda + lambda^{-1})/2 = 1 + V^2 s^2/2 + 3 V^4 s^4/8 + O(s^6)`.
*Therefore, with the Galilean shear `t_G = t`, `x_G = x - V t`:*
- `t' - t = (V^2 t/2 - V x) s^2 + O(s^4)`
  — first deviation at order `1/c^2`; the `O(1/c)` term vanishes;
- `x' - (x - V t) = (V^2/2)(x - V t) s^2 + O(s^4)`
  (equivalently `x`-coefficient `s^2: (1/2) V^2`, `t`-coefficient
  `s^2: -(1/2) V^3`, as recorded in
  `results.json["lorentz_galilean_series"]["delta_x_over_galilean"]`);
- as `c -> infinity` at fixed `V, t, x`, `t' -> t` and `x' -> x - V t`,
  i.e. the Galilean shear is the exact `c -> infinity` limit of the Lorentz
  boost with `beta = -V/c -> 0` (equivalently `V` fixed, `beta = V/c -> 0` in
  the opposite sign convention).

*Proof.* `beta = -V/c = -V s`; `lambda = sqrt((1 - V s)/(1 + V s))`; the
series is computed by exact rational recurrence for square root/inverse in
`Q[V][[s]]`, with consistency checks `lambda^2 = (1 - Vs)/(1 + Vs)` and
`lambda * lambda^{-1} = 1` up to order 6 (both pass); `ct' = gamma(ct - (V/c)x)`
gives `t' = gamma t + (sinh/c) x = gamma t - V s^2 gamma x`, and
`x' = sinh c t + gamma x = -V gamma t + gamma x = gamma(x - V t)`.

## 8. Exact finite-check inventory (all exact `Q`/`Z`, all failures `0`)

| check | domain | count | failures |
|---|---|---|---|
| `cone_equivalence_scan` | `t,x in k/2`, `|k|<=6`, `c in {1,2}` | 338 cone + 182 future + 182 past | 0 |
| `tx_null_roundtrip_scan` | same grid | 338 roundtrip + 338 form | 0 |
| `rational_boost_scan` | 8 lambdas, 49 null points | 64 + 3136 + 16 + 16 + 392 + 392 + 392 | 0 |
| `boost_tx_form_scan` | 8 lambdas, `t,x in k/2`, `|k|<=6`, `c in {1,2}` | 2704 tx + 2704 form + 2704 null | 0 |
| `cayley_scan` | `s = k/5`, `k=-4..4` | 81 | 0 |
| `rapidity_scan` | `eta in {1, 1/2, -1, 0}`, `n <= 8` | 16 | 0 |
| `velocity_addition_checks` | 5 rational `(beta1, beta2)` pairs | 11 | 0 |
| `integral_lorentz_scan` | integer matrices entries `[-2,2]` | 625 tuples; 16 closure | 0 |
| `diagonal_lattice_obstruction_scan` | coprime `p in [-6,6]\{0}`, `q in [1,6]` | 46 pairs | 0 |
| `rational_lattice_image_examples` | 4 `(p,q)` pairs, box `[-4,4]^2` | 177+22, 177+22, 207+14, 207+14 | 0 |
| `modular_boost_scan` | `N in {3,4,5,6,7,8,9,10,12}`, all units | 34 + 2234 + 10252 | 0 |
| `modular_orthogonal_scan` | `N in {3,4,5,6,7,8,9,11,13}`, all `N^4` matrices | 58518 tuples, 100 preserving | 0 |
| `galilean_contrast_scan` | 3 betas, grid `[-3,3]^2` | 147+147+147 | 0 |
| `lorentz_galilean_series` | `Q[V][[s]]` to order 6 | 2 series consistency checks | 0 |

Machine-readable results: `data/results.json` (`summary.total_failures = 0`);
hashes in `manifest.json`.

## 9. What is proved vs finite-scan, and limitations

- **Proved** (structural arguments in Sections 2–7): cone equivalence;
  rational-boost group law, identity/inverse, `uv` invariance, cone/orientation
  preservation; Cayley rational parameterization; rational bracket for
  `exp(eta)`; diagonal lattice obstruction on `Z^2`; exact integral Lorentz
  group `{+-I, +-S}`; commensurable refinement index `pq`; diagonal unit
  boosts over `Z_N`; odd-prime modular orthogonal count `2(p-1)`; Galilean
  shear form deviation and light-cone violation; exact `1/c` series and
  Galilean limit.
- **Finite-scan evidence only**: bounded grid counts, bounded matrix scans
  (`integral_lorentz_scan`, `diagonal_lattice_obstruction_scan`), composite
  modular counts (`N=6` extras, `N=4,8,9`), and all bounded lattice-image
  point checks.  None of these establishes an asymptotic or continuum claim.
- **Transcendence of `log(lambda)`**: uses the standard Lindemann–Weierstrass
  theorem as an external theorem; it is not reproved in this lane.
- **Lattice convention**: obstruction statements use `Z^2` in null
  coordinates `(u,v)`.  If the declared lattice is instead integer `(t,x)`
  (the checkerboard `u = v mod 2` sublattice with `c = 1`), the exact integral
  group of that lattice is a separate question not analysed here; the
  rational-boost commensurability statements are stated for the null lattice.
- **Sign convention**: `B_lambda` acts as `u -> lambda u, v -> lambda^{-1} v`
  and corresponds to passive-frame velocity `V = -beta c`.  Reversing the
  sign of `beta` gives the mirror convention; all statements are exact under
  the declared convention and the close relation is written explicitly in
  Section 7/Proposition 10.
- **Modular claims** are finite-ring statements and are not claimed to be
  continuum Lorentz symmetry or a physical lattice realisation.
- No claims about QCA unitarity, dispersion, energy, or continuum limits are
  made in this lane; those belong to sibling lanes (`sr-continuum-limit`,
  `qca-dirac`, `qca-nosignal`, `relativistic-objects`).

## 10. Next step

Integrate this lane's exact rational-boost/obstruction vocabulary into the
sibling `sr-continuum-limit` and `qca-nosignal` lanes: use `B_lambda` as the
exact null-coordinate frame map, and state the continuum Lorentz wish as a
scaling-limit statement with the rational-lattice refinement of Theorem 7 as
the exact lattice obstruction.  A separate fixed-frame/wiring cost statement
(if needed) should be charged in a declared causal/wiring model and not in
this kinematic lane.
