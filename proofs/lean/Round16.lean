import Contextual

/-!
# Round-16 Lean core: tensor geometry, spectral prices, calibration and tripod algebra

Mathlib-free Lean 4.37.1 core for Round-16 tensor-geometry definitions and
lemmas.  All statements are exact Boolean/integer/rational finite arithmetic
over declared structures and finite types.  No Mathlib, no `sorry`, no `admit`.

Three boundaries are kept explicit and separate:

* **Abstract restriction-price algebra.**  `PlacedAlgebra` declares a
  restriction preorder, grouped tensor product, block direct sum and diagonal
  tensors; `SpectralPoint` is a rational restriction-monotone multiplicative
  functional with `F (diag q) = q`.  The lemmas are conditional on these
  declared operations.  No Gaussian-elimination rank equality or spectral-flat
  existence theorem is claimed.
* **Calibration/tripod rational algebra.**  EPR/GHZ normal-form counts, the
  Euclidean half-perimeter price identity, the null-direction blindness
  criterion, and the `D_*(a)` tripod lower-bound algebra are proved over `Rat`.
  The value `8/3` is treated as the declared tripod contact value; no
  unconditional existence of a spectral space realizing contact is claimed.
* **CA linear/Frobenius lemmas and finite-set valuation.**  Exact GF(2) Boolean
  CA one-step linearity, Rule-90 squaring/fourth power and Rule-170 shift
  iteration are proved on `Int → Bool`; finite-set cardinality valuation and a
  `2 × 2` identity-matrix factorization-rank certificate model the diagonal/wire
  flattening baseline.
-/

namespace ContextualProofs
namespace Round16

/-! ## 1. Abstract placed-tensor price algebra and spectral points -/

/-- A declared finite placed-tensor algebra: restriction preorder (`le`),
grouped tensor product (`tensor`), block direct sum (`directSum`), and
diagonal/common-label tensors (`diag q`).  No linear-algebra rank equality is
claimed by this structure; it is the minimal algebraic interface used by the
abstract price lemmas. -/
structure PlacedAlgebra (α : Type) where
  le : α → α → Prop
  le_refl : ∀ x, le x x
  le_trans : ∀ {x y z}, le x y → le y z → le x z
  tensor : α → α → α
  tensor_mono : ∀ {x x' y y'}, le x x' → le y y' → le (tensor x y) (tensor x' y')
  directSum : α → α → α
  directSum_mono : ∀ {x x' y y'}, le x x' → le y y' → le (directSum x y) (directSum x' y')
  diag : Nat → α
  diag_mono : ∀ {m n}, m ≤ n → le (diag m) (diag n)
  tensor_diag : ∀ m n, tensor (diag m) (diag n) = diag (m * n)
  directSum_diag : ∀ m n, directSum (diag m) (diag n) = diag (m + n)

/-- A rational restriction-monotone multiplicative spectral-point functional
with diagonal normalization `F (diag q) = q` and direct-sum additivity. -/
structure SpectralPoint {α : Type} (A : PlacedAlgebra α) where
  F : α → Rat
  nonneg : ∀ x, 0 ≤ F x
  diag_eq : ∀ q, F (A.diag q) = (q : Rat)
  mono : ∀ {x y}, A.le x y → F x ≤ F y
  tensor_mul : ∀ x y, F (A.tensor x y) = F x * F y
  directSum_add : ∀ x y, F (A.directSum x y) = F x + F y

/-- `k`-fold grouped tensor power; the power-0 tensor is the unit diagonal
`diag 1` (whose value is `1`). -/
def tensorPow {α : Type} (A : PlacedAlgebra α) : Nat → α → α
  | 0, _ => A.diag 1
  | k + 1, x => A.tensor (tensorPow A k x) x

private theorem rat_mul_le_mul {a b c d : Rat} (hab : a ≤ b) (hcd : c ≤ d)
    (hb : 0 ≤ b) (hc : 0 ≤ c) : a * c ≤ b * d := by
  have h1 : a * c ≤ b * c := Rat.mul_le_mul_of_nonneg_right hab hc
  have h2 : b * c ≤ b * d := Rat.mul_le_mul_of_nonneg_left hcd hb
  exact Rat.le_trans h1 h2

private theorem rat_pow_le_pow {a b : Rat} (hab : a ≤ b) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    ∀ k : Nat, a ^ k ≤ b ^ k
  | 0 => by simp
  | k + 1 => by
      rw [Rat.pow_succ, Rat.pow_succ]
      exact rat_mul_le_mul (rat_pow_le_pow hab ha hb k) hab (Rat.pow_nonneg hb) ha

theorem spectral_antisymm {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x y : α} (hxy : A.le x y) (hyx : A.le y x) : P.F x = P.F y :=
  Rat.le_antisymm (P.mono hxy) (P.mono hyx)

theorem spectral_tensor_mono {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x x' y y' : α} (hxx : A.le x x') (hyy : A.le y y') :
    P.F (A.tensor x y) ≤ P.F (A.tensor x' y') := by
  rw [P.tensor_mul, P.tensor_mul]
  exact rat_mul_le_mul (P.mono hxx) (P.mono hyy) (P.nonneg x') (P.nonneg y)

theorem spectral_tensor_power_value {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    (k : Nat) (x : α) : P.F (tensorPow A k x) = (P.F x) ^ k := by
  induction k with
  | zero => simp [tensorPow, P.diag_eq]
  | succ k ih =>
      rw [tensorPow, P.tensor_mul, ih, Rat.pow_succ]

theorem spectral_tensor_power_restrict {α : Type} {A : PlacedAlgebra α}
    {x y : α} (h : A.le x y) : ∀ k : Nat, A.le (tensorPow A k x) (tensorPow A k y)
  | 0 => A.le_refl (A.diag 1)
  | k + 1 => A.tensor_mono (spectral_tensor_power_restrict h k) h

theorem spectral_tensor_power_mono {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x y : α} (h : A.le x y) (k : Nat) :
    (P.F x) ^ k ≤ (P.F y) ^ k :=
  rat_pow_le_pow (P.mono h) (P.nonneg x) (P.nonneg y) k

theorem spectral_diag_restrict_le_nat {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {m n : Nat} (h : A.le (A.diag m) (A.diag n)) : m ≤ n := by
  have hr : (m : Rat) ≤ (n : Rat) := by
    have := P.mono h
    rw [P.diag_eq, P.diag_eq] at this
    exact this
  exact Rat.natCast_le_natCast.mp hr

theorem spectral_diag_directSum_value {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    (m n : Nat) : P.F (A.directSum (A.diag m) (A.diag n)) = ((m + n : Nat) : Rat) := by
  rw [A.directSum_diag, P.diag_eq]

theorem spectral_le_diag {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x : α} {n : Nat} (h : A.le x (A.diag n)) : P.F x ≤ (n : Rat) := by
  have := P.mono h
  rwa [P.diag_eq] at this

theorem spectral_diag_le {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x : α} {m : Nat} (h : A.le (A.diag m) x) : (m : Rat) ≤ P.F x := by
  have := P.mono h
  rwa [P.diag_eq] at this

theorem spectral_ordinary_sum_bound {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {x y z : α} (h : A.le x (A.directSum y z)) : P.F x ≤ P.F y + P.F z := by
  have := P.mono h
  rwa [P.directSum_add] at this

theorem spectral_diag_power_bound {α : Type} {A : PlacedAlgebra α} (P : SpectralPoint A)
    {q : Nat} {x : α} (h : A.le (A.diag q) x) (k : Nat) :
    ((q : Rat) ^ k) ≤ (P.F x) ^ k := by
  have hle : (q : Rat) ≤ P.F x := spectral_diag_le P h
  exact rat_pow_le_pow hle Rat.natCast_nonneg (P.nonneg x) k

/-! ## 2. EPR/GHZ normal forms, Euclidean price and null direction -/

/-- Local Schmidt rank at party A (log2 of the local flattening rank), in
normal-form count coordinates `(e_AB, e_BC, e_CA; g)`. -/
def schmidtA (eAB : Rat) (_eBC : Rat) (eCA g : Rat) : Rat := eAB + eCA + g

/-- Local Schmidt rank at party B. -/
def schmidtB (eAB eBC : Rat) (_eCA : Rat) (g : Rat) : Rat := eAB + eBC + g

/-- Local Schmidt rank at party C. -/
def schmidtC (_eAB : Rat) (eBC eCA g : Rat) : Rat := eBC + eCA + g

/-- Declared Euclidean price of the tripartite normal form on a placement with
pairwise distances `dAB, dBC, dCA`: wires cost their distance and the shared
triple label costs the planar half-perimeter. -/
def euclidPrice (dAB dBC dCA eAB eBC eCA g : Rat) : Rat :=
  dAB * eAB + dBC * eBC + dCA * eCA + g * ((dAB + dBC + dCA) / 2)

/-- Declared pair/triple price with uniform pair rate `p` and shared-triple rate
`c`. -/
def pairTriplePrice (p c eAB eBC eCA g : Rat) : Rat :=
  p * (eAB + eBC + eCA) + c * g

theorem schmidt_null_shift (eAB eBC eCA g u : Rat) :
    schmidtA (eAB + u) (eBC + u) (eCA + u) (g - 2 * u) = schmidtA eAB eBC eCA g ∧
    schmidtB (eAB + u) (eBC + u) (eCA + u) (g - 2 * u) = schmidtB eAB eBC eCA g ∧
    schmidtC (eAB + u) (eBC + u) (eCA + u) (g - 2 * u) = schmidtC eAB eBC eCA g := by
  simp [schmidtA, schmidtB, schmidtC]
  grind

theorem euclid_price_schmidt_identity (dAB dBC dCA eAB eBC eCA g : Rat) :
    euclidPrice dAB dBC dCA eAB eBC eCA g =
      dAB * (schmidtA eAB eBC eCA g + schmidtB eAB eBC eCA g - schmidtC eAB eBC eCA g) / 2 +
      dBC * (schmidtB eAB eBC eCA g + schmidtC eAB eBC eCA g - schmidtA eAB eBC eCA g) / 2 +
      dCA * (schmidtC eAB eBC eCA g + schmidtA eAB eBC eCA g - schmidtB eAB eBC eCA g) / 2 := by
  simp [euclidPrice, schmidtA, schmidtB, schmidtC, Rat.div_def]
  grind

theorem euclid_price_blind_null_direction (dAB dBC dCA eAB eBC eCA g u : Rat) :
    euclidPrice dAB dBC dCA (eAB + u) (eBC + u) (eCA + u) (g - 2 * u) =
      euclidPrice dAB dBC dCA eAB eBC eCA g := by
  simp [euclidPrice, Rat.div_def]
  grind

theorem pair_triple_price_schmidt_identity (p c eAB eBC eCA g : Rat) :
    pairTriplePrice p c eAB eBC eCA g =
      (p / 2) * (schmidtA eAB eBC eCA g + schmidtB eAB eBC eCA g + schmidtC eAB eBC eCA g) +
      (c - 3 * p / 2) * g := by
  simp [pairTriplePrice, schmidtA, schmidtB, schmidtC, Rat.div_def]
  grind

theorem general_null_direction_price_change (p c eAB eBC eCA g u : Rat) :
    pairTriplePrice p c (eAB + u) (eBC + u) (eCA + u) (g - 2 * u) -
      pairTriplePrice p c eAB eBC eCA g = u * (3 * p - 2 * c) := by
  simp [pairTriplePrice]
  grind

theorem euclid_blindness_iff_triple_rate (dAB dBC dCA D eAB eBC eCA g u : Rat) (hu : u ≠ 0) :
    (dAB * (eAB + u) + dBC * (eBC + u) + dCA * (eCA + u) + D * (g - 2 * u) =
      dAB * eAB + dBC * eBC + dCA * eCA + D * g) ↔
      D = (dAB + dBC + dCA) / 2 := by
  have hdiff : dAB * (eAB + u) + dBC * (eBC + u) + dCA * (eCA + u) + D * (g - 2 * u) -
      (dAB * eAB + dBC * eBC + dCA * eCA + D * g) = u * (dAB + dBC + dCA - 2 * D) := by
    grind
  constructor
  · intro h
    have hz : u * (dAB + dBC + dCA - 2 * D) = 0 := by
      rw [← hdiff]
      rw [h]
      exact Rat.sub_self
    rcases (Rat.mul_eq_zero).1 hz with h0 | h0
    · exact absurd h0 hu
    · simp [Rat.div_def]
      grind
  · intro hD
    rw [hD]
    simp [Rat.div_def]
    grind

theorem calibration_pair_equal_schmidt (t : Rat) :
    schmidtA 0 0 0 (2 * t) = 2 * t ∧ schmidtB 0 0 0 (2 * t) = 2 * t ∧
    schmidtC 0 0 0 (2 * t) = 2 * t ∧
    schmidtA t t t 0 = 2 * t ∧ schmidtB t t t 0 = 2 * t ∧
    schmidtC t t t 0 = 2 * t := by
  simp [schmidtA, schmidtB, schmidtC]
  grind

theorem calibration_pair_equal_euclid_price_general (dAB dBC dCA t : Rat) :
    euclidPrice dAB dBC dCA 0 0 0 (2 * t) =
      euclidPrice dAB dBC dCA t t t 0 ∧
    euclidPrice dAB dBC dCA 0 0 0 (2 * t) = t * (dAB + dBC + dCA) := by
  simp [euclidPrice, Rat.div_def]
  grind

theorem calibration_pair_tripod_prices (t : Rat) :
    pairTriplePrice 2 (8 / 3) 0 0 0 (2 * t) = 16 * t / 3 ∧
    pairTriplePrice 2 (8 / 3) t t t 0 = 6 * t ∧
    pairTriplePrice 2 (8 / 3) t t t 0 - pairTriplePrice 2 (8 / 3) 0 0 0 (2 * t) = 2 * t / 3 := by
  simp [pairTriplePrice, Rat.div_def]
  constructor
  · grind
  constructor
  · grind
  grind

theorem tripod_price_schmidt_form (eAB eBC eCA g : Rat) :
    pairTriplePrice 2 (8 / 3) eAB eBC eCA g =
      schmidtA eAB eBC eCA g + schmidtB eAB eBC eCA g + schmidtC eAB eBC eCA g - g / 3 := by
  simp [pairTriplePrice, schmidtA, schmidtB, schmidtC, Rat.div_def]
  grind

theorem euclid_flat_price_schmidt_form (eAB eBC eCA g : Rat) :
    pairTriplePrice 2 3 eAB eBC eCA g =
      schmidtA eAB eBC eCA g + schmidtB eAB eBC eCA g + schmidtC eAB eBC eCA g := by
  simp [pairTriplePrice, schmidtA, schmidtB, schmidtC]
  grind

theorem local_ranks_insufficient_for_triple_bit :
    ∃ eAB eBC eCA g eAB' eBC' eCA' g' : Rat,
      schmidtA eAB eBC eCA g = 2 ∧ schmidtB eAB eBC eCA g = 2 ∧
      schmidtC eAB eBC eCA g = 2 ∧
      schmidtA eAB' eBC' eCA' g' = 2 ∧ schmidtB eAB' eBC' eCA' g' = 2 ∧
      schmidtC eAB' eBC' eCA' g' = 2 ∧ g ≠ g' := by
  refine ⟨0, 0, 0, 2, 1, 1, 1, 0, ?_⟩
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [schmidtA, schmidtB, schmidtC] <;> try grind <;> decide

/-! ## 3. Tripod `D_*(a)` algebra and boundary ratios -/

/-- Reciprocal arm sum. -/
def recipSum (a b c : Rat) : Rat := a⁻¹ + b⁻¹ + c⁻¹

/-- Harmonic arm term `(1/a + 1/b + 1/c)^{-1}`. -/
def harmonic3 (a b c : Rat) : Rat := (recipSum a b c)⁻¹

/-- Declared tripod lower-bound functional
`D_*(a) = a_1 + a_2 + a_3 - (1/a_1 + 1/a_2 + 1/a_3)^{-1}`. -/
def dstar (a b c : Rat) : Rat := a + b + c - harmonic3 a b c

theorem dstar_unit_tripod : dstar 1 1 1 = 8 / 3 := by
  simp [dstar, harmonic3, recipSum, Rat.div_def]
  grind

theorem unit_tripod_euclid_defect :
    dstar 1 1 1 = 3 - 1 / 3 ∧ (3 : Rat) - dstar 1 1 1 = 1 / 3 ∧ dstar 1 1 1 < 3 := by
  have h1 : dstar 1 1 1 = 8 / 3 := dstar_unit_tripod
  rw [h1]
  refine ⟨?_, ?_, ?_⟩
  · simp [Rat.div_def]; grind
  · simp [Rat.div_def]; grind
  · simp [Rat.div_def]; grind

theorem dstar_symmetric (a b c : Rat) :
    dstar a b c = dstar b a c ∧ dstar a b c = dstar a c b := by
  simp [dstar, harmonic3, recipSum]
  constructor
  · grind
  · grind

private theorem recipSum_pos_of_pos (a b c : Rat) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    0 < recipSum a b c := by
  have h1 : 0 < a⁻¹ := Rat.inv_pos.2 ha
  have h2 : 0 < b⁻¹ := Rat.inv_pos.2 hb
  have h3 : 0 < c⁻¹ := Rat.inv_pos.2 hc
  simp [recipSum]
  rw [Rat.lt_iff_sub_pos] at *
  grind

private theorem harmonic3_pos_of_pos (a b c : Rat) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    0 < harmonic3 a b c := by
  exact Rat.inv_pos.2 (recipSum_pos_of_pos a b c ha hb hc)

theorem dstar_homogeneous (a b c t : Rat) :
    dstar (t * a) (t * b) (t * c) = t * dstar a b c := by
  have hrec : recipSum (t * a) (t * b) (t * c) = t⁻¹ * recipSum a b c := by
    simp [recipSum, Rat.inv_mul_rev]
    grind
  have hH : harmonic3 (t * a) (t * b) (t * c) = t * harmonic3 a b c := by
    simp [harmonic3, hrec]
    rw [Rat.inv_mul_rev, Rat.inv_inv, Rat.mul_comm]
  simp [dstar, hH]
  grind

theorem dstar_le_arm_sum (a b c : Rat) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    dstar a b c ≤ a + b + c := by
  have hHpos : 0 < harmonic3 a b c := harmonic3_pos_of_pos a b c ha hb hc
  rw [dstar]
  have hlt : a + b + c - harmonic3 a b c < a + b + c := by
    rw [Rat.lt_iff_sub_pos]
    have heq : a + b + c - (a + b + c - harmonic3 a b c) = harmonic3 a b c := by
      grind
    rw [heq]
    exact hHpos
  exact Rat.le_of_lt hlt

theorem harmonic3_le_of_le (a b c : Rat) (hc : 0 < c) (hca : c ≤ a) (hcb : c ≤ b) :
    harmonic3 a b c ≤ c := by
  have ha : 0 < a := by
    rw [Rat.lt_iff_sub_pos] at *
    grind
  have hb : 0 < b := by
    rw [Rat.lt_iff_sub_pos] at *
    grind
  have hSpos : 0 < recipSum a b c := recipSum_pos_of_pos a b c ha hb hc
  have hca_nonneg : 0 ≤ c * a⁻¹ :=
    Rat.mul_nonneg (Rat.le_of_lt hc) (Rat.le_of_lt (Rat.inv_pos.2 ha))
  have hcb_nonneg : 0 ≤ c * b⁻¹ :=
    Rat.mul_nonneg (Rat.le_of_lt hc) (Rat.le_of_lt (Rat.inv_pos.2 hb))
  have hcc : c * c⁻¹ = 1 := Rat.mul_inv_cancel c (Rat.ne_of_gt hc)
  have hprod : 0 ≤ c * recipSum a b c - 1 := by
    have heq : c * recipSum a b c - 1 = c * a⁻¹ + c * b⁻¹ := by
      simp [recipSum]
      rw [Rat.mul_add, Rat.mul_add, hcc]
      grind
    rw [heq]
    exact Rat.add_nonneg hca_nonneg hcb_nonneg
  have hSne : recipSum a b c ≠ 0 := Rat.ne_of_gt hSpos
  have hmul : (c - harmonic3 a b c) * recipSum a b c = c * recipSum a b c - 1 := by
    have hHS : harmonic3 a b c * recipSum a b c = 1 := by
      simp [harmonic3]
      exact Rat.inv_mul_cancel (recipSum a b c) hSne
    rw [Rat.sub_eq_add_neg, Rat.add_mul, Rat.neg_mul, hHS]
    grind
  have hle_mul : (0 : Rat) * recipSum a b c ≤ (c - harmonic3 a b c) * recipSum a b c := by
    rw [hmul, Rat.zero_mul]
    exact hprod
  have hnonneg : 0 ≤ c - harmonic3 a b c :=
    Rat.le_of_mul_le_mul_right hle_mul hSpos
  exact (Rat.le_iff_sub_nonneg (harmonic3 a b c) c).2 hnonneg

theorem dstar_ge_two_largest (a b c : Rat) (hc : 0 < c) (hca : c ≤ a) (hcb : c ≤ b) :
    a + b ≤ dstar a b c := by
  have hH := harmonic3_le_of_le a b c hc hca hcb
  have h0 : 0 ≤ dstar a b c - (a + b) := by
    rw [dstar]
    have heq : a + b + c - harmonic3 a b c - (a + b) = c - harmonic3 a b c := by
      grind
    rw [heq]
    exact (Rat.le_iff_sub_nonneg (harmonic3 a b c) c).1 hH
  exact (Rat.le_iff_sub_nonneg (a + b) (dstar a b c)).2 h0

theorem omega_lower_from_tripod_bound (X Y : Rat) (h : 6 * Y ≤ (8 / 3) * X) :
    (9 / 4) * Y ≤ X := by
  simp [Rat.div_def] at h ⊢
  grind

theorem omega_lower_from_euclid_bound (X Y : Rat) (h : 6 * Y ≤ 3 * X) :
    2 * Y ≤ X := by
  grind

theorem tripod_boundary_exponent_ratios :
    (6 : Rat) / (8 / 3) = 9 / 4 ∧ (6 : Rat) / 3 = 2 ∧ (2 : Rat) < 9 / 4 := by
  refine ⟨?_, ?_, ?_⟩
  · simp [Rat.div_def]; grind
  · simp [Rat.div_def]; grind
  · rw [Rat.lt_iff_sub_pos]
    simp [Rat.div_def]
    grind

/-! ## 4. Four-party separation, finite-set valuation and cut obstruction -/

/-- Half-perimeter of the rational `3 × 4` rectangle with vertices
`(0,0),(3,0),(3,4),(0,4)`: `(3 + 4 + 3 + 4) / 2 = 7`. -/
def rectHalfPerimeter : Rat := (3 + 4 + 3 + 4) / 2

/-- Price of a pair-wire label of edge length `edgeLength` and logarithmic
dimension `dimLog`. -/
def pairLabelPrice (edgeLength dimLog : Rat) : Rat := edgeLength * dimLog

/-- Price of a shared-label tensor of mean width `W` and logarithmic dimension
`dimLog`. -/
def diagonalLabelPrice (W dimLog : Rat) : Rat := W * dimLog

theorem four_party_rectangle_price_separation :
    rectHalfPerimeter = 7 ∧
    diagonalLabelPrice rectHalfPerimeter 1 = 7 ∧
    pairLabelPrice 3 1 + pairLabelPrice 3 1 = 6 ∧
    pairLabelPrice 5 1 + pairLabelPrice 5 1 = 10 ∧
    (6 : Rat) ≠ 7 ∧ (10 : Rat) ≠ 6 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [rectHalfPerimeter, diagonalLabelPrice, pairLabelPrice, Rat.div_def] <;>
    try grind <;> decide

theorem no_symmetric_linear_pair_formula_four_points :
    ¬ ∃ c : Rat, c * 10 = 3 ∧ c * 24 = 7 := by
  rintro ⟨c, h1, h2⟩
  grind

/-- Cardinality of a declared finite Boolean subset of `Fin n`. -/
def cardSet {n : Nat} (S : Fin n → Bool) : Nat :=
  List.countP (fun i => S i) (List.finRange n)

private theorem countP_or_and {α : Type} (l : List α) (p q : α → Bool) :
    l.countP (fun x => p x || q x) + l.countP (fun x => p x && q x) =
      l.countP p + l.countP q := by
  induction l with
  | nil => simp
  | cons a as ih =>
      cases hp : p a <;> cases hq : q a <;> simp [hp, hq] <;> omega

theorem cardSet_valuation_identity {n : Nat} (S T : Fin n → Bool) :
    cardSet (fun i => S i || T i) + cardSet (fun i => S i && T i) =
      cardSet S + cardSet T := by
  exact countP_or_and (List.finRange n) S T

private theorem countP_le_of_imp {α : Type} (l : List α) (p q : α → Bool)
    (h : ∀ x, x ∈ l → p x = true → q x = true) : l.countP p ≤ l.countP q := by
  induction l with
  | nil => simp
  | cons a as ih =>
      have ih' := ih (fun x hx => h x (by simp [hx]))
      by_cases hp : p a = true
      · have hq : q a = true := h a (by simp) hp
        simp [hp, hq]
        exact ih'
      · have hpf : p a = false := by cases hpa : p a <;> simp_all
        cases hq : q a <;> simp [hpf, hq] <;> omega

theorem cardSet_mono {n : Nat} {S T : Fin n → Bool}
    (h : ∀ i, S i = true → T i = true) : cardSet S ≤ cardSet T :=
  countP_le_of_imp (List.finRange n) S T (fun x _ hx => h x hx)

/-- Declared finite candidate values for a cut-integral-type functional on two
tensors and their block direct sum, together with direct-sum additivity. -/
structure CutThreeValues where
  valSingle : Rat
  valPair : Rat
  valSum : Rat
  additive : valSum = valSingle + valPair

theorem cut_integral_direct_sum_obstruction :
    ¬ ∃ cv : CutThreeValues, cv.valSingle = 2 ∧ cv.valPair = 2 ∧ cv.valSum = 5 := by
  rintro ⟨cv, h1, h2, h3⟩
  have hadd := cv.additive
  rw [h1, h2, h3] at hadd
  grind

/-! ## 5. Exact Boolean CA linear maps, Rule-90 squaring and Rule-170 shift -/

/-- Rule 90 on the infinite `Int`-indexed line: `y_i = x_{i-1} XOR x_{i+1}`. -/
def caRule90 (f : Int → Bool) : Int → Bool := fun i => f (i - 1) ^^ f (i + 1)

/-- Rule 102 on the infinite `Int`-indexed line: `y_i = x_i XOR x_{i+1}`. -/
def caRule102 (f : Int → Bool) : Int → Bool := fun i => f i ^^ f (i + 1)

/-- Rule 170 on the infinite `Int`-indexed line: `y_i = x_{i+1}`. -/
def caRule170 (f : Int → Bool) : Int → Bool := fun i => f (i + 1)

/-- `k`-fold iteration of a CA update map. -/
def caIterate (F : (Int → Bool) → (Int → Bool)) : Nat → (Int → Bool) → (Int → Bool)
  | 0, f => f
  | k + 1, f => F (caIterate F k f)

private theorem caIterate_add (F : (Int → Bool) → (Int → Bool)) (a b : Nat)
    (f : Int → Bool) :
    caIterate F (a + b) f = caIterate F b (caIterate F a f) := by
  induction b with
  | zero => simp [caIterate]
  | succ b ih =>
      rw [Nat.add_succ, caIterate, ih, caIterate]

theorem rule90_linear_xor (f g : Int → Bool) (i : Int) :
    caRule90 (fun j => f j ^^ g j) i = (caRule90 f i ^^ caRule90 g i) := by
  simp [caRule90]
  cases f (i - 1) <;> cases f (i + 1) <;> cases g (i - 1) <;> cases g (i + 1) <;> decide

theorem rule102_linear_xor (f g : Int → Bool) (i : Int) :
    caRule102 (fun j => f j ^^ g j) i = (caRule102 f i ^^ caRule102 g i) := by
  simp [caRule102]
  cases f i <;> cases f (i + 1) <;> cases g i <;> cases g (i + 1) <;> decide

theorem rule170_linear_xor (f g : Int → Bool) (i : Int) :
    caRule170 (fun j => f j ^^ g j) i = (caRule170 f i ^^ caRule170 g i) := by
  rfl

theorem rule90_squared (f : Int → Bool) (i : Int) :
    caRule90 (caRule90 f) i = (f (i - 2) ^^ f (i + 2)) := by
  have h1 : i - 1 - 1 = i - 2 := by omega
  have h2 : i - 1 + 1 = i := by omega
  have h3 : i + 1 - 1 = i := by omega
  have h4 : i + 1 + 1 = i + 2 := by omega
  simp [caRule90, h1, h2, h3, h4]

private theorem rule90_step2 (f : Int → Bool) (i : Int) :
    caIterate caRule90 2 f i = (f (i - 2) ^^ f (i + 2)) := by
  have h : caIterate caRule90 2 f = caRule90 (caRule90 f) := rfl
  rw [h]
  exact rule90_squared f i

theorem rule90_fourth (f : Int → Bool) (i : Int) :
    caIterate caRule90 4 f i = (f (i - 4) ^^ f (i + 4)) := by
  rw [show (4 : Nat) = 2 + 2 by decide, caIterate_add]
  rw [rule90_step2 (caIterate caRule90 2 f) i]
  rw [rule90_step2 f (i - 2), rule90_step2 f (i + 2)]
  have h1 : i - 2 - 2 = i - 4 := by omega
  have h2 : i - 2 + 2 = i := by omega
  have h3 : i + 2 - 2 = i := by omega
  have h4 : i + 2 + 2 = i + 4 := by omega
  rw [h1, h2, h3, h4]
  cases f (i - 4) <;> cases f i <;> cases f (i + 4) <;> decide

theorem rule170_iterate (f : Int → Bool) (k : Nat) (i : Int) :
    caIterate caRule170 k f i = f (i + (k : Int)) := by
  induction k generalizing i with
  | zero => simp [caIterate]
  | succ k ih =>
      rw [caIterate, caRule170, ih]
      congr 1
      omega

/-! ## 6. Finite diagonal/wire flattening rank certificate in the `rankLE` model -/

private theorem sumFin_one (f : Fin 1 → Rat) : sumFin f = f 0 := by
  unfold sumFin
  rw [show List.finRange 1 = [0] by decide]
  simp [Rat.add_zero]

private theorem not_rankLE_matId2_zero : ¬ rankLE (Mat.id 2) 0 := by
  rintro ⟨B, C, hBC⟩
  have h00 := congrFun (congrFun hBC 0) 0
  simp [Mat.id, Mat.comp, sumFin_fin_zero] at h00

private theorem not_rankLE_matId2_one : ¬ rankLE (Mat.id 2) 1 := by
  rintro ⟨B, C, hBC⟩
  have h00 := congrFun (congrFun hBC 0) 0
  have h01 := congrFun (congrFun hBC 0) 1
  have h11 := congrFun (congrFun hBC 1) 1
  simp [Mat.id, Mat.comp, sumFin_one] at h00 h01 h11
  have hB00 : B 0 0 ≠ 0 := by
    intro hz
    rw [hz, Rat.zero_mul] at h00
    exact (by decide : (1 : Rat) ≠ 0) h00
  have hC01 : C 0 1 ≠ 0 := by
    intro hz
    rw [hz, Rat.mul_zero] at h11
    exact (by decide : (1 : Rat) ≠ 0) h11
  have hprod : B 0 0 * C 0 1 ≠ 0 := by
    intro hz
    rcases (Rat.mul_eq_zero).1 hz with h1 | h2
    · exact hB00 h1
    · exact hC01 h2
  rw [h01] at hprod
  exact hprod rfl

/-- The `2 × 2` identity flattening matrix (the binary diagonal/wire flattening)
has factorization rank exactly `2` in the `rankLE` model. -/
theorem matId2_min_rank_two : IsMinimalRank (Mat.id 2) 2 := by
  constructor
  · exact rankLE_self (Mat.id 2)
  · intro e he
    cases e with
    | zero => exact absurd he not_rankLE_matId2_zero
    | succ e' =>
        cases e' with
        | zero => exact absurd he not_rankLE_matId2_one
        | succ e'' => omega

end Round16
end ContextualProofs
