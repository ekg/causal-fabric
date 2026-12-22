# Round-10 lane W6 `qca-doubling` — fermion doubling and lattice obstructions

Owner: `round10-qca-doubling` (`experiments/round10_qca_doubling/`,
`tests/test_round10_qca_doubling.py`).  Status labels used in this lane:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  All certificates are exact over
`Q(i, sqrt2)` (see Section 0); the only floating-point work is in the
explicitly separated `numerically_supported` section of `data/results.json`.

This lane is an audit of exact lattice obstructions for **declared** finite
Hamiltonian symbols and **declared** 1+1D QCA symbols.  It does not state a
general Nielsen–Ninomiya theorem beyond the declared hypotheses, does not
prove a continuum-limit theorem, and makes no physical-energy, hardware or
"completed theory" claim.  Primary-source audit of the Nielsen–Ninomiya
literature is owned by the Round-10 source-audit lane (W12); the citations in
Section 8 are standard references and were not independently re-fetched here.

## 0. Declared arithmetic, lattice and Fourier conventions

* **Exact field.** Every certificate in `core.py` is computed in
  `FieldNum = Q(i, sqrt2)` (elements `a + b i + c sqrt2 + d i sqrt2` with
  `a,b,c,d` exact `fractions.Fraction`), exact univariate polynomials `Poly`
  over `FieldNum`, and exact integer-exponent multivariate Laurent polynomials
  `MPoly`.  `FieldNum` includes `i`, `sqrt2` and the primitive 8th root of
  unity `zeta_8 = (1+i)/sqrt2`; its root-of-unity subgroup is
  `mu_8 = {zeta_8^k : k=0..7}` (verified exactly).  No floating point enters
  any proof certificate.
* **Lattice / momentum.** Lattice spacing `a`, time step `tau`, speed unit
  `c = a/tau`; dimensionless momentum `theta_j = k_j a`; Brillouin zone
  `T^d = R^d/(2*pi*Z)^d`, `z_j = exp(i theta_j)` on the unit torus
  `|z_j| = 1`.
* **Fourier convention.** `|k> = sum_n exp(-i k a n)|n>`.  The right shift
  `(T psi)_n = psi_{n-1}` has symbol `z = exp(i theta)`; therefore
  `sin(theta) = (z - z^{-1})/(2 i)` and `cos(theta) = (z + z^{-1})/2`.
  Symbols are written with `a = 1`; restoring `a` multiplies every
  `sin(theta_j)` by `1/a` and does not change any zero mode or chirality.
* **Locality.** Every declared Hamiltonian symbol has finite support
  `S subset Z^d` with `max |r| = 1` (nearest-neighbour finite-difference
  stencil, radius 1).  Every declared QCA is a one-step shift-invariant
  unitary with neighbourhood radius 1: an on-site `2 x 2` coin followed by a
  coin-conditioned nearest-neighbour shift (or a symmetric split-step version).

## 1. Definitions

### 1.1 Hamiltonian symbols

A translation-invariant finite-range Hermitian lattice symbol is an `m x m`
Laurent-polynomial matrix `H(theta) = sum_{r in S} h_r z^r` with finite
`S subset Z^d`, `h_r` complex matrices, and `H(theta)^dagger = H(theta)` for
all `theta in T^d` (equivalently `H^\dagger(z) := conj(H(z^{-1}))^T = H(z)` on
the torus).

Declared families (units `a = 1`):

| label | dimension | matrices | symbol |
|---|---|---|---|
| `naive_d1` | 2x2 (1+1D) | `sigma_x, sigma_z` | `sin(theta_1) sigma_x + m sigma_z` |
| `naive_d2` | 2x2 (2+1D) | `sigma_x, sigma_y, sigma_z` | `sin(theta_1) sigma_x + sin(theta_2) sigma_y + m sigma_z` |
| `naive_d3_weyl_2comp` | 2x2 (3D Weyl) | `sigma_1, sigma_2, sigma_3` | `sum_j sin(theta_j) sigma_j` |
| `naive_d3_dirac_4comp` | 4x4 (3+1D Dirac, chiral basis) | `gamma_5 = diag(-I_2, I_2)` | `[[-sigma.s, m I_2], [m I_2, sigma.s]]` with `sigma.s = sum_j sin(theta_j) sigma_j` |
| `wilson` | as above | beta part | replace `m` by `M(theta) = m + r sum_j (1 - cos theta_j)` in the beta/(off-diagonal chiral) part |

The 4-component Dirac symbol in the chiral basis has `det = (sum_j sin^2 +
m^2)^2` and `H^2 = (sum_j sin^2 + m^2) I_4`; its `gamma_5` blocks are the two
2-component Weyl blocks `-sigma.s` and `+sigma.s`.  (The more familiar
Dirac-basis `alpha_j = gamma^0 gamma^j`, `beta = gamma^0` is unitarily
equivalent; the chiral basis makes the Weyl decomposition explicit.)

### 1.2 Zero modes, gap closings and chirality

* **Zero-mode momentum** of a Hamiltonian symbol: `theta in T^d` with
  `det H(theta) = 0`.  **Kernel dimension** is `dim ker H(theta)`.  The
  **determinant multiplicity** at a zero is the order of vanishing of
  `det H` at that torus point in local momentum coordinates.
* **Gap closing of a QCA symbol** `U(theta)` at quasienergy `lambda in
  {+1, -1}` (`phi = 0` or `phi = pi/tau`, since eigenvalues are written
  `exp(-i omega tau)`): `theta in T^d` with `det(U(theta) - lambda I) = 0`.
  We report **gap-closing momentum count** (distinct `theta`) and
  **gap-closing pair count** (distinct `(theta, lambda)`), together with
  exact kernel dimensions and determinant multiplicities.
* **Doubler count (declared convention).** For Hamiltonians we report the
  number of distinct zero-mode momenta at fixed mass (with kernel dimensions
  and charges); for QCAs we report the exact list of gap-closing momenta and
  pairs.  We do not identify the Floquet quasienergy-`pi` partner with a
  physical doubler by convention alone; the exact counts make the convention
  explicit (see Section 4.4).
* **Node chirality** is defined from the exact normalized mass deformation:
  * d=1, `H = h(theta) sigma_x + (m + g(theta)) sigma_z` with real
    trigonometric `h, g`: at a zero `(theta_*, m_*)` (so `h(theta_*)=0`,
    `m_* = -g(theta_*)`),
    `chi(theta_*) = sign( h'(theta_*) * d h_z/d m ) = sign h'(theta_*)`.
  * d=2, `H = h_x sigma_x + h_y sigma_y + (m + g) sigma_z`: at a zero
    `(theta_*, m_*)`,
    `chi = sign det d(h_x, h_y, m+g)/d(theta_1, theta_2, m)`, which for our
    corners reduces to `sign(cos theta_1 cos theta_2)`.
  * d=3 Weyl `H = sum_j s_j sigma_j`: `chi = sign det d(s_1,s_2,s_3)/d(theta)`
    `= sign(prod_j cos theta_j)` at a corner.
  * d=3 4-component Dirac in the chiral basis: each corner hosts two Weyl
    components (the two `gamma_5` blocks) with charges `+chi` and `-chi`.

## 2. Naive finite-difference Dirac/Weyl symbols (proved)

**Theorem 2.1 (exact symbols).** Over `Q(i, sqrt2)`, as identities in the
Laurent ring (verified exactly by `MPoly` determinant/`H^2` certificates in
`data/results.json`):

| family | `H^2` | `det H` |
|---|---|---|
| `naive_d1` | `(sin^2 theta_1 + m^2) I_2` | `-(sin^2 theta_1 + m^2)` |
| `naive_d2` | `(sin^2 theta_1 + sin^2 theta_2 + m^2) I_2` | `-(sin^2 theta_1 + sin^2 theta_2 + m^2)` |
| `naive_d3_weyl_2comp` | `(sum_j sin^2 theta_j) I_2` | `-(sum_j sin^2 theta_j)` |
| `naive_d3_dirac_4comp` | `(sum_j sin^2 theta_j + m^2) I_4` | `(sum_j sin^2 theta_j + m^2)^2` |

All four symbols are Hermitian on the torus (exact identity
`H^dagger(theta) = H(theta)`, checked symbolically).

**Theorem 2.2 (zero modes, degeneracies, chirality).** Over real momenta
`theta in T^d` and rational `m`, `sum_j sin^2 theta_j + m^2 >= 0` with
equality iff `m = 0` and all `sin theta_j = 0`, i.e. `theta_j in {0, pi}`
(`z_j = (-1)^{n_j}`, `n_j in {0,1}`).  Exact zero-mode/charge lists:

| family | mass | distinct zero momenta | kernel dim at each node | total kernel dim | Weyl charges | net |
|---|---|---|---|---|---|---|
| `naive_d1` | `m=0` | 2 (`z_1 = +1`, `-1`) | 2 | 4 | `+1` at `theta=0`, `-1` at `theta=pi` | 0 |
| `naive_d2` | `m=0` | 4 (`(z_1,z_2) in {+1,-1}^2`) | 2 | 8 | `chi = (-1)^{n_1+n_2}`: 2 `+`, 2 `-` | 0 |
| `naive_d3_weyl_2comp` | (massless) | 8 (`z in {+1,-1}^3`) | 2 | 16 | `chi = (-1)^{n_1+n_2+n_3}`: 4 `+`, 4 `-` | 0 |
| `naive_d3_dirac_4comp` | `m=0` | 8 (`z in {+1,-1}^3`) | 4 (two Weyl blocks) | 32 | two Weyl charges `+chi, -chi` per corner: 8 `+`, 8 `-` | 0 |
| all | `m != 0` (d=1,2,4comp d=3) | 0 | 0 | 0 | — | 0 |

For `d=1,2` the exact Laurent factorization of the determinant at `m=0` is
recorded in `data/results.json`:
`det H_{d=1} = (z^2-1)^2/(4 z^2)` with cyclotomic content
`Phi_1^2 Phi_2^2`; for `d=2`, with
`A_pm = z_2(z_1^2-1) +- i z_1(z_2^2-1)`,
`det H_{d=2} = A_+ A_- /(4 z_1^2 z_2^2)`, and on the torus
`A_+ = 2 z_1 z_2 (i sin theta_1 - sin theta_2)`, so the torus zero set is
exactly `sin theta_1 = sin theta_2 = 0` (both sines are real on the torus).

So the naive finite-difference Dirac operator in `d` spatial dimensions has
exactly `2^d` zero-mode momenta at `m=0` (with the internal 2-component/4-
component representation degeneracy listed above): `2` for 1+1D, `4` for
2+1D, `16` Weyl components (`8` of each chirality) = `8` four-component Dirac
species in 3+1D.

## 3. Exact obstruction statement (declared hypotheses only)

**Obstruction O1 (constant-mass net-chirality balance; proved).**
Hypotheses:

* **H1 (translation invariance and finite-range locality):**
  `H(theta) = sum_{r in S} h_r z^r` with finite `S subset Z^d` (max `|r| = 1`
  for the declared families).
* **H2 (periodicity):** `theta in T^d`; no boundary.
* **H3 (Hermiticity):** `H(theta)^dagger = H(theta)` on `T^d`.
* **H4 (constant mass matrix, 2-component Dirac form):** for `d=1`,
  `H(theta) = h(theta) sigma_x + m sigma_z`; for `d=2`,
  `H(theta) = h_x(theta) sigma_x + h_y(theta) sigma_y + m sigma_z`, with
  `h, h_x, h_y` real trigonometric polynomials (finite Laurent polynomials in
  `z_j` real-valued for real `theta_j`) and `m` a constant coefficient (no
  momentum-dependent mass texture).
* **H5 (transversal isolated zeros):** the zero set `Z(H_0)` on `T^d` is
  finite and at every zero the relevant Jacobian/derivative is nonzero.

Then `sum_{theta_* in Z(H_0)} chi(theta_*) = 0`.  Consequently, if there is
any zero mode at `m=0`, there are at least two with opposite charges:
`|Z(H_0)|` cannot be odd with a single net chirality.

*Proof sketch.*
`d=2`: `f = (h_x, h_y): T^2 -> R^2` is smooth; the local index of an isolated
zero is `sign det Df`, and the signed count of preimages of a regular value is
independent of the value.  Since the image of the compact torus is bounded,
choose a regular value outside the image; its signed preimage count is `0`.
Equivalently, the pullback of the angular form `d arg` is closed on the
punctured torus and integrates to zero over a closed surface minus small
disks.  `d=1`: a periodic real smooth function with simple zeros has
alternating derivative signs, so the signed zero count is zero.
The declared naive families satisfy H1–H5 and their exact charges are
enumerated in Theorem 2.2.  ∎

**Obstruction O2 (mass-axis spectral-flow balance; proved for d=1 with
arbitrary real mass texture, verified exactly for the declared d=2,3 Wilson
family).** Let `d=1`,
`H(theta, m) = h(theta) sigma_x + (m + g(theta)) sigma_z` with `h, g` real
trigonometric polynomials and simple zeros of `h`.  Then the zeros are
`(theta_*, m_*)` with `h(theta_*) = 0`, `m_* = -g(theta_*)`,
`chi(theta_*) = sign h'(theta_*)`, and
`sum_{(theta_*, m_*): H = 0} chi = sum_{h(theta_*)=0} sign h'(theta_*) = 0`.
For the declared Wilson family in `d=2,3` the total over the mass axis is
`sum_{K=0}^{d} C(d,K) (-1)^K = (1-1)^d = 0` in Weyl weights; this is an exact
corner computation for the declared family, not a general theorem for
arbitrary momentum-dependent mass textures in `d >= 2`.

**What is *not* claimed; exact scope of Nielsen–Ninomiya.**  We do **not**
state a general no-go theorem.  O1 is an exact balance theorem for the
declared constant-mass, finite-range, translation-invariant, periodic,
Hermitian classes and its proof uses only H1–H5.  The standard
Nielsen–Ninomiya no-go (Nielsen & Ninomiya 1981a,b; see Section 8) is stated
under its own hypotheses (locality, translation invariance, periodicity,
chiral symmetry and a net chiral zero-mode count); verifying and quoting its
exact theorem numbers/hypotheses is the job of the Round-10 source-audit lane
(W12), not of this lane.  O1 is not an extension of that theorem and O2 shows
that the "net chirality zero at fixed mass" statement is false once the
constant-mass hypothesis H4 is dropped (Wilson counterexample, Section 3.2).

### 3.1 Wilson term: exact algebra (proved)

Let `M(theta) = m + r sum_j (1 - cos theta_j)` with rational `r` and
`H_W = H_naive + M(theta) beta` (for `d=1,2`: `M sigma_z` in
`sigma_x/sigma_y` kinetic part; for `d=3`: `M` in the off-diagonal chiral
blocks of the 4-component symbol).  Exact `MPoly` certificates verify:

* `H_W(theta)^2 = (sum_j sin^2 theta_j + M(theta)^2) I` for `d=1,2,3`
  (2-component for `d=1,2`, 4-component chiral for `d=3`);
* `det H_W = -(sum_j sin^2 + M^2)` (2x2) and `(sum_j sin^2 + M^2)^2`
  (4x4);
* zeros occur iff `theta_j in {0, pi}` for all `j` and
  `m + 2 r K = 0`, where `K = #{j : n_j = 1}`.  Equivalently the zero-mode
  momenta are the corners with `m = -2 r K`, and for rational `r != 0` the
  mass values are `0, -2r, ..., -2dr`.  For all other `m` there are no zero
  modes.
* `d=1,2` chirality at a zero corner is `chi = (-1)^{sum_j n_j}`; in `d=3`
  4-component Dirac each zero corner has two Weyl charges `+chi` and `-chi`.
* At fixed `m=0`: exactly one zero corner `theta = 0` for `r != 0`
  (`d=1,2`: net chirality `+1`; `d=3` 4-component: net `0` with one `+` and
  one `-` Weyl component).

Exact `d=1` Laurent factorizations (`z = exp(i theta)`):

* `m = 0`: `det H_W = (z-1)^2 [(z+1)^2 - r^2 (z-1)^2]/(4 z^2)`; at `r=1`
  this is `(z-1)^2/z` with cyclotomic content `Phi_1^2` and double root
  `z=1`.  The extra roots `z = (1+r)/(1-r), (1-r)/(1+r)` are rational with
  `|z|^2 - 1 != 0` for rational `r != 0, +-1` (e.g. `r=2`: `z in {-3, -1/3}`,
  `|z|^2 - 1 = 8`).
* `m = -2r`: `det H_W = (z+1)^2 [(z-1)^2 - r^2 (z+1)^2]/(4 z^2)`; at `r=1`
  this is `-(z+1)^2/z` with cyclotomic content `Phi_2^2` and double root
  `z=-1`.  On the torus the real sum-of-squares identity leaves only `z=-1`.

### 3.2 Counterexamples (refuted naive universal claims)

* **"A single zero mode at fixed mass is impossible for any local
  translation-invariant Hermitian periodic symbol."**  **Refuted** by the
  Wilson family at `m=0, r != 0` (`d=1` and `d=2`): exactly one zero-mode
  momentum (`theta=0`) with net chirality `+1`.  This violates only the
  constant-mass hypothesis H4; the exact mass-axis balance O2 still holds
  (`+1` at `m=0`, `-1` at `m=-2r` in `d=1`; `+1, -2, +1` at
  `m=0, -2r, -4r` in `d=2`).
* **"A spectral chiral symmetry `{Gamma, H} = 0` alone prevents a single zero
  mode at fixed mass."**  **Refuted** by 1D Wilson: with `Gamma = sigma_y`,
  `{sigma_y, H_W} = 0` holds identically as a symbolic polynomial identity
  (`core.counterexample_records`), yet at `m=0, r=1` there is one zero mode at
  `theta=0` of charge `+1`.  The missing hypothesis is the constant mass
  coefficient (H4), not the existence of an anticommuting involution.
* **"Wilson's term keeps the exact spectral chiral symmetry in `d=2`."**
  Not used/claimed: in `d=2` the 2-component `H_W` contains `sigma_x`,
  `sigma_y`, `sigma_z` with nonzero coefficients, so no single involution
  anticommutes with all three; Wilson breaks that spectral chiral symmetry in
  `d=2` and lifts all doublers at `m=0` (only `theta=(0,0)` remains).

## 4. Declared 1+1D QCA families (exact)

QCA conventions: state space `C^2` per site (coin), shift
`S(theta) = diag(z, z^{-1})` (coin 0 moves right, coin 1 moves left; symbol
`diag(e^{i theta}, e^{-i theta})` in the declared Fourier convention), and:

* **Coin family** `C(t) = cos(theta_c) I - i sin(theta_c) sigma_x`, with
  rational half-angle parameter `t = tan(theta_c/2) in Q`,
  `cos theta_c = (1-t^2)/(1+t^2)`, `sin theta_c = 2t/(1+t^2)`; `C(infinity)`
  (`theta_c = pi`) is `-I`.  All entries lie in `Q(i)` and
  `C^dagger C = I` exactly (`c^2 + s^2 = 1`).
* **Coined walk** `U_1(t) = S(theta) C(t)`.
* **Symmetric split-step walk** `U_2(t_h) = C(t_h) S(theta) C(t_h)`.
* **Hadamard walk** `U_H(theta) = S(theta) H`,
  `H = (1/sqrt2)[[1, 1], [1, -1]]` (entries in `Q(sqrt2)`), which is the
  standard 1+1D Hadamard quantum walk in the declared Fourier/shift
  convention.  Note `H` has `det H = -1`, whereas the `C(t)` family has
  `det C = +1`; both are declared explicitly.

### 4.1 Exact characteristic polynomial and dispersion identity (proved)

For independent symbols `c, s, z, lambda`:
`det(lambda I - S(theta) C) = lambda^2 - c (z + z^{-1}) lambda + (c^2+s^2)`.
On the declared coin circle (`c^2+s^2=1`), for the unitary symbol with
`det U = 1`, the eigenvalues are `exp(+- i omega(theta) tau)` with the exact
dispersion identity

`cos(omega(theta) tau) = cos(theta_c) cos(k a)`.

Exact Laurent-ring unitarity `U^dagger U = I` is verified for all declared
coins (`C(t)` rational grid, `C(pi)`, Hadamard) and for the split-step symbol.

For the symmetric split-step symbol,
`det(lambda I - C_h S C_h) = lambda^2 - (c_h^2 - s_h^2)(z + z^{-1}) lambda +
(c_h^2 + s_h^2)^2` exactly in independent symbols; on rational half-angle
parameters `c_h^2+s_h^2=1`, this is the coined-walk characteristic polynomial
with `cos theta_c = c_h^2 - s_h^2`.

### 4.2 Exact gap equations over `Q(i, sqrt2)` (proved)

For `lambda = +1` and `lambda = -1`, clearing the negative power of `z` gives
`P_lambda(z) = z det(U_1(z) - lambda I) = -lambda c z^2 + 2 z - lambda c`
(using `c^2+s^2=1`).  For `c != 0` the factorization over `Q(i)` is exact:

* `lambda = +1`: `P_+(z) = -c (z - r_+)(z - r_-)`,
* `lambda = -1`: `P_-(z) = c (z + r_+)(z + r_-)`,

with `r_+ = (1+s)/c = (1+t)/(1-t)` and `r_- = (1-s)/c = (1-t)/(1+t)`
in `Q` for rational `t`.  Exact unit-circle test: for rational `t`,
`|r_+|^2 - 1 = 0` iff `t = 0` (equivalently `|r_+| = 1` iff `t = 0`, since
`(1+t)^2 = (1-t)^2` iff `t=0`).  For `c = 0` (`t = +-1`, `theta_c = +-pi/2`),
`P_+ = P_- = 2 z`, no roots.

Exact gap-closing list (rational `t`, `z` on the unit torus):

| coin parameter | `lambda = +1` | `lambda = -1` | gap-closing pairs | distinct momenta |
|---|---|---|---|---|
| `t = 0` (`theta_c = 0`, `C = I`) | `z = 1` (double root; kernel dim 2) | `z = -1` (double root; kernel dim 2) | 2 | 2 |
| `t = infinity` (`theta_c = pi`, `C = -I`) | `z = -1` (double; kernel dim 2) | `z = 1` (double; kernel dim 2) | 2 | 2 |
| finite rational `t != 0` | none (`|c|<1`; roots `r_+-, -r_+-` off the unit circle, e.g. `t=1/2`: `z in {3, 1/3}` for `+1`, `{-3, -1/3}` for `-1`, `|z|^2-1 = 8` or `-8/9`) | none | 0 | 0 |
| `t = +-1` (`theta_c = +-pi/2`, `c = 0`) | none (`P=2z`) | none | 0 | 0 |

Cyclotomic content: at `t=0`, `P_+ = -Phi_1^2`, `P_- = Phi_2^2`; for
`t=1/2` the monic gap polynomial is `z^2 - (10/3) z + 1`, a non-cyclotomic
polynomial (no factor `Phi_m` for `m <= 16`).  Exact `gcd(P_lambda(z),
z^N - 1)` over `Q(i, sqrt2)` for `N = 1..12` agrees with the root list and
with the finite-ring nullities (Section 5).

### 4.3 All real coin angles and the mass interpretation (proved)

For real `theta_c in (0, pi)`, `|cos theta_c| < 1`, hence
`|cos(omega tau)| = |cos theta_c cos(ka)| < 1` for every `k`: there are **no**
gap closings at `lambda = +-1`.  The two quasienergy gaps (distance of the
eigenvalues from `+1` and from `-1`) are both

`Delta(theta_c) = arccos(|cos theta_c|)/tau = min(theta_c, pi - theta_c)/tau > 0`.

The band `omega(theta) tau = arccos(cos theta_c cos theta)` ranges over
`[arccos|cos theta_c|, pi - arccos|cos theta_c|]`, so:

* `0 < theta_c < pi/2` (`cos theta_c > 0`): unique minimizing momentum
  `theta = 0` (`z = 1`);
* `pi/2 < theta_c < pi` (`cos theta_c < 0`): unique minimizing momentum
  `theta = pi/a` (`z = -1`);
* `theta_c = pi/2` (`cos theta_c = 0`): flat bands, `omega tau = pi/2` for all
  `theta`, both gaps `pi/(2 tau)`; no unique band-edge momentum.

At `theta_c = 0`: `cos(omega tau) = cos(ka)`: linear crossings at
`(k = 0, lambda = +1)` and `(k = pi/a, lambda = -1)` with group velocities
`+-c` (massless, doubled).  At `theta_c = pi`: crossings at
`(k = 0, lambda = -1)` and `(k = pi/a, lambda = +1)`.

**Coin angle as mass; how doublers are lifted/moved.**  Near `k = 0` and
small `theta_c`, the exact identity gives the Taylor expansion (elementary,
exact rational coefficients)

`omega^2 tau^2 = theta_c^2 + (k a)^2 - (1/3) theta_c^2 (k a)^2 + O(6)`,

i.e. `omega^2 = c^2 k^2 + Delta^2 + O(4)` with `Delta = theta_c/tau` playing
the role of the Dirac mass `m c^2`; the leading relativistic dispersion is
recovered with an explicit quartic remainder (a uniform remainder bound and
continuum-limit theorem are owned by the W4/W5 lanes and are not claimed
here).  Turning on `theta_c != 0` lifts the `k = pi/a` gap closing from
quasienergy `pi/tau` / `0` to distance `(pi - theta_c)/tau` from quasienergy
0 (for `theta_c < pi/2`), i.e. to the lattice-cutoff scale `O(1/tau)` as
`theta_c -> 0`, not to a degenerate low-energy partner; hence the massive
coined walk has a single low-energy band edge and no low-energy doubler in
this declared sense.  At `theta_c = 0` the mass vanishes and both momenta
`k=0, pi/a` are gapless.

### 4.4 Exact antiperiodicity / staggered pairing (proved)

For any momentum-independent constant coin (coined or symmetric split-step),
`S(theta + pi) = -S(theta)` and therefore

`U(theta + pi) = -U(theta)`

identically as Laurent-polynomial matrices (verified exactly for all declared
coins).  Equivalently `lambda` is an eigenvalue of `U(theta)` iff `-lambda` is
an eigenvalue of `U(theta + pi)`.  Hence gap closings pair exactly as
`(theta, lambda) <-> (theta + pi, -lambda)`.

Consequences: the identity-coin QCA (`t=0`) has two gap-closing pairs
`(k=0, lambda=+1)` and `(k=pi/a, lambda=-1)`; the Hadamard walk has four
pairs (both `lambda=+-1` at both `k=0` and `k=pi/a`) because its coin has
eigenvalues `+-1`; the massive coined walk with `0<theta_c<pi` has none.
Whether one calls the `lambda=-1` (quasienergy `pi/tau`) partner a "doubler"
is a convention about the Floquet quasienergy origin; the exact list of
pairs and momenta is independent of that convention.

### 4.5 Hadamard walk exact certificates (proved)

For `U_H = S(theta) H` with `H = (1/sqrt2)[[1,1],[1,-1]]` over `Q(sqrt2)`:

* `U_H^dagger U_H = I` (Laurent ring);
* `det U_H = -1`, `Tr U_H = (z - z^{-1})/sqrt2`;
* `det(U_H - I) = -Tr U_H = (z^{-1} - z)/sqrt2`,
  `det(U_H + I) = Tr U_H = (z - z^{-1})/sqrt2`;
* cleared polynomials: `-(z^2-1)/sqrt2` and `(z^2-1)/sqrt2`, exact
  factorization over `Q(sqrt2)`: `(1/sqrt2)(z-1)(z+1)` times `-1` / `+1`;
  cyclotomic content `Phi_1 Phi_2` (roots `z=+1, -1`, both roots of unity of
  orders 1 and 2);
* at each of `z = +1` and `z = -1`, `dim ker(U_H - I) = 1` and
  `dim ker(U_H + I) = 1`: 4 gap-closing pairs, 2 distinct gap-closing
  momenta;
* exact eigenvectors of `H`: `v_+ = (1, sqrt2 - 1)^T` (`H v_+ = v_+`) and
  `v_- = (1, -1 - sqrt2)^T` (`H v_- = -v_-`) — verified exactly over
  `Q(sqrt2)`;
* `U_H(theta + pi) = -U_H(theta)`; the `k=pi/a` gap closings are the exact
  staggered partners of the `k=0` ones.

### 4.6 Split-step exact certificates (proved)

For `U_2(t_h) = C(t_h) S C(t_h)`: unitary; exact charpoly as in Section 4.1;
for rational half-angle `t_h`, full coin parameter
`cos theta_c = c_h^2 - s_h^2`; on the declared grid `t_h in {0, 1/2, 1/3, 2, 1}`
the gap-closing pair count is 2 only when `|cos theta_c| = 1` (`t_h = 0` or
`t_h = 1`, i.e. `theta_c = 0` or `pi`) and 0 otherwise.  Exact cleared gap
polynomials and factorizations are in `data/results.json`; e.g. `t_h = 1/2`
gives `c_h = 3/5, s_h = 4/5`, full `cos theta_c = -7/25`,
`P_+(z) = (7/25) z^2 + 2 z + 7/25` with roots `z = -7, -1/7` (no unit-circle
roots).

### 4.7 Counterexamples to naive universal QCA claims (refuted)

* **"All local QCA are doubler-free."**  **Refuted** by the translation QCA
  `U_1(t=0) = S(theta)` (one-step, unitary, radius 1, translation invariant):
  2 gap-closing pairs / 2 distinct momenta `z = +1, -1`; and by the Hadamard
  walk `U_H`: 4 gaps-closing pairs / 2 distinct momenta `z = +1, -1`, both
  valid QCA with nonzero coin.
* **"All local QCA have doublers."**  **Refuted** by the massive coined walk
  `U_1(t=1/2)` (and every finite rational `t != 0`, and every real
  `theta_c in (0, pi) \ {pi/2}`): exact 0 gap closings at `lambda = +-1` and
  exact positive gap `arccos(|cos theta_c|)/tau`; e.g. `t = 1/2`:
  `arccos(3/5)/tau > 0`.

## 5. Finite-ring exact certificates (bounded, exact)

For the periodic ring `Z_N` (dimensionless momenta `z^N = 1`), the shift is
the permutation matrix `T` (`(T psi)_n = psi_{n-1 mod N}`) and
`sin(theta) -> (T - T^{-1})/(2 i)`, `cos(theta) -> (T + T^{-1})/2`.  Every
finite-ring matrix is built exactly over `Q(i, sqrt2)` (no roots of unity
needed explicitly), and its rank/nullity/characteristic polynomial are computed
by exact RREF and Faddeev–LeVerrier.

**Theorem 5.1 (exact symbol–ring identity).**  For the declared 1D
Hamiltonian symbols (naive and Wilson) and the declared QCA symbols,

`charpoly(H_N)(lambda) = prod_{z^N = 1} det(lambda I - H(z))`

(and the same for `U_N`), computed exactly as the resultant
`Res_z(z^N - 1, det(lambda I - H(z)))` with the exact sign for cleared
negative powers.  Verified exactly for all `N = 1..6` for:

* 1D Hamiltonian: naive `m in {0, 1/2}` and Wilson `r=1`,
  `m in {0, -2}` (4 cases × 6 `N` = 24 resultant identities);
* QCA: coins `C(0)`, `C(1/2)`, Hadamard (3 cases × 6 `N` = 18 resultant
  identities).

All 42 exact identities hold (`data/results.json`:
`finite_ring_hamiltonians.charpoly_resultant_all_ok`,
`finite_ring_qca.charpoly_resultant_all_ok`).

**Theorem 5.2 (ring nullity = symbol prediction).**  For each finite ring
momentum `z` with `z^N = 1`, the nullity of `H_N` (resp. `U_N - lambda I`) is
the sum over ring momenta of the symbol kernel dimensions.  Exact RREF
comparisons:

* 1D Hamiltonians: `N = 1..8`, naive `m in {0, 1, -1, 1/2}` and Wilson
  `r in {1, 1/2}`, `m in {0, -2r, 1}` (all 80 checks pass).  Exact pattern:
  naive `m=0` nullity `4` (`N` even) or `2` (`N` odd); naive `m!=0` nullity
  `0`; Wilson `r!=0, m=0` nullity `2` for all `N` (only `z=1`), Wilson
  `m=-2r` nullity `2` only for even `N`, generic `m` nullity `0`.
* 2D Hamiltonians on `Z_N x Z_N` (`N = 2, 3`, matrix dims `8, 18`): naive
  `m=0` nullity `8` (`N=2`) and `2` (`N=3`), naive `m=1` nullity `0`,
  Wilson `r=1, m=0` nullity `2`; all Hermitian and matching the corner
  prediction (6 checks).
* QCA: `N = 1..8`, coins `C(0), C(1/2), C(-1/3), C(2), C(1), C(-1), C(pi)`
  and Hadamard: exact RREF nullities of `U_N - I` and `U_N + I` equal the
  exact sum of symbol kernel dimensions over the roots `r in mu_8` with
  `r^N = 1` (all 64 checks pass; `unitary` and explicit eigenvector replay
  also verified).  Exact patterns: `C(0)`: `nullity(U-I)=2` always,
  `nullity(U+I)=2` iff `N` even; `C(t)` finite `t != 0`: both nullities `0`;
  Hadamard: both nullities `1` (`N` odd) or `2` (`N` even).

Exact cyclotomic/root-of-unity check for QCA gaps: `gcd(P_lambda(z), z^N-1)`
computed over `Q(i, sqrt2)` for `N = 1..12` for coins `C(0), C(1/2), C(1)`
and Hadamard; the gcd degree matches the root-of-unity classification for all
48 checks (e.g. `C(0)` `lambda=+1`: degree 1 for every `N` from `z=1`;
`lambda=-1`: degree 1 iff `N` even; Hadamard: degree 1 (`N` odd) or 2 (`N`
even); `C(1/2), C(1)`: degree 0 always).

**Explicit eigenvector witnesses** (exact entries over `Q(i, sqrt2)`):

* Hadamard coin at `z=1`: `v_+ = (1, sqrt2 - 1)^T`,
  `v_- = (1, -1 - sqrt2)^T` (`H v_+ = v_+`, `H v_- = -v_-`).
* 1D ring `N=3` naive `m=0`: null basis `(1,0,1,0,1,0)^T`,
  `(0,1,0,1,0,1)^T` (constant momentum `z=1`, nullity 2).
* 1D ring `N=4` naive `m=0`: null basis includes `(1,0,0,0,1,0,0,0)^T`,
  `(0,1,0,0,0,1,0,0)^T` (nullity 4: `z=1` and `z=-1`).
* 1D ring `N=4` Wilson `r=1, m=0`: nullity 2 (`z=1` only); at `m=-2`:
  nullity 2 with alternating-sign basis vectors (e.g.
  `(-1,0,1,0,-1,0,1,0)^T`).
* QCA rings: `C(0)` at `N=2,4`: `U_N - I` nullity 2 and `U_N + I` nullity 2;
  Hadamard at `N=3`: both nullities 1; at `N=4`: both nullities 2.  All
  reported nullspace basis vectors are verified exactly as eigenvectors
  (`U_N v = lambda v`).

## 6. Bounded scan summary (exact, finite)

`data/results.json` records exact bounded scans with explicit caps
(`model.bounded_caps`):

* field arithmetic: 5 nonzero exact `FieldNum` samples, inverse/division
  totality, exact signs, `mu_8` distinctness;
* symbolic identities: 4 naive determinant/`H^2` identities, 9 Wilson
  symbolic identity certificates (`d in {1,2,3}`, `r in {1/2, 1, 2}`),
  7 Hermiticity identities;
* naive zero modes: exact lists for `d=1,2,3` (Weyl and Dirac); generic
  massive `m=1/2` zero modes none;
* Wilson bounded scan: `3 dimensions x 6 r-values x 11 m-values = 198`
  parameter points, 0 failures against the exact corner criterion
  `m + 2r|n| = 0`; 9 mass-axis summaries; 3 fixed-mass records;
* coined-walk QCA: 10 `t` values (9 finite rational + antipodal), both
  `lambda = +-1`: 20 gap analyses, 10 unitarity checks, 20 factorizations,
  20 gap-polynomial identity checks, 20 symbolic charpoly checks; 96 exact
  `gcd(P, z^N-1)` checks for `N=1..12`;
* split-step: 5 half-angle values, symbolic charpoly identity, unitarity,
  gap-count checks;
* Hadamard: unitarity, determinant, trace, both gap identities,
  factorizations, 4 kernel computations, 2 exact eigenvectors;
* antiperiodicity/unitarity: 6 coins × (coined + split-step) = 24 checks;
* finite rings: 80 1D Hamiltonian nullity checks, 24 Hamiltonian
  resultant identities, 6 2D Hamiltonian nullity checks, 64 QCA nullity
  checks, 18 QCA resultant identities, plus explicit witnesses.

All totals in `data/results.json["totals"]` are `True` or `0` failures.

## 7. Numerically supported evidence (not certificates)

Separated section `numerically_supported` in `data/results.json`, with
declared tolerance `1e-40` (mpmath, 50 dps) and `1e-10` (numpy, N=16):

* coined walk dispersion identity `cos(omega tau) = cos(theta_c) cos(ka)` and
  unitarity residual on a 16-point momentum grid for `t = 1/2, -1/3, 0, 1`:
  max errors `~2e-51` / `~3e-51` (pass);
* gap decimals `arccos(3/5) = 0.9272952180...`, `arccos(4/5) = 0.6435011087...`
  (50 dps; supporting only);
* 1D ring `N=16` Hamiltonian eigenvalues vs exact symbol values
  `+-sqrt(sin^2 + M^2)` for naive `m=0, 1/2` and Wilson `r=1, m=0`: max
  absolute eigenvalue difference `~1e-15` (pass);
* QCA ring `N=16` unitarity residual `<= 2.3e-16`; min singular values of
  `U_N - I` and `U_N + I`: `~2.8e-17` for `C(0)` and Hadamard (expected zero
  gap), `0.894427... = 2/sqrt5` for `C(1/2)` (expected positive gap) (pass).

These are supporting checks only; they are not used as proofs of any claim.

## 8. Limitations, open risks, source scope, next step

### Limitations and open risks

* **Declared families only.**  Only free (translation-invariant), finite-range
  (radius 1), periodic, Hermitian Hamiltonian symbols in `d <= 3` and 1+1D
  QCA symbols (plus finite rings up to `N=8`, 2D rings `N=2,3`) are analysed.
  Interacting, disordered, open-boundary, non-Hermitian, non-translation-
  invariant, nonlocal or higher-dimensional QCA are out of scope.  No general
  no-go theorem is stated.
* **Obstruction theorem scope.**  O1 is proved under H1–H5 (constant mass
  coefficient); it is false for momentum-dependent mass textures (Wilson
  counterexample).  O2 is proved for arbitrary real mass texture in `d=1`,
  but in `d=2,3` it is verified only for the declared Wilson texture; it is
  not claimed for arbitrary textures in `d >= 2`.
* **QCA doubler convention.**  "Gap closing" is exact for eigenvalues
  `lambda = +-1` (quasienergies `0` and `pi/tau`); the identification of the
  `pi/tau` partner as a "doubler" depends on the Floquet quasienergy origin
  and on the physical continuum identification.  We report both distinct
  momentum and `(momentum, quasienergy)` pair counts and avoid a convention-
  dependent single number.  No general topological index for QCA doubling is
  constructed here.
* **Continuum expansion.**  `omega^2 tau^2 = theta_c^2 + (ka)^2 - (1/3)
  theta_c^2 (ka)^2 + O(6)` is an elementary Taylor expansion, not a uniform
  remainder bound.  Rigorous continuum-limit asymptotics/remainder bounds are
  owned by W4 `sr-continuum-limit` and W5 `qca-dirac`.
* **Arithmetic field.**  `Q(i, sqrt2)` contains `mu_8` but not arbitrary
  cyclotomic fields; finite-ring checks avoid `N`-th roots of unity by using
  permutation shift matrices directly.  For QCA, the exact factorization
  certificates cover rational `t` and the Hadamard coin; all-real-`theta_c`
  no-gap statements are proved analytically, not by cyclotomic factorization
  in a larger field.
* **Source audit.**  Nielsen–Ninomiya and Wilson references below are
  standard bibliographic citations; full-text hypothesis verification and
  theorem-number audit is owned by the Round-10 source-audit lane (W12).
  See `sources/round10_sources.md` (W12) when integrating.
* **Symmetric split-step vs general split-step.**  Only the symmetric family
  `C_h S C_h` with rational half-angle `t_h` is certified symbolically here;
  general two-coin split-step walks `S_- C_2 S_+ C_1` are an immediate
  extension but not covered by the committed certificates; coordinate with W5
  `qca-dirac` on the canonical split-step convention before claiming
  equivalence.

### Coordinates for sibling lanes

* W5 `qca-dirac` / W4 `sr-continuum-limit`: this lane fixes
  `|k> = sum_n exp(-i k a n)|n>`, `S(theta) = diag(e^{i theta}, e^{-i theta})`,
  `C(t) = cos(theta_c) I - i sin(theta_c) sigma_x`, `U_1 = S C`, and the exact
  dispersion `cos(omega tau) = cos(theta_c) cos(ka)`.  The massive Dirac
  expansion near `theta = 0` has `omega^2 tau^2 = theta_c^2 + (ka)^2 + O(4)`.
* W10 `relativistic-objects`: for the massive coined walk
  `cos(omega tau) = cos(theta_c) cos(ka)`, differentiating gives the exact
  group velocity
  `v_g(k) = d omega/dk = (a/tau) cos(theta_c) sin(ka) /
  sqrt(1 - cos^2(theta_c) cos^2(ka))`
  (`omega tau in [0, pi]` branch).  Its magnitude is `<= a/tau = c`, with
  equality iff `|cos theta_c| = 1`; for `|cos theta_c| < 1` it is strictly
  `< c`.  (Elementary exact derivative identity; not a continuum theorem.)
* W11 `lean-qca`: the finite algebraic identities `H^2 = E I`,
  `det H = +-E^{...}`, `det(lambda I - S C) = lambda^2 - c(z+z^{-1})lambda +
  (c^2+s^2)`, and `U(theta+pi) = -U(theta)` are candidates for formal finite
  checks.
* W14/W16 adversarial lanes: recompute the exact counts independently from
  `data/results.json` and try alternative coin/shift phases, alternative
  chiral-basis conventions, and non-constant mass textures.

### Standard references (not independently fetched in this lane)

* H. B. Nielsen and M. Ninomiya, "Absence of neutrinos on a lattice: I. Proof
  by homotopy theory", Nuclear Physics B 185 (1981) 20–40; "II. Intuitive
  topological proof", Nuclear Physics B 193 (1981) 173–194.  (Standard
  no-go statement; exact hypothesis scope to be audited by W12.)
* K. G. Wilson, "Confinement of quarks", Physical Review D 10 (1974)
  2445–2449.  (Wilson term; standard reference for the momentum-dependent
  mass texture that lifts doublers.)
* J. B. Kogut and L. Susskind, "Hamiltonian formulation of Wilson's lattice
  gauge theories", Physical Review D 11 (1975) 395.  (Hamiltonian Wilson term
  context; standard reference.)

### Next step

Coordinate conventions with W5 `qca-dirac` and W4 `sr-continuum-limit`,
extend the exact analysis to 2+1D/3+1D QCA symbols and a declared QCA chiral
index, and have W12 audit the exact Nielsen–Ninomiya hypotheses; then W14/W16
can adversarially replicate the exact counts and test convention changes.
