# Round-16 lane B6 (`lean-tensor-geometry`) — Mathlib-free Lean core

Owner: `round16-lean-tensor-geometry` · round 16 · files owned:
`proofs/lean/Round16.lean`, `proofs/lean/round16/`, `tests/test_round16_lean.py`.
`proofs/lean/lakefile.toml` is not edited.

Status labels: all declarations in `Round16.lean` are **proved** in the Lean
4.37.1 kernel over exact Boolean/integer/rational finite types.  No floating
point, numerical scan, asymptotic extrapolation, or unverified preprint
theorem is asserted inside Lean.  The interpretation of the rational
calibration/tripod algebra as a spectral-space price is conditional on the
Stage-A reconstruction (`experiments/round16_euclidean_chart/notes.md`,
`experiments/round16_tensor_foundations/notes.md`,
`experiments/round16_arithmetic_geom/notes.md`, `sources/round16_findings.md`).

## 0. Build and inventory

* Dependency: `import Contextual` only (no Mathlib, no Std, no `sorry`, no
  `admit`, no custom axiom).
* Compile: `cd proofs/lean && lake build Contextual && lake env lean Round16.lean`.
* Checker: `python3 -m pytest -q tests/test_round16_lean.py` (compiles, discovers
  every public theorem, `#check`s each qualified name and `#print axioms` on all
  public theorems; expects no `sorryAx`).
* Public theorem declarations (exact probe inventory): **45**.
* Private helper theorems: **11** (`rat_mul_le_mul`, `rat_pow_le_pow`,
  `recipSum_pos_of_pos`, `harmonic3_pos_of_pos`, `countP_or_and`,
  `countP_le_of_imp`, `caIterate_add`, `rule90_step2`, `sumFin_one`,
  `not_rankLE_matId2_zero`, `not_rankLE_matId2_one`).
* Declared structures/definitions (not counted as theorems): `PlacedAlgebra`,
  `SpectralPoint`, `tensorPow`, `schmidtA/B/C`, `euclidPrice`,
  `pairTriplePrice`, `recipSum`, `harmonic3`, `dstar`, `rectHalfPerimeter`,
  `pairLabelPrice`, `diagonalLabelPrice`, `cardSet`, `CutThreeValues`,
  `caRule90`, `caRule102`, `caRule170`, `caIterate`.
* Every declaration is kernel-checked; `#print axioms` reports only
  `propext`, `Classical.choice`, `Quot.sound` or no axioms, never `sorryAx`.

## 1. Definitions and exact scope (all in namespace `ContextualProofs.Round16`)

1. **Abstract placed-tensor algebra.** `PlacedAlgebra α` declares a restriction
   preorder `le` (reflexive/transitive), grouped tensor product `tensor`,
   block direct sum `directSum`, diagonal tensors `diag q`, monotonicity of
   `tensor`/`directSum`/`diag`, and the diagonal semiring laws
   `tensor (diag m) (diag n) = diag (m*n)`,
   `directSum (diag m) (diag n) = diag (m+n)`.  A `SpectralPoint A` is a
   rational functional `F` with `F (diag q) = q`, `0 ≤ F x`,
   restriction monotonicity `x ≤ y → F x ≤ F y`, tensor multiplicativity
   `F (x⊗y) = F x * F y` and direct-sum additivity
   `F (x⊕y) = F x + F y`.  No existence theorem for a spectral point, no
   Gaussian-elimination rank equality and no infinite-dimensional extension is
   claimed.
2. **EPR/GHZ normal form.** Counts `(eAB, eBC, eCA; g)` describe pair wires and
   a shared triple label.  Schmidt ranks are
   `schmidtA = eAB + eCA + g`, `schmidtB = eAB + eBC + g`,
   `schmidtC = eBC + eCA + g`.  `euclidPrice` assigns pair distance `d_ij` to
   each wire and half-perimeter `(dAB+dBC+dCA)/2` to the triple; `pairTriplePrice
   p c` assigns uniform pair rate `p` and triple rate `c`.
3. **Tripod algebra.** `recipSum a b c = a⁻¹ + b⁻¹ + c⁻¹`,
   `harmonic3 = (recipSum)⁻¹`, `dstar a b c = a+b+c - harmonic3 a b c`.
   The contact value `dstar 1 1 1 = 8/3` is a rational identity for this declared
   formula; contact realization in a spectral space is not formalized.
4. **Four-party/finite-set/cut baseline.** `rectHalfPerimeter = (3+4+3+4)/2`,
   pair/diagonal label prices, `cardSet` as `List.countP` over `Fin n`, and
   `CutThreeValues` with direct-sum additivity.
5. **CA on the infinite `Int` line.** Exact GF(2) Boolean rules
   `caRule90 i = f(i-1) XOR f(i+1)`, `caRule102 i = f(i) XOR f(i+1)`,
   `caRule170 i = f(i+1)` and `k`-fold `caIterate`; `Int → Bool` exact Boolean
   statements only (no finite-ring torus claim here).
6. **Rank model.** `rankLE A d` is the existing Contextual factorization model
   (`A = B * C` through `Fin d`); `Mat.id 2` is the `2×2` identity flattening
   of a binary diagonal/wire.

## 2. Public theorem inventory (exact count: 45)

**Abstract spectral price algebra (11):**
`spectral_antisymm`, `spectral_tensor_mono`,
`spectral_tensor_power_value`, `spectral_tensor_power_restrict`,
`spectral_tensor_power_mono`, `spectral_diag_restrict_le_nat`,
`spectral_diag_directSum_value`, `spectral_le_diag`, `spectral_diag_le`,
`spectral_ordinary_sum_bound`, `spectral_diag_power_bound`.

**EPR/GHZ calibration, Euclidean price and null direction (12):**
`schmidt_null_shift`, `euclid_price_schmidt_identity`,
`euclid_price_blind_null_direction`, `pair_triple_price_schmidt_identity`,
`general_null_direction_price_change`, `euclid_blindness_iff_triple_rate`,
`calibration_pair_equal_schmidt`,
`calibration_pair_equal_euclid_price_general`,
`calibration_pair_tripod_prices`, `tripod_price_schmidt_form`,
`euclid_flat_price_schmidt_form`,
`local_ranks_insufficient_for_triple_bit`.

**Tripod `D_*` algebra and boundary ratios (10):**
`dstar_unit_tripod`, `unit_tripod_euclid_defect`, `dstar_symmetric`,
`dstar_homogeneous`, `dstar_le_arm_sum`, `harmonic3_le_of_le`,
`dstar_ge_two_largest`, `omega_lower_from_tripod_bound`,
`omega_lower_from_euclid_bound`, `tripod_boundary_exponent_ratios`.

**Four-party/cut/finite-set valuation (5):**
`four_party_rectangle_price_separation`,
`no_symmetric_linear_pair_formula_four_points`,
`cardSet_valuation_identity`, `cardSet_mono`,
`cut_integral_direct_sum_obstruction`.

**Boolean CA linear/Frobenius/shift lemmas (6):**
`rule90_linear_xor`, `rule102_linear_xor`, `rule170_linear_xor`,
`rule90_squared`, `rule90_fourth`, `rule170_iterate`.

**Flattening-rank certificate (1):** `matId2_min_rank_two`.

## 3. Key exact results

* **Spectral price monotonicity.** `F` is order-preserving on declared
  restriction, multiplicative on tensor products (hence on `k`-fold tensor
  powers), additive on block direct sums, and diagonal normalization forces
  `Δ(m) ≤ Δ(n) ⇒ m ≤ n`.  The ordinary-sum bound
  `x ≤ y ⊕ z ⇒ F x ≤ F y + F z` is proved abstractly.
* **Calibration negative control.** The Euclidean price is a rational function
  of the distances and Schmidt ranks alone:
  `H = ∑_{i<j} d_ij (s_i+s_j-s_k)/2`.  Along the null direction
  `(eAB+u, eBC+u, eCA+u; g-2u)` all three Schmidt ranks are invariant and the
  Euclidean price is unchanged; more generally with triple rate `D` the price
  changes by `u(dAB+dBC+dCA−2D)`, so the direction is invisible iff
  `D = (dAB+dBC+dCA)/2`.  Rule-90 counts `(0,0,0;2t)` and Rule-102 counts
  `(t,t,t;0)` have equal Schmidt ranks `(2t,2t,2t)` and equal Euclidean price
  `t(dAB+dBC+dCA)` for every triple of distances; the tripod price at
  `p=2, c=8/3` separates them by `2t/3` (`16t/3` vs `6t`).  Local ranks alone
  do not determine the triple bit `g` (explicit `(0,0,0;2)` vs
  `(1,1,1;0)` countermodel).
* **Tripod algebra.** `D_*(1,1,1)=8/3`, Euclidean unit-leaf half-perimeter is
  `3`, defect `1/3`.  `D_*` is symmetric and homogeneous of degree 1 under
  every rational scaling; for positive arms `D_* ≤ a+b+c`; if `0<c≤a,b` then
  `D_* ≥ a+b` (two-largest-arm bound).  Conditional on a price bound
  `6Y ≤ (8/3)X`, exact rational algebra yields `(9/4)Y ≤ X`; the Euclidean
  half-perimeter rate gives `2Y ≤ X`.  Exact ratios `6/(8/3)=9/4` and `6/3=2`
  are checked.
* **Four-party and baseline separations.** On the rational `3×4` rectangle
  `W=7`, while the shared-label products `EPR_AB⊗EPR_CD` and
  `EPR_AC⊗EPR_BD` have prices `6` and `10` with the same local dimensions.
  No symmetric linear formula `W(S)=c·∑_{i<j} d_ij` holds for all four-point
  configurations: collinear `0,1,2,3` gives `10c=3`, rectangle gives `24c=7`,
  impossible.  `cardSet` satisfies the union/inter valuation identity and
  monotonicity.  A cut-integral candidate forced to take values `(2,2)` on two
  tensors and `5` on their direct sum violates direct-sum additivity.
* **Boolean CA exact lemmas.** Rule 90, 102 and 170 are XOR-linear on
  `Int → Bool`.  Rule 90 squared is `f(i−2) XOR f(i+2)` and its fourth
  iterate is `f(i−4) XOR f(i+4)` (char-2 cancellation); Rule 170 iterates are
  pure shifts `f(i+k)`.
* **Flattening certificate.** In the `rankLE` factorization model the `2×2`
  identity flattening matrix has minimal factorization rank exactly 2
  (`matId2_min_rank_two`), modelling the binary diagonal/wire flattening
  baseline.

## 4. Explicit proof gaps / what is NOT formalized

* No existence of spectral flats, CAT(0) structure, Gaussian mean-width formula
  or real-number `log₂` price is formalized; all prices are rational algebraic
  surrogates.
* No general-tensor spectral point `F_S`, no `H(T;x)=W(S) log₂ F_S(T)` for
  arbitrary tensors, and no cut-integral/log-rank theorem.
* The tripod contact value `8/3` and exponent `9/4` are conditional algebra:
  the Lean file does not prove `D(1,1,1)=8/3` from a spectral space or prove
  `ω_F ≥ 9/4`; it checks the declared rational identities and chained bounds.
* `local_ranks_insufficient_for_triple_bit` and `euclid_price_*` are finite
  normal-form algebra, not a theorem about arbitrary stabilizer/CA tensors.
* The CA lemmas are for the infinite `Int` line and the declared linear rules;
  no finite-ring boundary, nonlinear rule, or spacetime-tensor inverse theorem
  is claimed.
* `matId2_min_rank_two` is a finite `rankLE` certificate; no general
  Gaussian-elimination rank theorem, no code projection-dimension identity and
  no matroid connectivity theorem beyond the finite set valuation identity.
* Arithmetic tensor geometry / adelic comparison and the operational
  prediction/simulation/sensor baselines are out of scope and untouched.

## 5. Open questions / next steps

1. Formalize a finite-dimensional rational Gram-matrix model of the Euclidean
   mean-width law / half-perimeter identity and connect it to `SpectralPoint`
   without importing real analysis.
2. Extend `matId2_min_rank_two` to a general finite linear-code flattening
   identity (projection dimensions over GF(2)) with an explicit rank lower
   bound, or record the missing linear-algebra lemma.
3. Formalize the Rule-90 `2^k`-iterate cancellation theorem on `Int → Bool`
   and the stabilizer/CA normal form only after the general rank/spectral
   hypotheses are stated; keep 3-AP-free asymptotic extrapolation out of Lean.
4. Add a finite `JointlyConvexDiagonal`/CAT(0) rational model only if the
   source statements (currently unverified preprints) are aligned and audited.

## 6. Reproduction

From the repository root:
```bash
cd proofs/lean && lake build Contextual && lake env lean Round16.lean
cd ../.. && python3 -m pytest -q tests/test_round16_lean.py
```
The checker expects 45 public theorem declarations, compiles the file with Lean
4.37.1 core, probes every public theorem name and rejects any `sorryAx`
dependency.
