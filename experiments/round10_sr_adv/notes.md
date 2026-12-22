# Round-10 lane `sr-adv` — independent adversarial replication of SR / continuum / Dirac results

Owner: `round10-sr-adv` (`experiments/round10_sr_adv/`, `tests/test_round10_sr_adv.py`).
Round 10, wave 2.  Status labels: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.

This lane is an independent, fresh-code replication and adversarial audit of the
central Round-10 special-relativity / continuum-recovery / Dirac-derivation
claims.  It imports **no** wave-1 lane module; only the Python standard library
and lane-local modules are imported.  Wave-1 `data/results.json` files are read
as **data only** for field-by-field comparison (their SHA-256 hashes are
recorded in `data/results.json["target_results_sha256"]`).

Reproduce from the repo root:

```
python3 -m experiments.round10_sr_adv.run_all
python3 -m pytest -q tests/test_round10_sr_adv.py
```

## 1. Declared conventions of the independent implementation

- **Arithmetic fields:** exact rational `Q` (`fractions.Fraction`), Gaussian
  rational `Q(i)`, quadratic rational `Q(sqrt2)`, cyclotomic `Q(zeta_N)` for
  `N in {4,8,16}` (implemented as `Q[x]/(x^{N/2}+1)`), sparse Laurent
  polynomials over these fields, truncated multivariate rational power series,
  and rational interval arithmetic.  The only floating-point computation is the
  explicitly separated, labelled `numerically_supported` scan of
  `qca-dirac` Theorem 3 (`1315` points, tolerance `1e-12`); it is supporting
  evidence only and never a proof.
- **Independent encoding:** lattice sites in `lightcone.py` are ordered with
  site 0 as the **most significant** basis bit, opposite to the wave-1
  `qca-nosignal` LSB convention.  All support, commutator and no-signaling
  certificates are recomputed in this independent encoding.
- **1+1D single-coin Dirac QCA** (`walk1d.py`): `C(theta)=cos(theta) I - i
  sin(theta) sigma_x`, `U(k)=diag(z^{-1},z) C`, `z=e^{ik}`, eigenvalues
  `exp(-i Omega), exp(+i Omega)` with `cos Omega = cos(theta) cos k`; rational
  coin `cos theta=3/5, sin theta=4/5`; continuum `theta=m c^2 tau/hbar`,
  `k=a p`, `a=c tau`, units `hbar=c=1` in series.
- **1+1D split-step QCA** (`splitstep.py`): `U(k)=S_2 C S_1 C`,
  `S_1=diag(z,1)`, `S_2=diag(1,z^{-1})`, `C=[[nu,-mu],[mu,nu]]`,
  `mu=4/5, nu=3/5`, dispersion `cos y = nu^2 cos x - mu^2`,
  `sin^2(y/2)=mu^2+nu^2 sin^2(x/2)`, principal branch `y in (0,pi)`.
- **Boosts** (`boosts.py`): `u=ct+x, v=ct-x`, `q=uv=c^2t^2-x^2`,
  `B_lambda(u,v)=(lambda u, v/lambda)` for rational `lambda>0`,
  `beta=(lambda^2-1)/(lambda^2+1)`; alternative sign/unit conventions and the
  Cayley parameter `s=(lambda-1)/(lambda+1)=tanh(eta/2)` are tested.
- **Doubling** (`doubling.py`): naive 2-component finite-difference Dirac/Weyl
  symbols in `d=1,2,3`, 4-component 3+1D chiral Dirac, Wilson mass
  `M(theta)=m+r sum_j (1-cos theta_j)`, and the wave-1 1+1D QCA families
  (coined, Hadamard, symmetric split-step).

## 2. Summary of verdicts

| claim group | verdict | key evidence |
|---|---|---|
| finite propagation / light-cone support / causal order / spacelike no-signaling / superluminal witness | **independently reproduced** | `4827` exact `Q(i)` checks, `0` failures; exact nonlocal-CNOT witness probability `16/25 -> 9/25`, delta `-7/25` |
| rational null-coordinate boosts, cone/order preservation, integer-lattice Lorentz obstruction, modular and Galilean contrasts | **independently reproduced** | `86863` exact checks; all target tables/counts match; new checkerboard `(t,x)` integer lattice obstruction also verified |
| split-step dispersion series, Cauchy/scaling remainder bounds, Poincare residuals | **independently reproduced** (conclusion), **refuted** (one proof-text step) | all series coefficients match; independent sharper `C6`; target Sec 7.2 addition step is algebraically wrong but conclusion is proved independently |
| `qca-dirac` symbol, dispersion, `H_eff` series, finite-ring Fourier identity, MPO ranks, 3D algebra | **independently reproduced** (bound proof **qualified**) | exact series/ring counts `136/1024/528/4096` match; MPO ranks `[2,2]`, `[2,3,2]`; Theorem 3 intermediate constant `11/24` is false on `[0,pi/3]` (repaired) |
| 2+1D Weyl / 3+1D Dirac algebra, doubling counts | **independently reproduced** | Weyl Laurent unitarity, 4 gapless corners, degree-2 exact log; 4x4 Clifford/BCH commutators; naive/Wilson/Hadamard/coined/split-step counts match |
| velocity-addition / group-velocity / nonlinear finite-`k` obstructions / scaling corrections | **independently reproduced** except one target coefficient | all series through degree 10, boost residual `3/32`, two-boost residual `-23884/253265`, `A=3/4, B=-43/128, 3B+A^3=-75/128` match; target `velocity_series[12]` is inconsistent with its own closed form (**refuted**, see Sec. 6) |
| 3+1D `N=2` torus Fourier count and `2+1D` Weyl series degrees `>=4` | **not independently replicated** | outside declared scope of this run; residual risk (Sec. 8) |

Cross-check totals: `83` field-by-field comparisons, `79` match, `4` mismatches,
all four disclosed below.  Total independent checks `99040`, failures `[]`.

## 3. Area 1 — exact light cones, causal order, no-signaling

Fresh circuit engine over `Q(i)` with named 1q/2q gates (`I,X,Y,Z,S,RHAD,
BSPLIT,SWAP,CNOT,CZ`), all verified unitary; operator propagation in the Pauli
basis; 8 declared circuits on ring/open blocks (`N<=5`, depth `<=2`, radius `1`
and one radius-`2` gate).

- `280` forward/pullback support checks on single-site/2-site Pauli operators at
  partial and final depths: all supports contained in the exact cone
  `C_r(A,t)`; `12` tightness witnesses reach distance `r*t`.
- Causal order on 5 declared `(lattice,N,r,T)` configurations: cone/distance
  and causal-path equivalence exhaustive over all point pairs; partial-order
  axioms and transitivity checked (`4286` pair checks; composable-pair counts
  `500, 728, 290, 392, 282` match wave-1 `qca-nosignal` exactly).
- Spacelike commutativity: `[phi_t(O_x),O_y]=0` exactly for every tested
  spacelike pair; timelike commutator nonzero witness found.
- Operational no-signaling: exact `Q(i)` density matrices on 2 and 3 qubits,
  exact CPTP channels (identity, `X,Z,S,RHAD`, rational mixture
  `(9/25)I+(16/25)X`, amplitude damping `gamma=16/25`, reset), exact partial
  traces and four POVM effects; `rho_A` and all `A`-POVM probabilities invariant
  under every channel on `B`; `rho_B` changes for unitary `X` (non-trivial
  witness).
- Superluminal witness: nonlocal `CNOT(3->0)` on ring `Z_5` with declared
  radius `1` gives `P(bit0=1)=16/25` without `X_3` and `9/25` with `X_3`, exact
  delta `-7/25` (matches wave-1).  Local nearest-neighbour layer
  `[SWAP(0,1), SWAP(3,4)]` gives exact invariance (`9/25` before/after `X_3`)
  while a timelike operation at site 1 changes the probability to `16/25`.

## 4. Area 2 — rational boosts, lattice obstruction, conventions

Exact replication of the wave-1 declared grids and tables (all matched):

- cone equivalence `338` cone + `182` future + `182` past; null/tx roundtrip
  `338` roundtrip + `338` form;
- 8 rational `lambda` values, 49 null points: `64` matrix group-law, `3136`
  point group-law, `16` identity, `16` inverse, `392` form, `392` cone, `392`
  sign checks; `(ct,x)` scan `2704` each;
- Cayley rows (`s=k/5`, `k=-4..4`) and exact rapidity brackets
  (`eta=1,n=6` width `1/4410`, lambda `95897/35280`; `eta=1/2`; `eta=-1`;
  `eta=0` exact) match;
- diagonal integer-lattice obstruction: over `46` coprime `(p,q)` pairs only
  `lambda=+-1` map `Z^2` into `Z^2`; integral form-preserving matrices in
  `[-2,2]^4`: `625` tuples, exactly `{I,-I,S,-S}`, `16` closure checks;
- rational refinement fields for `lambda in {2/3,3/2,2,1/2}` match target
  (image, intersection, sum, indices `pq`);
- modular diagonal unit boosts: `34` bijections, `2234` `uv`-invariance,
  `10252` group-law checks; all `58518` modular `2x2` matrices for
  `N in {3,4,5,6,7,8,9,11,13}` counted; the composite `N=6` extra example
  `[[2,3],[3,2]]` is reproduced with `det` unit and `36` point checks;
- Galilean contrast `147+147+147` checks and witnesses
  `(1,0)->(3/4,1/4)` (`uv:0->3/16`, future-timelike) and
  `(0,1)->(-1/4,5/4)` (`uv:0->-5/16`, spacelike) match;
- `1/c` series tables for `gamma`, `lambda`, and the two Galilean-deviation
  coefficients match the target exactly for all `s^0..s^6`.

**New exact result (extension of target's open lattice convention).**  Target
`sr-discrete-boost` noted that the integer `(t,x)` lattice at `c=1` (the null
lattice `L={u==v mod 2}`) was not analysed.  Scanning all `46` coprime
`lambda=p/q` on the box `[-4,4]^2` intersected with `L`, including the basis
vectors `(1,1),(2,0),(0,2)`, only `lambda=+-1` preserve `L`; indeed
`B_lambda(1,1)=(lambda,1/lambda) in L` forces `lambda,1/lambda` integers of
equal parity.  Hence the rational-boost obstruction holds for both the null
`Z^2` and the checkerboard integer `(t,x)` lattice.

## 5. Area 3 — split-step dispersion, Taylor series and remainder bounds

Independent derivations and exact field-by-field matches:

- **Symbol:** `U=S_2 C S_1 C`, `tr U = (9/25)(z+z^{-1}) - 32/25`, `det U=1`,
  exact Laurent unitarity and closed form; all `24` rational-cos points on the
  `m in {1,2,3,4,6,12}` cyclotomic grid match target `cos y` and trace
  (target's 4 irrational `m=12` points are not re-evaluated; declared gap).
- **Fixed-`mu` series:** independent recurrence for `delta=y-y0` from
  `cos(y0+delta)=nu^2 cos x - mu^2` with rational `cos y0=-7/25`,
  `sin y0=24/25` gives `r2=3/16, r4=-43/4096, r6=8221/7864320, ...` through
  `x^12` and exact `y^2` coefficients `(a_n + b_n y0)`; all six values match.
- **Bivariate series `Q[[x,mu]]`:** exact `G(F)=4F+(4/3)F^2+...` through total
  degree `8`; all 11 coefficients match and the pure-`x` part is exactly `x^2`.
- **Cauchy remainder bound:** exact rational checks verify
  `sinh(1/2) < 21/40`, `F_disk <= 29569/40000 < 3/4`, `arcsin(7/8) < 107/100`
  (positive-coefficient series tail), `M_G=11449/2500`,
  `2M_G=11449/1250 <= 10`; independent Cauchy geometric-sum estimate gives the
  sharper `(4/3)M_G=11449/1875`.  Seven rational grid points
  `x in {1/16,...,1/2}` are checked with rigorous rational interval arithmetic
  (arcsin `50` terms, `G` `60` terms) for both the `x^4` and `x^6` bounds with
  both constants: `28/28` pass.
- **Scaling bound:** exact symbolic polynomial coefficient bound reproduces
  target `C_polynomial=10338817/1769472` exactly; independent Lipschitz bound
  on `G` gives `C_sin=2/15` (target `32/135`) and total
  `C6_independent=760662533/8847360 <= C6_target=761580037/8847360`;
  `75` rational grid points in `|beta|<=1, |p|<=2, a in {1/8,1/16,1/32}` pass
  the rigorous interval bound `C6_target a^6`.
- **Poincare residuals:** independent series match target boost residual
  leading `(24/25) - (9/25)y0` and x^3/x^5/x^7 coefficients, and commutator
  residual coefficients; slopes `y'(0)=0`, `y'(pi/2)^2=9/41`.
- **Conventions/gauge/branch alternatives:** global phase `i` shifts trace by
  `2i cos y` leaving dispersion unchanged; `k`-dependent diagonal gauge
  conjugation preserves trace/det; unequal coins `(4/5,3/5)` vs `(5/13,12/13)`
  change the trace Laurent polynomial (so the equal-angle coefficients are
  coin-specific); principal branch `y in (0,pi)`; alternative coin axis
  `sigma_z` gives exactly diagonal chiral bands `e^{-i(theta+k)},e^{i(theta+k)}`
  and is gapless at `k=-theta` (no massive Dirac gap).
- **Cross-lane reconciliation (new):** the wave-1 lanes use different 1+1D
  symbols (two-coin split-step vs single-coin).  Verified exactly:
  `U_split(w^2)` and `U_real_coin(w)^2` have equal trace and determinant
  (isospectral; trace `(9/25)(w^2+w^{-2})-32/25`), and
  `V C_x V^dag = C_y` for `V=diag(1,i)` maps the complex-symmetric
  `qca-dirac` coin to the real rotation `relativistic-objects` coin.  The lanes
  did not state this dictionary; coefficient arrays differ by the rescaling
  `y=2Omega`, `x=2k`.

## 6. Discrepancies and refuted items (preserved)

1. **`qca-dirac` Theorem 3 intermediate constant (proof-text error).**
   Target notes claim `1-cos Omega >= (11/24) Omega^2` on `[0,pi/3]`.  This is
   false near `pi/3`: exact interval evaluation gives
   `1/2 - 11*pi^2/216 < 0` (about `-0.002619`).  The actual range under
   `theta^2+k^2<=1` is `Omega<=1`; on `[0,1]` the repaired constant `3/8` holds
   (`1-cos Omega - (3/8)Omega^2 = Omega^2(1/8 - Omega^2/24) + R >= Omega^2/12`).
   The final operator-norm bound is `numerically supported` on a 1315-point
   grid (maximum `||H_eff-H_Dirac||/bound = 0.7654`, zero violations) but is
   not formally re-certified here because of the proof gap.  The other
   intermediate α-bounds hold with margin on the same grid
   (`max |alpha_x-1|/R^2 = 0.356`, `max |alpha_z-1|/R^2 = 0.357`,
   `max |alpha_y|/(5/4) = 0.800`).
2. **`sr-continuum-limit` Sec 7.2 linear-symmetry proof (proof-text error).**
   Target says adding the `x=+pi/2` and `x=-pi/2` equations gives
   `2 b y1 nu^2 = 0 -> b=0`.  Correct algebra gives `a*pi*nu^2=0 -> a=0`;
   subtracting gives `2 b y1 nu^2 = c*pi*sin(y1)`.  The conclusion (no
   continuous linear symmetry) is independently proved: with `a=d=0`, `x->0`
   gives `b/c = sin(y0)/(y0 nu^2)` in `[1.43787362]`, while `x=pi/2` gives
   `b/c = (pi/2) sin(y1)/(y1 nu^2)` in `[1.47997763, 1.48026152]`; the rational
   intervals are disjoint, so `b=c=0` and `M=0`.
3. **`relativistic-objects` `scaling_series_rows[*].velocity_series[12]`
   (target coefficient refuted).**  Target's degree-12 coefficient disagrees
   with the exact expansion of its own declared closed form
   `v_g/c = cos(theta) sin(q theta)/sqrt(1-cos^2(theta)cos^2(q theta))` for all
   three `q=3/4,4/3,35/12`; all coefficients of degrees `0,2,4,6,8,10` match.
   Independent exact rational recurrence (extended internal order; no floating
   point) gives for `q=3/4`:
   `716116142128133/23950080000000000000` versus target
   `113203010394709676879/2746786775040000000000000`; for `q=4/3`:
   `4228403295105368/4046139547119140625` versus target
   `33110818646449348993/21752046205312500000000`; for `q=35/12`:
   `1766166619223293805607687154628858359/21163774988890652444957472174872985600`
   versus target
   `336321865596088962983232243848842373937713/1040241868253953348974549672339356988211200`.
   This is a top-order truncation error in the target series, not a convention
   or variable-rescaling difference (a rescaling would change all coefficients,
   and the same target closed form expands to the independent value).
4. **`sr-discrete-boost` `galilean_exceeds_one` label.**  For rows
   `(beta1,beta2)=(1/2,1/2)` and `(1/3,2/3)`, `beta1+beta2 = 1` exactly, but
   the target field is `true`.  Strictly the sum equals, not exceeds, `1`.
   Numeric `beta_galilean` values are correct; this is label semantics
   (reaches-or-exceeds the speed limit).

## 7. Area 4/5 — Dirac QCA, finite ring, doubling, velocity

- **`qca-dirac` field-by-field:** symbol unitarity/det/parity; `Omega^2(y,z)`
  all 30 series coefficients match; `H_eff` 9 terms through `tau^4` match plus
  the `tau^5` `-(2/45)m^3p^3 sigma_y` term; finite ring `N=8` (`136` unitarity
  pairs, `1024` Fourier checks) and `N=16` (`528`, `4096`) match exactly with
  0 failures and quadratic symbol relation; 2D Weyl Laurent unitarity/det, 4
  gapless corners `(0,0)+I,(0,pi)-I,(pi,0)-I,(pi,pi)+I` with Jacobian
  determinant `1`, exact degree-2 log
  `-i(a sigma_x+b sigma_y+ab sigma_z)`; 3D 4x4 Clifford algebra and BCH
  commutators (`[beta,alpha_j]=2i tau_y⊗sigma_j`,
  `[alpha_i,alpha_j]=2i eps_{ijk} I⊗sigma_k`) and exact Laurent unitarity of
  `U_3` over `Q(i)[X^{+-1},Y^{+-1},Z^{+-1}]`; MPO flattening ranks
  `[2,2]` (`N=4`) and `[2,3,2]` (`N=8`); spinor Hadamard rotation over
  `Q(sqrt2)`.
- **`qca-doubling`:** naive `d=1,2,3` massless momenta `2,4,8`, kernel totals
  `4,8,16`; 3+1D 4-component `8` momenta, `32` kernel dim, `8` positive and
  `8` negative Weyl charges; Wilson `d=1,2,3` at `m=0,r=1` one zero corner
  with kernel `2,2,4` and net chirality `1,1,0`; Hadamard walk `4` pairs / `2`
  momenta; coined-walk gap counts over all 10 target parameter values (`t=0`
  and `t=infinity` give 2 pairs, all other finite `t` give 0); split-step
  counts `2,0,0,0,2` for `t_h=0,1/2,1/3,2,1`; naive finite-difference
  counterexamples `x^4=-1/12` (central KG), `-1/3` (forward Weyl), quarter
  Laplacian `-1/12`.
- **`relativistic-objects` velocity:** dispersion and group-velocity series
  (13 terms each) match through degree 12; special values `v_g/c=3/5` at
  `k=pi/2`, `v_g^2/c^2=9/34` at Pythagorean momentum; phase velocity `1` at
  `k=pi/2` and `>1` at Pythagorean momentum; scaling `energy_series` for all
  three `q` rows match; `boost_noninvariance` `u', w', R` series and leading
  `R=(3/32)theta^4` match; two-boost composition coefficients and residual
  `-23884/253265` match; nonlinear obstruction `A=3/4, B=-43/128,
  3B+A^3=-75/128`, Galilean momentum-sum residual `-129/64`, relativistic
  `-75/64` verified exactly.

## 8. Limitations, open risks, next step

- The independent light-cone/no-signaling suite uses its own smaller circuit
  set (4827 checks) rather than re-running wave-1's 1198-check instances; all
  structural conclusions and the exact superluminal delta `-7/25` are
  reproduced, but instance-level counts differ by design.
- Target's 28-point cyclotomic check includes 4 irrational `m=12` points
  (`Q(zeta_12)` not implemented here); the 24 rational-cos points are verified
  exactly and the dispersion identity is exact symbolically for all `x`.
- `qca-dirac` Theorem 3's final operator-norm bound is only numerically
  supported after the `11/24` proof repair; a formal rational-interval proof for
  the final bound on the `R<=1` box is left open.
- Full 3+1D `N=2` torus Fourier count (`2048` checks, `528` unitarity pairs) is
  not re-run; 3D exact Laurent unitarity, Clifford/BCH algebra and coin
  dimension obstruction are replicated.
- Full 2+1D Weyl `H_eff` series above degree 2 is not re-derived; degree-2
  exact log and exact gapless/doubling structure are verified.
- No claim of physical energy, hardware runtime, completed theory of nature,
  or experimental prediction.  Continuum parameters, units and lattice
  conventions are declared conventions; the target lanes' "canonical" 1+1D
  symbols differ by isospectral rescaling as documented in Sec. 5.
- Next step for integration: propagate the two proof-text corrections (`11/24`
  in `qca-dirac` notes; the `+-pi/2` addition step in `sr-continuum-limit`
  notes) and the `velocity_series[12]` correction into the merged Round-10
  report; optionally add a formal interval certificate for the repaired
  Theorem 3 bound and the `N=2` 3D torus count.
