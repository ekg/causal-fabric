# Round-17 lane `lean17` — compact Mathlib-free Lean core

Owner: `round17-lean` · round 17 · wave 2 · prefix `R17LEAN-`.
Owned paths: `proofs/lean/Round17.lean`, `proofs/lean/round17/{claims.tsv,notes.md}`,
`tests/test_round17_lean.py`. `proofs/lean/lakefile.toml` is not edited (the
coordinator adds the Lake target after review).

Build environment: Lean **4.37.1** (commit `6be762c4573d467cf3159beda61a8e74cc269a36`),
Lake 5.0.0, `import Contextual` only, no Mathlib, no `sorry`, no `admit`, no
custom axioms. The file is deliberately compact (about 610 lines) and compiles
with `lake env lean Round17.lean` in seconds after `lake build Contextual`.

## 0. Build, inventory, tests

```bash
cd proofs/lean && lake build Contextual && lake env lean Round17.lean
cd ../.. && python3 -m pytest -q tests/test_round17_lean.py
```

* Public theorem declarations (exact probe inventory): **43**.
* Private helper theorems/defs: `rat_sq`, `rat_cube`,
  `cube_lt_cube_of_nonneg`, `cube_le_cube_of_nonneg_le`, `rat_sq_zero`,
  `sumFin_fin_one`, `rankLE_one_minor_zero`; structures/defs `Vec2`, `Vec3`-free
  tetra witness, `Prof2`, `Prof3`, `I3`, `Tensor2`, `Tensor3`, `gramA2`,
  `sum3`, `gramA3`, `U2b`, `Y2b`, `U3i`, `Y3i`, `scaleTensor2`,
  `MonotonePrice`, `ScalarLe`, `sliceU3`.
* Every public theorem is probed with `#check` and `#print axioms`; dependencies
  are only `propext`, `Classical.choice`, `Quot.sound` (or none), never
  `sorryAx`.
* `tests/test_round17_lean.py` checks: build, no Mathlib/Std/sorry/admit,
  exact 43-name inventory, axiom footprint, claims.tsv 9-column schema and
  coverage of all theorem names.

## 1. Public theorem inventory (exact count: 43)

**Conjecture F planar/algebraic core (15):**
`scalar_zonotope_support_identity`, `scalar_oriented_support_identity`,
`vec2_dot_sub`, `vec2_oriented_edges_sum_zero`,
`vec2_zonotope_support_translate`, `vec2_oriented_support_eq_diffbody`,
`tri345_sq_dists_int`, `tri345_half_perimeter`,
`tri345_fourier_integer_certificate`, `quad_fan_half_perimeter_cleared`,
`pentagon_fan_half_perimeter_cleared`, `conjecture_F_triangle_forcing`,
`conjecture_F_triangle_equality_iff`, `tetra_width_and_exposed_values_int`,
`tetra_facet_not_centrally_symmetric_int`.

**Finite profiles, Gram models, scalar GL prices (14):**
`profiles_d3_equal`, `profiles_d2_differ`, `gram_weight_sum_general`,
`normalized_weight_sum_one`, `d3_flat_weight_identity`, `gramA_U2_exact`,
`gramA_Y2_exact`, `gramA_U3_exact`, `gramA_Y3_exact`,
`scale_gram_homogeneous`, `scaleTensor2_comp`, `scaleTensor2_inv`,
`price_eq_of_mutual_restriction`, `price_scale_invariant`.

**Conditional price gap and slice obstruction (2):**
`conditional_price_gap`, `sliceU3_rank_one_forces_zero`.

**Wave-1 exact algebraic identities (10):**
`threshold_polynomial_24_25`, `threshold_difference_factor`,
`threshold_polynomial_ge_25`, `entropy_polynomial_factor`,
`entropy_U2_certificate`, `complete_profile_d3_multiplicities`,
`flat_spectrum_multiplicity_identity`,
`code_duality_connectivity_identity`,
`local_filter_vs_orthogonal_certificate`, `complete_labeled_partitions_four`.

## 2. What is proved (kernel-checked)

1. **Conjecture F Steps F1–F3 algebraic core.** Over `Rat`, the support
   function of the zonotope `[0,u]+[0,v]+[0,v-u]` equals the difference-body
   width support plus `w·v` (translation by `v`), and the zero-sum oriented
   edge cycle `u+(v-u)+(-v)` gives exactly the width support of `T-T`.
   These are the exact scalar case splits F1–F2.  F3 is proved as rational
   forcing: `f(T)+f(-T)=p` with both `≤ p/2` forces both equalities.
2. **Rational polygon and Fourier algebra.** Integer squared lengths
   `9,25,16` and half-perimeter `6` for `(0,0),(3,0),(0,4)`; denominator-cleared
   cos(3θ) certificate `318>300` and `282<300` (i.e. `159/25>6`, `141/25<6`);
   quadrilateral and pentagon fan half-perimeter identities after clearing the
   common factor `2`.
3. **Tetrahedral obstruction witness.** Exact integer width `4` in direction
   `(1,1,1)` and the denominator-cleared reflection witness: the reflection of
   the exposed facet vertex through the centroid is not one of the three facet
   vertices, so the exposed triangular facet is not centrally symmetric.
4. **Finite `U_2/U_3/Y_2/Y_3` models.** Explicit finite Gram matrices:
   `U_2` party-A Gram `diag(1,2)`, `Y_2` Gram `I_2`, `U_3` Gram `2I_3`, `Y_3`
   Gram `I_3`; normalized d=3 profiles equal `(1/3,1/3,1/3)` (also for the
   squared-weight `D_3` representative) while d=2 profiles differ.
5. **Scalar GL algebra and conditional prices.** `gram(c•T)=c^2 gram(T)`,
   scalar composition/inverse cancellation, mutual-restriction price equality
   for any declared monotone price, and hence conditional price invariance on
   rational scalar orbits.  A correctly scoped cubic implication
   `c^3≤27q^2 ∧ 27q^2<d^3 ⇒ c<d` is proved for nonnegative `c,d>0`.
6. **`U_3` slice obstruction.** The generic party-A slice has principal
   `2×2` minors `-c1^2, -c2^2, c0^2`; `rankLE M 1` forces `c0=c1=c2=0`.
7. **Wave-1 identities.** Exact `d=25` sufficient-inequality polynomial values
   and all-`k≥0` positivity; entropy sign factorization
   `4d^3-27(d-1)^2=(d-3)^2(4d-3)`; `U_2` `27<32` certificate; flat-spectrum
   multiplicity identity; code-duality connectivity algebra; 2×2
   orthogonal-vs-nonunitary filter certificate; 14/7 four-party labeled cuts.

## 3. What is NOT formalized (explicit scope boundaries)

* **Analytic convex geometry:** no compact convex bodies, support-function
  uniqueness, Hausdorff continuity/Lipschitz estimate, polygon squeeze,
  Riesz representation, cosine-transform injectivity, or extension from
  polygons to all compact convex bodies is formalized.  The tetrahedral
  witness does not include the general fact that every face of a zonotope is
  centrally symmetric, nor any 3D classification theorem.
* **Spectral prices / Euclidean Theorem 1.1:** no existence theorem for a
  spectral point, no real `log₂`, no Euclidean mean-width price, and no
  verification of the unverified OpenAI preprint Theorem 1.1 (`thm:main`) is
  claimed.  `conditional_price_gap` is pure conditional rational algebra on
  declared bounds; `price_scale_invariant` is conditional on a declared
  monotone price axiom.
* **`D_d` irrational amplitudes:** `D_d = sqrt(d-1)|000> + sqrt(2) sum |jjj>`
  is not representable over `Q`; Lean records the rational squared Gram
  weight `2` for `D_3` and the rational scalar scaling algebra.  The local
  `GL` equivalence `D_d ↔ Y_d` over `R/C` is not formalized in Lean (only the
  rational scalar-orbit theorem).
* **General `d`, tensor ranks, matrices:** only d=2,3 finite party-A Gram
  models are computed; no B/C party Gram computation in Lean, no general-d
  Gram theorem, no Gaussian elimination, no exact `R(U_3)` value, and no
  matrix spectral theorem.  Profile equalities are tuple equalities of
  diagonal normalized weights, not a formal spectral decomposition.
* **Stabilizer/CA/isospectral lanes:** only abstract algebraic identities
  (flat multiplicity and dual connectivity algebra) are formalized; no
  GF(2)/GF(3) code enumeration, graph-state LC classification, OA/Latin
  square construction, or infinite CA family is formalized.
* **Threshold:** `d=25` in Lean is only the first integer solution of the
  sufficient inequality `d^3>27(d-1)^2` and all integers `d≥25` satisfy it;
  the actual first tensor-price threshold is open (see diagonal/foundations
  lanes).  The Lean file does not formalize the negative scan for `2≤d≤24`.
* **Entropy:** the polynomial factor and `27<32` certificate are exact, but
  the real logarithm and von Neumann entropy are not defined in Lean.

## 4. Honest negative / conditional record

* `profiles_d2_differ` refutes `B(Y_2)=B(U_2)`: normalized `(1/2,1/2)` versus
  `(1/3,2/3)`.
* `conditional_price_gap` is intentionally conditional; it cannot be read as
  an unconditional Euclidean price separation.
* `sliceU3_rank_one_forces_zero` gives only a rank-one slice obstruction in
  the `rankLE` model; it does not establish the tensor rank of `U_3`.
* `tetra_facet_not_centrally_symmetric_int` is a rational witness of
  non-central-symmetry of one exposed facet, not a general no-go theorem
  against all 3D extension proofs.

## 5. Reproduction and claims mapping

`proofs/lean/round17/claims.tsv` has exactly the 9 required columns
(`id claim status evidence source assumptions strongest_objection owner round`)
with 15 rows, all `status=proved`, `owner=round17-lean`, `round=17`, and
evidence lists every public theorem name.  Claim 15 records the inventory and
explicit non-formalized scope.  No experimental lane manifest is created by
this lane (not an owned path).


## 3. Minimum-support-function identity formalization (remediation addition)

`support_union_min_identity` formalizes the abstract minimum-support identity
used in the convex-union valuation step: for any direction space `α` and
`Rat`-valued functions `hA hB hK hD` satisfying `hK w = max (hA w) (hB w)` and
`hD w = min (hA w) (hB w)`, one has `hA w + hB w = hK w + hD w`. This is the
exact algebraic core of `h_A+h_B=h_K+h_D`; the identification of support
functions of a convex union/intersection with pointwise max/min is stated as
the hypothesis (general compact-convex analytic geometry is not formalized).
`square_split_support_identity` verifies the concrete finite unit-square
convex-union support identity for the diagonal split in four integer
directions by `decide`. These additions close the previous Lean gap at the
algebraic-identity level while retaining the analytic scope limitation.
