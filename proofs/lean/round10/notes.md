# Round-10 lane W11 — QCA / causality / relativity / amplitude Lean core

File: `proofs/lean/Round10.lean` (namespace `ContextualProofs.Round10`).
Checker: `tests/test_round10_lean.py`.
Dependency: `Contextual.lean` only (Lean 4.37.1 core, no Mathlib, no `sorry`,
no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  All claims recorded here are
kernel-checked Lean theorems over exact rational/integer/Boolean types; no
floating-point, numerical SVD/eigenvalue, or asymptotics evidence is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for decisive Round-10 lemmas tied to
the QCA/causality/relativity/amplitude programme.  The file contains **35
public theorem declarations** (the exact inventory probed by
`tests/test_round10_lean.py`) plus **10 private auxiliary theorem/lemma
declarations** that are checked by the compiler but are not part of the public
claim inventory.  No declaration uses `sorry` or `admit`, and every public
theorem uses only the axioms `propext`, `Classical.choice`, `Quot.sound` (or
no axioms).

Main formalized results:

1. **Finite-support propagation.** For a 1D local mask of radius `r` on the
   integer grid, one step sends the radius-`r*t` cone into the radius-`r*(t+1)`
   cone (`stepSupport1_subset_cone`), and `t` steps keep every supported site in
   the `r*t` forward cone of the initial support
   (`evolveSupport1_subset_cone`).  An initial support bounded by `B` stays
   bounded by `B + r*t` (`evolveSupport1_bounded`).  On the 2D integer grid
   with the coordinatewise (`L∞`) norm, the analogous one-step and `t`-step
   cone inclusions hold (`stepSupport2_subset_cone2`,
   `evolveSupport2_subset_cone2`).
2. **Causal-influence preorder.** The relation `CausalInfluences r x y := ∃ t,
   |y - x| ≤ r*t` on `Int` is reflexive and transitive
   (`causalInfluences_refl`, `causalInfluences_trans`,
   `causalInfluences_preorder`), and at speed zero it collapses to equality
   (`causalInfluences_zero_iff`).
3. **Discrete rational boosts on null coordinates.** On null coordinates
   `(u, v) ∈ Q²`, `boost lam (u, v) = (lam*u, lam⁻¹*v)` satisfies identity
   (`boost_one`), composition `B_{lam*mu} = B_lam ∘ B_mu` (`boost_comp`),
   left/right inverse laws for `lam ≠ 0` (`boost_inv_left`, `boost_inv_right`),
   and injectivity (`boost_injective`).  The interval `u*v` is preserved
   exactly (`boost_preserves_interval`), hence null, timelike and spacelike
   classifications are preserved (`boost_preserves_null`,
   `boost_preserves_timelike`, `boost_preserves_spacelike`), and positive
   `lam` preserves future orientation (`boost_pos_preserves_future`).
4. **Exact integral-Lorentz obstruction on `Int²`.** If an integral linear map
   `(t, x) ↦ (a*t + b*x, c*t + d*x)` preserves `t² - x²` for all integers
   `t, x`, then both off-diagonal entries vanish (`b = 0 ∧ c = 0`,
   `integral_lorentz_offdiag_zero`) and the diagonal entries satisfy `a² = 1`,
   `d² = 1` (`integral_lorentz_diagonal`).  In particular there is no
   non-diagonal integral linear boost on `Int²`.
5. **Rational orthogonal matrices and Born weights.** For finite rational
   vectors, an orthogonal matrix (orthonormal columns) preserves the Euclidean
   inner product and squared norm (`orthogonal_preserves_inner`,
   `orthogonal_preserves_normSq`).  For a finite diagonal POVM `W` with
   nonnegative weights summing to one at each site, the Born weight
   `Σ_i W[e,i] * ψ[i]²` is nonnegative (`bornWeight_nonneg`), sums to
   `normSq ψ` (`bornWeight_sum_eq_normSq`), and sums to one for a normalized
   state (`bornWeight_normalized`).  A two-component Gaussian-rational phase
   unitary with unit-modulus phases preserves the sum of squared moduli
   (`gaussPhase2_preserves_normSq`).
6. **GF(2) additive CA and symplectic transvection.** The radius-one additive
   GF(2) CA `linCA` is additive (`linCA_xor`) and its square collapses by
   characteristic two to radius-two terms with the same coefficients
   (`linCA_square`, `(aL + bI + cR)² = aL² + bI + cR²`).  On `Bool²` with the
   standard alternating symplectic form, the transvection
   `T_v(x) = x + ω(x,v) v` preserves the form and is an involution
   (`symplectic2_alternating`, `transvection2_preserves_form`,
   `transvection2_involutive`).
7. **Finite bipartite no-signaling.** For a finite rational bipartite state
   `ψ : Fin n → Fin m → Rat`, any orthogonal local unitary on subsystem `A`
   leaves every `B` marginal `Σ_i ψ[i,j]²` invariant
   (`localUnitary_marginalB_invariant`) and hence preserves the total squared
   norm (`localUnitary_totalNormB_invariant`); symmetrically, a local
   orthogonal unitary on `B` leaves every `A` marginal invariant
   (`localUnitaryB_marginalA_invariant`).

## 1. Models and encodings (explicit)

* **Arithmetic fields.** Exact rational `Rat`, Gaussian rational `GaussRat`
  (`re + im*i` with `re, im : Rat`), integer `Int`, and Boolean GF(2)
  (`Bool` with `^^` as addition and `&&` as multiplication).  No floating
  point, no numerical eigenvalue/SVD claims, no Mathlib.
* **Grids and masks.** 1D sites are `Int`; 2D sites are `Int × Int`.
  `IsRadiusMask1 r mask` demands `d.natAbs ≤ r` for every allowed translation
  `d`; `IsRadiusMask2 r mask` demands both coordinate absolute values `≤ r`.
  Support sets are predicates `Int → Prop` and `Int × Int → Prop`; the cones
  are `|y - x| ≤ r*t` (1D) and `max(|y₁-x₁|, |y₂-x₂|) ≤ r*t` (2D).
* **Causal predicates.** `InCone1 r t x y := |y - x| ≤ r*t`;
  `CausalInfluences r x y := ∃ t : Nat, InCone1 r t x y`.
* **Null coordinates and boosts.** `NullCoord := Rat × Rat` with components
  `(u, v)`.  `boost lam p := (lam * p.1, lam⁻¹ * p.2)`.  The interval is
  `u * v`; null means `u*v = 0`, timelike `0 < u*v`, spacelike `u*v < 0`,
  future means `0 < u` and `0 < v`.
* **Integral Lorentz maps.** `LorentzEqInt a b c d` states
  `(a*t + b*x)² - (c*t + d*x)² = t² - x²` for all `t x : Int`.
* **Rational amplitude matrices.** `dot x y = Σ_i x_i y_i`,
  `normSq x = dot x x`, `applyMat U x` is the finite matrix-vector product.
  `IsOrthogonal U` states column orthonormality
  `Σ_k U[k,i] U[k,j] = δ_{ij}` over `Rat`.
* **Finite diagonal POVM.** `W : Fin m → Fin n → Rat` with
  `0 ≤ W[e,i]` and `Σ_e W[e,i] = 1` for every site `i`.  `BornWeight W ψ e =
  Σ_i W[e,i] * ψ[i]²`.
* **Gaussian-rational phase unitary.** `GaussRat` with `normSq z = re² + im²`
  and complex multiplication; `diag(z, w)` acts as `(x, y) ↦ (z*x, w*y)` for
  `normSq z = normSq w = 1`.
* **GF(2) CA and symplectic space.** `linCA a b c u i =
  (a ∧ u(i-1)) ⊕ (b ∧ u(i)) ⊕ (c ∧ u(i+1))` on `Int`.  `symp2` is
  `ω((p,q),(r,s)) = p∧s ⊕ q∧r` on `Bool × Bool`; `transvection2 v x =
  x ⊕ ω(x,v)·v` using Boolean scalar multiplication.
* **Bipartite rational states.** `ψ : Fin n → Fin m → Rat`;
  `marginalB ψ j = Σ_i ψ[i,j]²`, `marginalA ψ i = Σ_j ψ[i,j]²`;
  `applyLocalA U` and `applyLocalB V` act by finite orthogonal matrix
  multiplication on one coordinate.

## 2. Theorem inventory (exact count: 35 public)

Support propagation (5):
`stepSupport1_subset_cone`, `evolveSupport1_subset_cone`,
`stepSupport2_subset_cone2`, `evolveSupport2_subset_cone2`,
`evolveSupport1_bounded`.

Causal influence (4):
`causalInfluences_refl`, `causalInfluences_trans`,
`causalInfluences_preorder`, `causalInfluences_zero_iff`.

Discrete boosts and integral-Lorentz obstruction (12):
`boost_one`, `boost_comp`, `boost_inv_left`, `boost_inv_right`,
`boost_injective`, `boost_preserves_interval`, `boost_preserves_null`,
`boost_preserves_timelike`, `boost_preserves_spacelike`,
`boost_pos_preserves_future`, `integral_lorentz_offdiag_zero`,
`integral_lorentz_diagonal`.

GF(2) additive CA and symplectic transvection (5):
`linCA_xor`, `linCA_square`, `symplectic2_alternating`,
`transvection2_preserves_form`, `transvection2_involutive`.

Amplitudes, orthogonal matrices, Born weights and Gaussian phases (6):
`orthogonal_preserves_inner`, `orthogonal_preserves_normSq`,
`bornWeight_nonneg`, `bornWeight_sum_eq_normSq`, `bornWeight_normalized`,
`gaussPhase2_preserves_normSq`.

Bipartite no-signaling (3):
`localUnitary_marginalB_invariant`, `localUnitary_totalNormB_invariant`,
`localUnitaryB_marginalA_invariant`.

The 10 private compiler-checked helpers are:
`stepSupport2_subset_cone2_coord`, `int_sq_sub_sq_eq_one`,
`int_sq_sub_sq_eq_neg_one`, `xor_rearrange`, `linCA_square_bool`,
`sumFin_mul_sumFin`, `rat_mul_self_nonneg`, `list_sum_nonneg`,
`sumFin_nonneg`, `gaussNormSq_mul`.  They are not public claims and are not
probed by name; the compiler checks their proofs for `sorryAx` freedom.

The exact public list is discovered by `tests/test_round10_lean.py`; the test
asserts the exact count `35`, probes every public theorem with `#check @name`,
and verifies all public theorems use only `propext`, `Classical.choice`, and
`Quot.sound` (or no axioms), never `sorryAx`.

## 3. Exact evidence and reproduction

From the repository root:

```sh
cd proofs/lean && lake build Contextual && lake env lean Round10.lean
cd ../.. && python3 -m pytest -q tests/test_round10_lean.py
```

Current verification (this worktree):

* `lake build Contextual` succeeds; `lake env lean Round10.lean` exits `0` with
  no errors and no warnings.
* `python3 -m pytest -q tests/test_round10_lean.py` reports `3 passed`.
* The probe reports all 35 public theorem names via `#check` and `#print
  axioms`; no output contains `sorryAx`; all axioms are within
  `{propext, Classical.choice, Quot.sound}` (and four GF(2) theorems depend on
  no axioms).

## 4. Scope caveats and strongest objections

* **Support propagation is support-set evolution, not a full QCA unitary.**
  `stepSupport1`/`stepSupport2` are existential local-mask support maps; no
  amplitudes, unitarity, or interference are in this section.  The 1D bounded
  support corollary is formalized; the 2D bounded corollary is not (the
  2D cone inclusion is).
* **No periodic/ring boundary.** Support evolution is on the infinite integer
  grid `Int` (and `Int²`).  A periodic ring identifies sites and can change
  support wrapping; that is not formalized here.
* **Causal influence is coarse.** `CausalInfluences r` only asks whether some
  time `t : Nat` suffices; it does not record a minimal time, a causal order
  between events with explicit timestamps, or relativistic frame covariance.
* **Boost scope.** The boost acts by rational null-coordinate scaling `(λu,
  λ⁻¹v)`.  `boost_comp` is stated for all rational parameters because Lean's
  `Rat` inverse is total with `0⁻¹ = 0`; the intended group action and the
  inverse/injectivity theorems assume `lam ≠ 0`.  This is not a proof of a
  full Lorentz/Poincaré group representation; the integral obstruction is only
  for linear integral maps preserving the quadratic form, and it does not
  classify nonlinear integral cone automorphisms.  The exact integral
  obstruction uses only the two evaluations `(t,x)=(1,0)` and `(0,1)` plus
  integer factorisation.
* **Amplitude/Born restrictions.** Orthogonal matrices are real rational
  (`Rat`) columns-orthonormal matrices; complex Gaussian rationals are only
  formalized for a two-component diagonal phase unitary, not for general
  non-diagonal Gaussian-rational unitaries.  The Born POVM theorem uses finite
  diagonal effects (nonnegative weights summing to one); general PSD effect
  matrices are not formalized.  Positivity and normalization are exact
  algebraic statements, not physical probability axioms or claims about
  measurement dynamics.
* **GF(2) scope.** `linCA_square` is the `k = 1` Frobenius collapse
  `A² = aL² + bI + cR²` for radius-one coefficients; the general `2^k`
  formula is not formalized.  The symplectic result is on `Bool²` (one qubit
  pair) rather than general `Bool^{2n}` or full Clifford conjugations.
* **No-signaling scope.** Marginal invariance is for finite rational bipartite
  vectors and real orthogonal local matrices; complex amplitudes, POVM
  outcome invariance, and infinite-dimensional systems are not formalized.
* **No physical/continuum claims.** No continuum limit, lattice spacing,
  dispersion expansion, Dirac operator, physical constants, or experimental
  prediction is asserted here.

## 5. Relation to prior rounds and next step

This lane is the Mathlib-free companion to the Round-10 QCA/causality lanes:
the support/cones connect to `qca-nosignal` and `qca-model`, the rational
boost/obstruction to `sr-discrete-boost`, the GF(2) CA to additive-CA and
symplectic/Clifford work, and the Born/orthogonality/no-signaling lemmas to
`qm-hilbert-born` and `qm-stabilizer-clifford`.  It reuses the exact rational
matrix/sum `Contextual.lean` infrastructure without adding a Lake target to
`lakefile.toml`.

Recommended next step for integration: extend the symplectic and Gaussian
sections to `Bool^{2n}` transvections and general two-qubit Gaussian-rational
unitaries, and add a 2D bounded-support corollary, once the coordinator
approves any file/target additions.
