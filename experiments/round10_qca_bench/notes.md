# Round-10 lane `qca-bench` — deterministic exact finite QCA benchmark

Owner: `round10-qca-bench`. Round: `10`.
Files: `experiments/round10_qca_bench/`, `tests/test_round10_qca_bench.py`.

Every number below is produced by exact arithmetic in a declared cyclotomic
field (`Q`, `Q(i)`, `Q(zeta_8)`, `Q(zeta_24)`); **no floating point is used
anywhere in this lane**. All results are finite, bounded and deterministic;
bounded panels are supporting evidence only and are never used as an asymptotic
or continuum theorem.

Reproduce (repository root):

```bash
python3 -m experiments.round10_qca_bench.run_all
python3 -m pytest -q tests/test_round10_qca_bench.py
python3 tools/verify_manifests.py
```

---

## 1. Declared model (definitional, `proved`)

### 1.1 Arithmetic

* `fields.py` implements exact `Q` and `Q(zeta_m)` (`z = eta_m = exp(2 pi i/m)`)
  with elements as tuples of `Fraction` coefficients of `1, z, ..., z^(phi(m)-1)`
  reduced modulo the exact cyclotomic polynomial `Phi_m` (computed by exact
  integer polynomial division). Field operations: `add, sub, mul, inv, conj`
  (the automorphism `z -> z^-1`), plus `embed_element` for `d | M`
  (`z_d -> z_M^(M/d)`).
* All panel coefficient fields embed in `Q(zeta_24)` (`1, 2, 3, 4, 6, 8, 12, 24`
  all divide 24). Every dispersion / gap-closing computation is performed there.
* `sqrt_element(x, index)` decides exact square roots in `Q(zeta_24)` through
  the tower `Q(i) < Q(i, sqrt2) < Q(i, sqrt2, sqrt3)` with an exact
  change-of-basis from the `z`-basis; it returns a certified root only after
  verifying `y*y == x` exactly.
* `real_sign(x, 24)` decides the exact sign of a real element of `Q(zeta_24)`
  by writing it in the basis `(1, sqrt2, sqrt3, sqrt6)` over `Q` and deciding
  signs with rational arithmetic (recursive rational-squaring, no intervals, no
  numerical approximation).

### 1.2 Two declared model classes

| class | Hilbert space | step | symbol |
|---|---|---|---|
| `walk` | `C^{cells} (x) C^{b}`, `b = d^p`, `p = prod(cell)` | block stencil `(L psi)[c] = sum_delta A_delta psi[c+delta]` | `U(z) = sum_delta A_delta z^delta`, `z_a = exp(i k_a)` |
| `circuit` | `(C^d)^{(x) N}` | ordered layers of parallel local gates | **none** (interacting; no `d x d` Bloch symbol is claimed) |

Declared conventions:

* boundary: periodic (1D ring `Z_N`, 2D torus `Z_Lx x Z_Ly`); `a = 1`, `tau = 1`;
* Bloch convention: `psi[cell m] = z^m v`, unit cell `p` sites, cell
  configuration index `u = sum_a dig_a d^a` in row-major order of the cell sites;
  the symbol is the `b x b` matrix with `(L psi)[m] = z^m U(z) v`;
* dispersion convention: eigenvalue `lambda = exp(-i omega tau)`; exact `omega`
  is reported only where `lambda` is an exact root of unity;
* gate index convention (declared, and enforced by the Kron cross-check): for a
  gate on `k` sites the local index is `loc = sum_t digit_{sites[t]} d^{k-1-t}`
  (first listed site most significant), while the many-body state index is
  `I = sum_s digit_s d^s` (site 0 least significant);
* structural light cone: with `(L psi)[c] = sum_delta A_delta psi[c+delta]` an
  amplitude moves from index `c+delta` to index `c`, so the index-displacement
  hull after `t` steps is the `t`-fold Minkowski sum of the *negated* symbol
  exponent support. **Proved** by induction on `t` (one-line support
  estimate), and verified exactly on the panel.

### 1.3 The panel (14 primitives + 4 naive schemes)

Single-particle walks (exact Bloch symbol):

| id | d | field | radius | notes |
|---|---|---|---|---|
| `shift_d2` | 2 | Q | 1 | pure shift, `symbol = z I` |
| `phase_shift_d2` | 2 | Q | 1 | permutation/phase, `symbol = z diag(1,-1)` |
| `rational_coin_walk_d2` | 2 | Q | 1 | coin `(1/5)[[3,4],[4,-3]]`, conditional shift |
| `hadamard_walk_d2` | 2 | Q(zeta_8) | 1 | Hadamard coin `(1/sqrt2)[[1,1],[1,-1]]` |
| `split_step_hadamard_d2` | 2 | Q(zeta_8) | 2 | `U = S H S H`, `S = I x P_0 + R x P_1` |
| `d4_hadamard4_coin_walk` | 4 | Q | 1 | ququart coin `H_4 = H (x) H` |
| `d4_dirac_phase_walk` | 4 | Q(i) | 1 | phase coin `diag(1,i,-1,-i)` |
| `2d_hadamard_walk_d2` | 2 | Q(zeta_8) | 1 (L1) | coin `H`, coin 0 -> +x, coin 1 -> +y |
| `2d_anisotropic_x_only_d2` | 2 | Q | 1 | transport only along x |
| `2d_anisotropic_rates_d3` | 3 | Q | 2 | x-shift 1, y-shift 2, one idle coin state |

Many-body circuits (no symbol):

| id | d | field | radii/layers | notes |
|---|---|---|---|---|
| `brickwork_cnot_d2` | 2 | Q | radius 2, 2 layers | CNOT brickwork, unit cell 2, Clifford |
| `clifford_hadamard_cnot_d2` | 2 | Q(zeta_8) | radius 2, 3 layers | H on cell site 0 then CNOT brickwork; Clifford, entangling |
| `rational_entangler_brickwork_d2` | 2 | Q | radius 2, 2 layers | rational orthogonal entangler (non-Clifford) |
| `dense_nonclifford_depth3_d2` | 2 | Q | radius 2, 3 layers | entangler brickwork + on-site rational coin |

Naive finite-difference schemes (symbol matrices only, for doubler counts):
`naive_fd_derivative_1d`, `naive_fd_dirac_1d`, `naive_fd_laplacian_1d`,
`naive_fd_dirac_2d`.

Non-Clifford witnesses (exact): every two-qubit Clifford matrix has entries in
`Z[i, 1/sqrt2]`, hence squared moduli that are dyadic rationals; the entangler
`(1/5)[[3,0,0,4],[0,3,-4,0],[0,4,3,0],[4,0,0,-3]]` has squared moduli `9/25`,
`16/25`, which are not dyadic, so it is outside the Clifford group.

### 1.4 Declared caps (all recorded in `data/results.json`)

`dense_ring_max_dim = 64` (dense ring/torus matrices are only built when the
space dimension is at most 64); `heisenberg_term_cap = 20000` sparse Pauli/unit
terms; momentum grid orders `{12, 24}`; dispersion composite field `Q(zeta_24)`;
walk weights `radius <= 2`, `t <= 4` (`d = 2`) or `t <= 2` (`d = 4`, `d = 3`);
circuit weights `2..3` layers, `t <= 3`; entanglement state dimension cap 64.

Shapes: 1D `Z_N` with `N = 2..8` (`d = 2`), `N = 2..5` (`d = 4`); 2D torus
`(2,2), (2,3), (3,3)` (`d = 2`) and `(2,2), (2,3)` (`d = 3`); brickwork circuits
`N = 2, 4, 6, 8` with `N = 3, 5, 7` declared as **anomaly shapes**.

---

## 2. Exact measurements (counts, 0 failures)

Totals from `data/results.json`: **14 primitives** (10 walks, 4 circuits),
**64 cost-vector rows**, **1402 exact invariant checks, 0 failures**.

| invariant | checks | failures |
|---|---|---|
| `lightcone_in_structural_cone` | 275 | 0 |
| `walk_ring_unitarity` | 51 | 0 |
| `walk_ring_equals_symbol_block_circulant` | 51 | 0 |
| `walk_fourier_block_diagonalisation` | 408 | 0 |
| `walk_momentum_vs_realspace_evolution` | 276 | 0 |
| `walk_fourier_check_ineligible` (declared exclusion) | 12 | 0 |
| `symbol_unitarity_exact` | 10 | 0 |
| `circuit_ring_equals_kron_product` | 11 | 0 |
| `circuit_ring_unitarity` | 11 | 0 |
| `circuit_state_normalisation` | 44 | 0 |
| `clifford_pauli_closure` | 24 | 0 |
| `clifford_generators_stabilize_state` | 24 | 0 |
| `reduced_state_trace_one_hermitian` | 88 | 0 |
| `stabilizer_vs_state_schmidt_rank` | 48 | 0 |
| `stabilizer_vs_purity` | 48 | 0 |
| `no_signaling_reduced_state_invariance` | 7 | 0 |
| `anomaly_shape_aliasing_detected` | 3 | 0 |
| `naive_scheme_zero_count_computed` | 4 | 0 |
| `failure_case_*` (7 witnesses) | 7 | 0 |

### 2.1 Held-out checks (`proved`, exact finite)

* **Ring vs symbol (block-circulant reconstruction)** — 51 checks: the ring/torus
  unitary built by applying the declared layers equals the block-circulant
  operator assembled directly from the symbol exponents, for every walk and
  every declared shape with dimension <= 64.
* **Fourier block diagonalisation** — 408 checks: for every momentum
  `z_m` (cell-grid order dividing 24), internal state `u` and every cell `c`,
  `U_ring v_{m,u} = z_m^c U(z_m) e_u` exactly, with the unnormalised Bloch
  vector `v_{m,u}[c] = z_m^c e_u` (`12` checks are declared ineligible because
  the 5- and 7-cell grids need `zeta_5, zeta_7`, which do not lie in
  `Q(zeta_24)`).
* **Momentum-space vs real-space evolution** — 276 checks: for `t <= 2`, exact
  Fourier-mode propagation `psi(t)[c] = (1/M) sum_m z_m^c U(z_m)^t e_{u0}`
  equals direct layer-by-layer evolution of a delta state, for every internal
  start configuration.
* **Unitarity and normalisation** — exact `U^dag U = I` for all 51 walk ring
  operators and all 11 circuit ring operators within the cap; exact symbol
  unitarity `U(1/z)^dag U(z) = I` as a Laurent-polynomial identity for all 10
  walks; exact state norm `1` for all 44 circuit states.
* **Independent circuit path** — 11 checks: the many-body ring unitary built by
  local application equals the Kronecker-product construction (different code
  path, different index convention code).
* **Stabilizer / state-vector cross-checks** (Clifford primitives) — exact
  three-way agreement: propagated stabilizer generators stay single Pauli
  strings (24 checks), each generator maps the evolved state to itself with
  eigenvalue `+1` (24 checks), the GF(2) formula `s_P = |P| - dim L_P` equals
  the exact matrix rank `2^{s_P}` of the reshaped amplitude tensor (48 checks),
  and the exact purity equals `2^{-s_P}` (48 checks).
* **Reduced state / no-signaling** — 88 checks that every reduced density
  matrix has exact trace 1 and is exactly Hermitian; 7 checks that applying a
  two-site gate strictly inside the complement of `A` leaves `rho_A` exactly
  unchanged.
* **Closed-form ququart dispersion** — `d4_dirac_phase_walk` has
  `det U(z) = -1`, `tr U(z) = (1 - i) z^-1 + (-1 + i) z`, and exact eigenvalue
  set `{z, i z, -z^-1, -i z^-1}` at every momentum; the gap-closing counts at
  `lambda in {1, -1, i, -i}` are certified exact with 3 distinct momenta and
  multiplicity 4 each.

### 2.2 Cost-vector table (components kept separate)

`data/cost_vectors.csv` / `data/cost_vectors.json` have one row per
(primitive, geometry) with separate columns: `radius_sites_per_step`,
`displacement_min_sites`, `displacement_max_sites`, `depth_layers`,
`gate_layers`, `coin_layers`, `shift_layers`, `entangler_layers`,
`gates_per_site_per_step`, `space_dim`, `interface_bonds`,
`interface_bits_naive = interface_bonds * ceil(log2 d)`,
`bond_dim_exact` (exact operator Schmidt rank of the ring unitary across the
declared cell cut for walks; exact state Schmidt rank across the declared cut
for circuits), `bond_dim_cut`, `bond_dim_bits_exact = ceil(log2 bond_dim)`.
Table, program, interface, clock and encoder costs are **not** collapsed into a
single scalar, and no wall-clock timing is recorded.

Representative exact bond dimensions: `shift_d2` has operator Schmidt rank 2
across any ring cut; `split_step_hadamard_d2` radius 2; `brickwork_cnot_d2`
state rank 1 from `|0..0>` (CNOT fixes computational basis states) while
`clifford_hadamard_cnot_d2` reaches state Schmidt rank 4 (N=4) and 8 (N=6)
across the half cut.

### 2.3 Dispersion table and gap closings

`data/dispersion.csv` reports, for each walk and each of the 12 exact momenta
`z = zeta_12^j`: exact `tr U(z)`, `det U(z)`, the exact characteristic
polynomial in `lambda`, exact eigenvalues where they exist in `Q(zeta_24)`, and
exact group velocities `v_g = d omega/d k = -z lambda'(z)/lambda` (from exact
implicit differentiation of the characteristic polynomial).

Examples (exact):

* `rational_coin_walk_d2`: `det U = -1`, `tr U = (3/5)(z - z^-1)`; at `z = 1`
  eigenvalues `±1` with exact group velocities `±3/5`.
* `hadamard_walk_d2`: `det U = -1`, `tr U = (1/sqrt2)(z - z^-1)`; at `z = 1`
  eigenvalues `±1` with exact group velocities `±1/sqrt2`.
* `2d_hadamard_walk_d2`: `det U = -z_x z_y`, `tr U = (1/sqrt2)(z_y - z_x)`.

**Gap-closing counts** (`data/gap_closings.csv`). For a target
`lambda0 in {0, 1, -1, i, -i}` we count momenta with `det(lambda0 I - U(z)) = 0`
exactly by three independent tools:

1. `deg gcd(p, p^v)` (`p^v(z) = conj_coeff(p(1/z))`) is an **exact upper bound**
   on unit-circle roots counted with multiplicity;
2. exact multiplicity of every grid momentum `z = zeta_G^j` for grids
   `G = 12`, `G = 24` is an **exact lower bound**;
3. the exact Schur-transform chain decides "no unit-circle root" exactly
   (`schur_no_unit_circle_roots`), using `real_sign` for `|a_0|` vs `|a_n|`.

A count is `certified_exact = true` when (1) and (2) agree or when (2) is 0 and
(3) proves there is no unit-circle root. Certified results:

* `shift_d2`: `lambda = 1, -1, i, -i` each 1 momentum with multiplicity 2
  (`(lambda - z)^2`), `lambda = 0` none.
* `phase_shift_d2`: all four targets 2 momenta, multiplicity 1 each.
* `rational_coin_walk_d2`, `hadamard_walk_d2`: `lambda = ±1` 2 momenta
  multiplicity 1 each (certified); `lambda = ±i` *uncertified*: grid lower
  bound 0, gcd upper bound 2 (a reciprocal root pair off the unit circle).
* `split_step_hadamard_d2`: `lambda = 1` 1 momentum multiplicity 2 (certified);
  `lambda = -1, ±i` uncertified (lower bound 0/1, upper bound 2).
* `d4_hadamard4_coin_walk`: `lambda = ±1` 2 momenta multiplicity 2 each
  (certified); `lambda = ±i` uncertified (0 vs 4).
* `d4_dirac_phase_walk`: all four targets certified, 3 momenta, multiplicity 4.
* `2d_hadamard_walk_d2`, `2d_anisotropic_rates_d3`: the zero set of a
  two-variable Laurent polynomial is generically one-dimensional, so only
  per-slice grid counts and slice bounds are reported (`certified_exact` is
  `false` for the non-trivial targets). `2d_anisotropic_x_only_d2` is certified
  0 everywhere, because its symbol is independent of `z_y`.

Every uncertified case is reported with its exact interval
`[grid_multiplicity_sum, unit_circle_bound_deg_gcd]`; none is presented as an
exact count.

---

## 3. Declared failure cases (exact witnesses)

1. **Nonlocal gate** — a single `SWAP` on sites `(0, 2)` of a 5-site ring sends
   the exact Heisenberg support of `Z_0` to `{2}`, graph distance 2 from site 0:
   the declared radius-1 light cone is violated (exact witness).
2. **Periodic wrap aliasing (small ring)** — on `Z_2`, `delta = +1` and
   `delta = -1` coincide mod 2, so `shift_d2` on `Z_2` satisfies
   `U_ring = U_ring^{-1}` exactly, and the symbol is sampled only at
   `z in {1, -1}` (2 distinct momenta instead of a continuum). Any claim that a
   small ring resolves the continuum dispersion fails here.
3. **Periodic wrap aliasing (radius-2 walk)** — `split_step_hadamard_d2` on
   `Z_4` has per-step displacement range `[0, 2]`, so after `t = 2` the
   displacement hull width is 4 = ring size and the endpoint displacement `+4`
   aliases to `0`.
4. **Unit-cell incompatibility (declared anomaly shapes)** — for
   `brickwork_cnot_d2` on `N = 3, 5, 7` the 2-site unit cell does not tile the
   ring. The naive wrap extension applies the gate pattern at every site along
   axis 0; the exact per-layer gate lists are recorded, and every ring bond is
   hit more than once (`bonds_hit_more_than_once`), so the resulting circuit is
   *not* the intended brickwork (`wrap_aliasing_exact = true` for all 3 shapes).
5. **Naive finite-difference doublers** (all counts certified exact unless
   noted):
   * `naive_fd_derivative_1d`: `D(z) = (z - z^-1)/(2i) = sin k` vanishes at
     `k in {0, pi}` — 2 distinct zero momenta (multiplicity 1 each), i.e.
     **1 doubler** versus the 1 continuum zero;
   * `naive_fd_dirac_1d`: `det H = -(sin k)^2` — 2 distinct zero momenta
     (multiplicity 2 each) → **1 doubler**;
   * `naive_fd_laplacian_1d`: `L(z) = 2 - (z + z^-1) = 4 sin^2(k/2)` — 1 zero
     momentum (multiplicity 2) → **0 doublers** in 1D;
   * `naive_fd_dirac_2d`: `det H = -(sin^2 k_x + sin^2 k_y)` — 4 distinct zero
     momenta on the grid with total multiplicity 8 (exact lower bound), slice
     bound 96; the algebraic argument `sin k_x, sin k_y` real on the unit circle
     so the sum of squares vanishes only when both vanish gives exactly the four
     corners `(0,0),(pi,0),(0,pi),(pi,pi)`, i.e. **3 doublers**.
6. **Anisotropy (x-only 2D)** — `2d_anisotropic_x_only_d2` has a
   characteristic polynomial with zero `z_y`-degree and exact light-cone
   `y`-extent 0 at every `t = 0,1,2` on the `(3,3)` torus: isotropic-cone or
   isotropic-dispersion claims are refuted exactly.
7. **Anisotropy (unequal rates)** — `2d_anisotropic_rates_d3` has per-step
   index displacements `x in {-1, 0}`, `y in {-2, 0}` (ratio 2); on the `(5,5)`
   torus the exact `t = 1` support union is `{(0,0), (0,3), (4,0)}`, which
   matches the symbol displacement set exactly, and the site at `x`-displacement
   2 is unreachable although `|2| <= 2t`: the isotropic radius-`2t` cone is
   strictly larger than the support.
8. **One-sided light cone** — `split_step_hadamard_d2` has symbol exponents in
   `{0, 1, 2}` only, so on `Z_8` at `t = 2` the exact support union is
   `{[0], [4], [5], [6], [7]}` (all non-negative index displacements): the naive
   symmetric cone `[-2t, 2t]` is not attained.

---

## 4. Limitations

* Everything is a **bounded finite** statement: `N <= 8` (1D), `<= 3 x 3` (2D),
  `t <= 4` (walks) / `<= 3` (circuits), dense ring matrices only up to
  dimension 64. No asymptotic, continuum or thermodynamic claim is made here;
  eigenvector asymptotics and Lorentz recovery belong to the
  `sr-continuum-limit` / `qca-doubling` lanes.
* A Bloch/Fourier symbol exists only for the declared `walk` class. No symbol
  is claimed for many-body circuits; only exact ring unitaries, Heisenberg
  supports, Schmidt ranks and Clifford stabilizer data are reported.
* Exactness is with respect to the **declared coefficient field**: ranks over
  `Q(zeta_24)` are exact over that field; a rank over a larger field can only
  be smaller, so reported Schmidt ranks are upper bounds on `Q`-ranks only when
  the amplitudes actually lie in the smaller field (which is the case here: all
  amplitudes lie in the declared primitive field).
* Gap-closing counts that are not certified are reported as exact intervals;
  the panel does contain such cases (see Section 2.3).
* The exact sign/square-root machinery is implemented only for indices dividing
  24, which is why the 5- and 7-cell rings are excluded from Fourier and
  eigenvalue checks (declared count `walk_fourier_check_ineligible = 12`).
* The 2D gap-closing zero set is a curve, so "counts" there are per-slice grid
  counts, not finite root counts.
* Two latent bugs were found by the cross-checks during development and are now
  covered by tests: the gate local-index convention (first listed site most
  significant, matching `kron`) and the Heisenberg vs forward conjugation
  direction (`U^dag O U` reverses the gate sequence, `U O U^dag` does not).
  Both are the kind of convention error a naive benchmark harness can hide.

## 5. Next step

* Extend the walk panel to `N = 5, 7` with a composite field `Q(zeta_lcm(24,N))`
  so the Fourier check has no ineligible shapes.
* Add a Schur-Cohn counter that also certifies band-touching multiplicities on
  off-grid momenta (exact `|a_0| vs |a_n|` recursion with unit-circle root
  tracking), removing the remaining uncertified gap-closing rows.
* Cross-lane: feed the exact certified dispersion polynomials and gap-closing
  counts to `sr-continuum-limit` and `qca-doubling` as certificate inputs, and
  the exact Schmidt-rank/bond-dimension table to `qca-entanglement-geometry`.
