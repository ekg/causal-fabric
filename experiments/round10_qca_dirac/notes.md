# Round-10 lane W5 `qca-dirac` — Dirac/Weyl-type dynamics from explicit QCA primitives

Owner: `round10-qca-dirac` (`experiments/round10_qca_dirac/`,
`tests/test_round10_qca_dirac.py`).  Labels: **proved** (exact algebra /
exact finite cyclotomic or rational computation with the stated hypotheses),
**numerically supported** (float64 supporting scaling only, never a proof).
No claim here is a physical prediction, a new algorithm, or a full theory.

All exact computations live in `core.py` / `exact.py` and are reproduced by
`python3 -m experiments.round10_qca_dirac.run_all` into `data/results.json`.
Arithmetic fields: exact `Fraction`, Gaussian rational `Q(i)`, cyclotomic
`Q(zeta_N)` for `N in {4,8,16}` (implemented as `Q[x]/(x^d+1)`, `d=N/2`),
Laurent polynomials over `Q(i)`, and truncated multivariate powers series
over `Fraction`.  Floating point occurs only in
`continuum_numeric_check` (labelled numerically supported).

## 0. Model declarations

### 1+1D Dirac QCA (single-particle, 2-component field)

- Lattice: infinite line `Z` or ring `Z_N` (periodic), `N = 8, 16` checked.
- Local space: coin dimension 2; basis `|j,a>` with `j in Z_N`, `a in {0,1}`.
  Total single-particle Hilbert space `C^N (x) C^2` (dimension `2N`).
- One step: coin `C(theta) = cos(theta) I - i sin(theta) sigma_x`, then the
  conditional shift `(D psi)_{j,0} = psi_{j-1,0}`,
  `(D psi)_{j,1} = psi_{j+1,1}`.  So `U = D C`.
- Symbol (with `X = e^{ik}`): `U(k) = diag(e^{-ik}, e^{ik}) C(theta)`.
- Dispersion convention: eigenvalues of `U(k)` are `exp(-i omega(k) tau)`; we
  write `Omega(k) = omega(k) tau`.
- Continuum parameters: lattice spacing `a > 0`, time step `tau > 0`,
  `c = a/tau`, mass `m`, wave number `p`, physical momentum `hbar p`,
  scaling `k = a p`, `theta = m c^2 tau / hbar`, `a = c tau`, `a,tau -> 0`
  with `c,m,p` fixed; macroscopic `x = a j`, `t = tau n`.
- Exact finite-lattice computations use the rational coin
  `c = cos(theta) = 3/5`, `s = sin(theta) = 4/5` in `Q(i) sub Q(zeta_N)`.

### 2+1D Weyl QCA (single-particle, 2-component field)

- Lattice: `Z^2` or torus `Z_N x Z_N` (`N = 4` checked exactly).
- Two shift directions: `U_2(kx,ky) = S_x(kx) S_y(ky)` with
  `S_x(k) = exp(-i k sigma_x) = cos k I - i sin k sigma_x`,
  `S_y(k) = exp(-i k sigma_y) = cos k I - i sin k sigma_y`.
  Each factor is realised exactly as a range-1 local operator
  `S_A = (D_+ + D_-)/2 (x) I + (D_+ - D_-)/2 (x) A` (entries in `Q(i)`,
  stencil `(+-1,0),(0,+-1),(+-1,+-1)` after composition).
- Optional mass factor `C(theta) = exp(-i theta sigma_z)` can be inserted as an
  on-site coin to obtain a 2+1D massive Dirac QCA; the massless Weyl case is the
  exact focus of the verified checks.

### 3+1D Dirac QCA (single-particle, 4-component coin)

- Coin dimension 4, `H_site = C^4`; lattice `Z^3` or torus `N^3` (`N=2` checked).
- Matrices (`tau`, `sigma` Pauli): `beta = tau_z (x) I_2`,
  `alpha_i = tau_x (x) sigma_i`, `i=1,2,3`.  Exact identities
  `alpha_i^2 = beta^2 = I`, `{alpha_i,alpha_j} = 2 delta_ij I`,
  `{alpha_i,beta} = 0`.
- Symbol: `U_3(k) = C(theta) S_1(k_1) S_2(k_2) S_3(k_3)` with
  `C(theta) = cos theta I - i sin theta beta` and
  `S_i(k_i) = cos k_i I - i sin k_i alpha_i`.  Each `S_i` is the exact
  range-1 operator `S_{alpha_i}` along axis `i` above, so `U_3` is a finite
  range-1 local unitary with 4x4 = 16-site stencil coefficients in `Q(i)`.

## 1. 1+1D exact symbol, dispersion, branch and mass gap

**Theorem 1 (exact symbol; proved).** With `c=cos theta`, `s=sin theta`,

```
U(k) = u_0 I - i (u_x sigma_x + u_y sigma_y + u_z sigma_z),
u_0 = c cos k,  (u_x,u_y,u_z) = (s cos k, s sin k, c sin k),
u_0^2 + u_x^2 + u_y^2 + u_z^2 = 1,  det U(k) = 1,  tr U(k) = 2 c cos k.
```

Verified symbolically in the Laurent ring `Q(i)[X,X^{-1}]`
(`symbol_1d_laurent`: unitary, det 1, exact decomposition, trace, norm), plus
`c^2+s^2=1`.  `U(k)` is unitary; its coefficient functions are `u_0, u_x`
even in `k` and `u_y, u_z` odd, which gives the exact parity identity
`sigma_x U(k) sigma_x = U(-k)` (section 8).  Note `U(k)^dag` is not `U(-k)`
entrywise: adjoint conjugation flips the sign of `i` (equivalently
`s -> -s`), not the sign of `k`.

**Corollary 1 (dispersion; proved).** Let `Omega(k)` be defined by
`cos Omega = c cos k` with principal branch `Omega in (0, pi)` and
`sin Omega >= 0`.  For `0 < theta < pi/2` and `k in [-pi,pi]`,
`Omega(k) in [theta, pi - theta] subset (0,pi)`, so `Omega` is smooth and the
principal matrix log exists globally:

```
eigenvalues(U(k)) = exp(-i Omega(k)), exp(+i Omega(k)),
sin^2 Omega = sin^2 theta + cos^2 theta sin^2 k,
Omega^2 = F(theta^2, k^2)   (exact rational power series, see below).
```

Mass gap at `k = 0`: `2 theta / tau = 2 arccos(cos theta)/tau`; in the declared
continuum scaling this is `2 m c^2 + O(tau^2)`.  Group velocity
`dOmega/dk = c sin k / sin Omega` satisfies
`|dOmega/dk|^2 = c^2 (1 - t)/(1 - c^2 t)` with `t = cos^2 k`, hence
`|dOmega/dk| <= cos theta` and physical speed
`|v_g| = (a/tau)|dOmega/dk| <= (a/tau) cos theta < c = a/tau`: the walk is
strictly subluminal site-by-site; in the scaling limit
`v_g -> c^2 hbar p / E`, the relativistic group velocity.

**Theorem 2 (exact rational series; proved).**
`F(y,z) = Omega^2` as a power series in `y = theta^2`, `z = k^2` satisfies
`cos(sqrt(F)) = cos(theta) cos(k)`; coefficients are computed exactly by a
rational fixed-point iteration and the residual is identically zero to
degree `D = 8` in `(y,z)` (`data/results.json::dispersion_1d`).  The first
terms are

```
Omega^2 = y + z - (1/3) y z - (1/45) y z^2 - (1/45) y^2 z
          - (2/945)(y z^3 + y^3 z) + (4/945) y^2 z^2 + O(deg 5 in y,z).
```

Let `h(x) = sqrt(x)/sin(sqrt(x)) = 1 + x/6 + 7 x^2/360 + ...` (rational
series).  Then `g(y,z) = h(F(y,z)) = Omega/sin Omega` satisfies
`g^2 (1 - cos^2 theta cos^2 k) = F` (verified exactly) and the effective
Hamiltonian

```
U(k) = exp(-i tau H_eff(k) / hbar)
  => H_eff(k) = (i hbar/tau) log U(k)
              = (hbar/tau) (Omega/sin Omega)
                 (sin theta cos k sigma_x + sin theta sin k sigma_y
                  + cos theta sin k sigma_z)
  = (hbar/tau) [ theta alpha_x(y,z) sigma_x
               + theta k alpha_y(y,z) sigma_y
               + k alpha_z(y,z) sigma_z ],
```

with exact rational series `alpha_i(y,z)` (`alpha_i(0,0) = 1`), satisfying
`alpha_x = 1 - z/3 - z^2/45 - ...`, `alpha_z = 1 - y/3 - y^2/45 - ...`,
`alpha_y = 1 - (2/45) y z - ...`.  This is an exact matrix-log identity, not
a truncation: `H_eff` is Hermitian for real `k`, `theta`.

## 2. Continuum derivation of the 1+1D Dirac equation

**Lemma (Taylor remainders; proved).** For `|x| <= 1` (alternating Taylor
series): `|sin x - x| <= |x|^3/6`, `|sin x / x - 1| <= x^2/6`,
`|cos x - 1| <= x^2/2`.

**Theorem 3 (continuum Dirac limit with exact remainder bound; proved).**
Assume `theta = m c^2 tau/hbar`, `k = a p`, `a = c tau`, `m>0`, and
`R^2 := theta^2 + k^2 <= 1`.  Let `Omega = arccos(cos theta cos k)`,
`E = sqrt(m^2 c^4 + hbar^2 c^2 p^2)`.  Then

```
|| H_eff(k) - (m c^2 sigma_x + hbar c p sigma_z) ||_op
   <= (5/4) m c^2 a |p| + 2 tau^2 E^3 / hbar^2 .
```

Proof steps (all constants explicit): `1 - cos Omega = 1 - cos theta cos k
<= (theta^2+k^2)/2 <= 1/2`, so `Omega <= pi/3 < 1`; then
`1 - cos Omega >= (3/8) Omega^2` on `[0,1]` (since `1 - cos x - (3/8)x^2 =
x^2(1/8 - x^2/24) + (1 - cos x - x^2/2 + x^4/24) >= x^2/12` for `x <= 1`)
gives `Omega^2 <= (4/3) R^2`.  (Repair: an earlier proof text used the constant
`11/24`, which fails at `Omega = pi/3` -- `1/2 - 11*pi^2/216 < 0`; the repaired
constant `3/8` changes no theorem statement.  Independent float grid support is
in `sr-adv` `ADV-17`/`ADV-18`.)
Using `0 <= g - 1 = (Omega - sin Omega)/sin Omega <= Omega^2/5`,
`|sin theta/theta - 1| <= theta^2/6`, `|cos k - 1| <= k^2/2` and
`sin x/x <= 1 - x^2/7` on `[0,1]`, one obtains `g - 1 <= (4/15) R^2` and
`|alpha_x - 1| <= (4/15 + 1/6) R^2 + k^2/2 <= (23/30) R^2 <= R^2`,
`|alpha_z - 1| <= (23/30) R^2 <= R^2`, and
`|alpha_y| <= (1 + 4R^2/15)(1 - R^2/7 + R^4/196) <= 5/4` for `R <= 1`.  For `c = (c_x,c_y,c_z)` real, `||c.sigma||_2 = sqrt(sum c_i^2)
<= sum |c_i|`, so
`||H_eff - H_Dirac|| <= (hbar/tau)(|theta|R^2 + (5/4)|theta k| + |k|R^2)
<= (hbar/tau)((5/4)|theta k| + 2 R^3)`.  Substituting
`R = tau E/hbar`, `theta k = m c^2 a p tau/hbar` gives the bound.  Both terms
vanish as `a,tau -> 0` (leading `O(a)`, next `O(a^2)`).  Hypotheses:
fixed `c,m,p`, `a = c tau`, `tau E/hbar <= 1` (a co-final scaling regime).

**Corollary 2 (Dirac equation; proved).** Write the lattice amplitudes as a
continuum spinor field `psi(x) = a^{-1/2} (psi_j) at x = a j` with the
basis identification `alpha = sigma_z`, `beta = sigma_x` (so
`alpha^2 = beta^2 = I`, `{alpha,beta} = 0`).  In the `beta` eigenbasis
`|+> = (|0>+|1>)/sqrt(2)` (mass `+m`), `|-> = (|0>-|1>)/sqrt(2)`
(mass `-m`), the standard representation is obtained by a Hadamard rotation:
`H (c p sigma_z + m c^2 sigma_x) H^dag = c p sigma_x + m c^2 sigma_z`.
Then `U(k) = exp(-i tau H_eff(k)/hbar)` with
`H_eff -> -i hbar c alpha d_x + m c^2 beta` in momentum space, i.e.

```
i hbar d_t psi = ( -i hbar c alpha d_x + m c^2 beta ) psi + O(a)
```

with the explicit operator-norm remainder of Theorem 3.  Unitarity:
`U(k)^dag U(k) = I` exact; Hermiticity: `H_eff = (hbar/tau)(Omega/sin Omega)
u.sigma` with real `u_i` and `u_0` (Theorem 1) is Hermitian; branch:
principal `Omega in (0,pi)`; mass gap: `2 theta/tau -> 2 m c^2`.

**Theorem 4 (exact continuum series and corrections; proved).** Setting units
`hbar = c = 1` (`a = tau`, `theta = m tau`, `k = tau p`), the exact series of
Theorem 2 substituted into `H_eff` gives (all coefficients rational):

```
H_eff = m sigma_x + p sigma_z
        + tau * m p sigma_y
        - (tau^2/3) * (m p^2 sigma_x + m^2 p sigma_z)
        - (tau^4/45) * (m p^4 sigma_x + m^4 p sigma_z)
        - (2 tau^4/45) * (m^3 p^2 sigma_x + m^2 p^3 sigma_z)
        + O(tau^6)
```

(exact structure: `sigma_x,sigma_z` coefficients are series in `y,z`, so they
carry only even powers of `tau`; `sigma_y` carries powers `tau^(4j+1)`, i.e.
`tau^1, tau^5, ...`; in particular there is no `tau^3` term.  The `tau^4`
coefficients above are exact; the next `sigma_y` correction is
`-(2/45) tau^5 m^3 p^3 sigma_y`.)  Consequences:
(i) the leading lattice artifact is the `O(a)` parity-even chiral
mass-momentum coupling `m c^2 a p sigma_y`;
(ii) `sigma_x,sigma_z` corrections start at `O(a^2)`;
(iii) **parity symmetry** is exact: `sigma_x U(k) sigma_x = U(-k)` (checked
symbolically), and the two bands are exactly paired `e^{+-i Omega}`;
(iv) **no exact relativistic dispersion at finite lattice spacing**:
`Omega = arccos(cos theta cos k)` is not `sqrt(theta^2+k^2)` (e.g.
`Omega^2 = y+z-(1/3)yz+...` has a nonzero `y z` term), so exact Lorentz
invariance is only recovered in the scaling limit, never at finite `a`.

## 3. Exact finite-lattice verification

All finite checks use exact arithmetic in `Q(zeta_N)` and the evolution
operators are applied sparsely; there are no floating-point tolerances.

| system | field | exact checks | result |
|---|---|---|---|
| 1D ring `N=8`, `t=1..4`, 8 momenta, 2 comps | `Q(zeta_8)` | 1024 state amplitudes + 136 unitarity pairs | 0 failures |
| 1D ring `N=16`, `t=1..4`, 16 momenta, 2 comps | `Q(zeta_16)` | 4096 state amplitudes + 528 unitarity pairs | 0 failures |
| 2D Weyl torus `N=4` (`4^2=16` momenta), `t=1..3` | `Q(i)` | 3072 state amplitudes + unitarity | 0 failures |
| 3D Dirac torus `N=2` (`2^3=8` momenta), `t=1..2` | `Q(i)` | 2048 state amplitudes + 528 unitarity pairs | 0 failures |

The Fourier check is an exact operator identity on the spanning set
`{v_m (x) e_a}`: `U_N^t (v_m (x) e_a) = v_m (x) (U(k_m)^t e_a)` over all
momenta `m`, components and `t`, where `v_m` has entries `zeta_N^{m j}`.
Additionally the exact quadratic relation
`U(k_m)^2 - tr U(k_m) U(k_m) + I = 0` holds for all `m` in the 1D rings.
Numerical T-scaling (`continuum_numeric_check`, **numerically supported**):
in units `hbar=c=1`, `m=p=1`, the dimensionless quantity
`(tau/hbar)||H_eff - H_Dirac|| = theta k + O(a^3) = a^2 + O(a^3)` (at
`a=0.001` it is `1.0000001e-6`, ratio to the exact dimensionless bound
`0.796 < 1`); the physical operator norm `||H_eff - H_Dirac|| = O(a)` has
`||Delta H||/a -> 1`, matching the `(5/4) m c^2 a |p|` term of Theorem 3;
and `Omega/tau - E = O(tau^2)` (`err/tau^2 ~ 0.118`).  These numbers are
supporting evidence only; the proof is Theorem 3.

## 4. 2+1D Weyl QCA, continuum limit and exact doubling obstruction

**Theorem 5 (2+1D Weyl symbol; proved).** `U_2 = S_x S_y` has symbol

```
U_2(k) = cos kx cos ky I - i (sin kx cos ky sigma_x
        + cos kx sin ky sigma_y + sin kx sin ky sigma_z),
u_0^2 + |u|^2 = 1,  det U_2 = 1,
```

verified exactly in `Q(i)[X^{+-1},Y^{+-1}]`.  Exact log/continuum series
(`series_2d_weyl`): with `kx = a p_x = tau p_x`, `ky = tau p_y` (units
`hbar=c=1`),

```
H_eff = p_x sigma_x + p_y sigma_y + tau p_x p_y sigma_z
        - (tau^2/3)(p_x p_y^2 sigma_x + ... ) + O(tau^4),
```

i.e. leading continuum Hamiltonian `c p_x sigma_x + c p_y sigma_y` (2+1D
Weyl) plus an `O(a)` **anisotropic** correction `tau p_x p_y sigma_z`
(direction-dependent, `max |p_x p_y| = |p|^2/2`).  No mass gap (massless).

**Exact doubling obstruction (proved).** On the `N=4` torus the momenta
`(m_x,m_y)` give `X = i^{m_x}`, `Y = i^{m_y}`; the four points
`(0,0),(pi,0),(0,pi),(pi,pi)` (indices `(0,0),(2,0),(0,2),(2,2)`) are exact
gapless points `U_2 = +I, -I, -I, +I` (checked in `Q(i)`).  More generally
`sin Omega = 0` iff `|cos kx cos ky| = 1`, so the gapless set is exactly the
four Brillouin-zone corners: **4 Weyl nodes (fermion doubling)**.  Exact
velocity orientation: the linear map around each node is the Jacobian of
`(u_x,u_y)`, with determinant
`det J = (cos kx cos ky)^2 - (sin kx sin ky)^2 = 1` at every corner (all four
have the same orientation; `U_2` is `+I` or `-I` there and the effective
Hamiltonian is the branch-dependent logarithm).  Caveat: the naive
Nielsen–Ninomiya counting hypotheses (a globally smooth periodic finite-range
Hermitian Hamiltonian) fail for the quasi-energy logarithm, which has branch
cuts at `U = +-I`; this is reported as an exact lattice obstruction/witness,
not as a no-go proof (lane W6 owns the full doubling audit).

## 5. 3+1D Dirac QCA

**Theorem 6 (3+1D symbol and leading continuum; proved).** `U_3 =
C(theta) S_1 S_2 S_3` has each factor an exact range-1 local unitary with
coefficients in `Q(i)`.  At the rational coin `c=3/5, s=4/5`, `U_3` is exactly
unitary in `Q(i)[X^{+-1},Y^{+-1},Z^{+-1}]` (4x4 Laurent check), and on the
`N=2` torus the exact Fourier identity holds for 8 momenta x 4 comps x 2
powers (2048 exact checks, 0 failures; 528 unitarity pairs).  Exact log
series in `(theta,k_1,k_2,k_3)` (`series_3d_dirac`, degree <= 4):

```
log U_3 = -i (theta beta + k_1 alpha_1 + k_2 alpha_2 + k_3 alpha_3)
          - i [ theta sum_i k_i (tau_y (x) sigma_i)
                + sum_{i<j} eps_{ijk} k_i k_j (I (x) sigma_k) ] + O(4),
```

(second line = exact degree-2 BCH commutators
`-(1/2)[log C, log S_i]`, `-(1/2)[log S_i,log S_j]`).  Hence with
`theta = m c^2 tau/hbar`, `k_i = a p_i`:

```
H_eff = (hbar/tau) i log U_3
      = m c^2 beta + c p_1 alpha_1 + c p_2 alpha_2 + c p_3 alpha_3 + O(a),
```

the 3+1D massive Dirac Hamiltonian `H = c alpha.p + m c^2 beta` with the
explicit `beta,alpha_i` above.  Corrections start at `O(a)` (the degree-2 BCH
terms) and are exact rational matrices in `results.json`; the 3+1D
representation has eigenvalues `e^{-+i theta}` with multiplicity 2 at
`k = 0` (mass gap `2 theta/tau -> 2 m c^2`).

**Dimension obstruction (proved elementary).** A 3+1D Dirac Hamiltonian
requires `beta` and three `alpha_i` pairwise anticommuting Hermitian
unitaries.  Over `C^2` at most 3 mutually anticommuting Pauli matrices exist,
so coin dimension `>= 4` is necessary; our construction attains 4.  A
2-component 2+1D Dirac QCA is possible (`alpha_x=sigma_x, alpha_y=sigma_y,
beta=sigma_z`), with the doubling noted above.

## 6. MPO / bond dimension

- **Shift-channel MPO (proved).** Decomposing the 1D symbol by translation
  distance: `U = T^{+1} (x) M_+ + T^{-1} (x) M_-` with
  `M_+ = [[0,0],[-i s, c]]`, `M_- = [[c,-i s],[0,0]]`.  The exact rank of the
  shift-coefficient tensor `(M_-,M_+)` and of its dual flattening is 2 over
  `Q(i)`.  Hence the minimal number of virtual shift channels (the natural
  translation-invariant MPO bond dimension of the one-step operator) is
  exactly **2**, attained by the explicit `(x)`-sum; bond dimension 1 would
  force the step to be an on-site product operator, excluded by the nonzero
  off-site shift entries.
- **Finite-ring operator flattening ranks (proved).** Viewing the `2N x 2N`
  one-step unitary on the `N=4,8` rings as an operator on `(2N)`-dimensional
  qubit-register space with declared ordering (site bits MSB..LSB, then coin
  bit LSB), the exact minimal contiguous MPO bond dimensions (flattening
  ranks over `Q(i)`) are: `N=4` (3 qubits): cuts `[2,2]`; `N=8` (4 qubits):
  cuts `[2,3,2]`.  The cut-rank depends on the declared bit ordering; the
  ordering-independent shift-channel bond dimension is 2.

## 7. Clifford / GF(2) special case and non-Cliffordness

**Theorem 7 (proved).** The local coin
`C(theta) = cos theta I - i sin theta sigma_x = exp(-i theta sigma_x)`
satisfies the exact identity
`C(theta) sigma_z C(theta)^dag = cos(2 theta) sigma_z - sin(2 theta) sigma_y`
(verified in `Q(i)` and `Q(zeta_8)`), so `C(theta)` is a Clifford single-qubit
gate iff `cos(2 theta) in {0, +-1}`, i.e. `theta in (pi/4) Z`.
- Generic rational coin `c=3/5, s=4/5`: `cos 2theta = -7/25`,
  `sin 2theta = 24/25`; on the `N=4` ring the conjugation of the coin-bit
  Pauli `Z_c` by `U` is **not** a Pauli string (16 nonzero entries, exact
  witness in `results.json`), so `U` is non-Clifford.
- `theta = pi/4` (`c=s=1/sqrt(2) in Q(zeta_8)`, `sqrt(2) = zeta_8 - zeta_8^3`):
  on the `N=4` ring in the declared 3-qubit factorization (2 site bits +
  coin bit), all 9 single-qubit Pauli generators map to Pauli strings up to
  `+-1,+-i`; the induced GF(2) map on Pauli labels is linear and preserves the
  symplectic form (`symplectic_preserved = true`).  So the `theta=pi/4` ring
  step is a Clifford QCA with a GF(2) symplectic representation.
- **Obstruction for the ring bit-encoding (proved).** The conditional shift
  is an affine permutation of the bits on `N=4` (exact GF(2) affine check) but
  **not affine on `N=8`** (witness inputs `x=3,5,6`: the binary carry
  `j_1 j_0` is quadratic), so the "ring-as-qubit-register" Clifford reading
  does not extend to `N=8`; the intrinsic Clifford criterion is the local coin
  criterion above.
- Degenerate rational Clifford coins: `c in {0,+-1}` (`theta=0,pi/2,pi`),
  for which `cos theta = 0` (flat bands, `Omega = pi/2`) or `|cos theta|=1`
  (no dispersion).

## 8. Parity / chirality / anisotropy summary

- 1D parity exact: `sigma_x U(k) sigma_x = U(-k)` (Laurent symbolic check).
- 2D parity exact: `sigma_z U_2(kx,ky) sigma_z = U_2(-kx,-ky)` (at the
  symbol level); the leading `O(a)` correction `tau p_x p_y sigma_z` is even
  under simultaneous `(p_x,p_y) -> (-p_x,-p_y)` and breaks continuous
  rotation invariance (anisotropy).
- Exact spectral pairing `e^{-i Omega}, e^{+i Omega}` (traceless effective
  Hamiltonian) at every momentum; no chiral dispersion drift.
- 1D leading chiral correction is `O(a)` `m c^2 a p sigma_y`.

## 9. Limitations, negative results, next step

- Everything here is a single-particle (2-component / 4-component field)
  QCA / quantum walk; no many-body fermionic Fock-space or interacting claim
  is made.  "MPO bond dimension" is reported in its two declared senses
  (shift-channel rank and ring qubit-ordering flattening ranks).
- The 3+1D torus exact check uses `N=2` (momenta `0,pi` only, where
  `S_i = +-I`); the full Laurent unitarity check in `k_1,k_2,k_3` compensates,
  and an `N=4` exact check is available in code but omitted from `run_all`
  for runtime (it takes ~1 minute with the current dense field arithmetic).
- The 2+1D `O(a)` anisotropy and the 1D `O(a)` chiral coupling are lattice
  artifacts; reducing them to `O(a^2)` requires a symmetrized/split-step
  scheme, which is not constructed here (open).
- The doubling discussion is an exact node/chirality computation for our
  construction, not a Nielsen–Ninomiya theorem; the branch-cut caveat is
  recorded.  Full lattice-doubling audit belongs to lane W6.
- `theta = pi/4` Clifford check is on the `N=4` ring factorization only;
  `N=8` failure is an exact obstruction for that reading of "qubit chain".
- Next step: a split-step/symmetrized 1D and 2+1D QCA cancelling the `O(a)`
  terms, with exact rational series; and a 2+1D parity-anomaly / doubler-mass
  sign audit linking to lane W6 (`qca-doubling`).
