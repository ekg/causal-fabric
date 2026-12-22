import Contextual

/-!
# Round-10 QCA / causality / relativity / amplitude core

Mathlib-free Lean 4.37.1 core for Round-10 lemmas.  The file develops:

* finite-support propagation on 1D and 2D integer grids for local radius-`r`
  masks (`stepSupport1_subset_cone`, `evolveSupport1_subset_cone`,
  `stepSupport2_subset_cone2`, `evolveSupport2_subset_cone2`);
* the causal-influence preorder induced by the cone predicate
  (`causalInfluences_refl`, `causalInfluences_trans`,
  `causalInfluences_preorder`, `causalInfluences_zero_iff`);
* rational discrete boosts on null coordinates, cone-class preservation and
  group laws, plus the exact integral-Lorentz obstruction on `Int^2`
  (`boost_*`, `integral_lorentz_*`);
* finite rational orthogonal matrices and Born weights for finite diagonal
  POVMs (`orthogonal_*`, `bornWeight_*`), plus a Gaussian-rational phase
  unitary (`gaussPhase2_preserves_normSq`);
* GF(2) additive-CA squaring and the two-dimensional symplectic transvection
  (`linCA_*`, `transvection2_*`);
* finite bipartite no-signaling under local unitaries
  (`localUnitary_marginalB_invariant`,
  `localUnitary_totalNormB_invariant`,
  `localUnitaryB_marginalA_invariant`).

No Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round10

/-! ## Local support propagation on finite integer grids -/

/-- A 1D local mask has radius `r`: every translation it can apply is within
`r` lattice sites of the origin. -/
def IsRadiusMask1 (r : Nat) (mask : Int → Bool) : Prop :=
  ∀ d : Int, mask d = true → d.natAbs ≤ r

/-- One step of local support evolution with a declared mask: a target `y`
is in the support if some source `x` is in the support and the mask allows a
translation `d` with `y = x + d`. -/
def stepSupport1 (mask : Int → Bool) (S : Int → Prop) : Int → Prop :=
  fun y => ∃ x : Int, S x ∧ ∃ d : Int, mask d = true ∧ y = x + d

/-- `t`-fold evolution of support under a fixed mask. -/
def evolveSupport1 (mask : Int → Bool) : Nat → (Int → Prop) → (Int → Prop)
  | 0, S => S
  | t + 1, S => stepSupport1 mask (evolveSupport1 mask t S)

/-- Radius-`r * t` forward cone of a support predicate. -/
def cone1 (r t : Nat) (S : Int → Prop) : Int → Prop :=
  fun y => ∃ x : Int, S x ∧ (y - x).natAbs ≤ r * t

/-- One local radius-`r` step preserves inclusion in the radius-`r*(t+1)`
cone. -/
theorem stepSupport1_subset_cone {r t : Nat} {mask : Int → Bool}
    (hr : IsRadiusMask1 r mask) {S : Int → Prop} {y : Int} :
    stepSupport1 mask (cone1 r t S) y → cone1 r (t + 1) S y := by
  intro hy
  rcases hy with ⟨x, hx, d, hd, rfl⟩
  rcases hx with ⟨z, hz, hzx⟩
  refine ⟨z, hz, ?_⟩
  have hd_le : d.natAbs ≤ r := hr d hd
  have htri : (x + d - z).natAbs ≤ (x - z).natAbs + d.natAbs := by
    have h : x + d - z = (x - z) + d := by omega
    rw [h]
    exact Int.natAbs_add_le (x - z) d
  have hsum : (x - z).natAbs + d.natAbs ≤ r * t + r :=
    Nat.add_le_add hzx hd_le
  have hsum' : (x - z).natAbs + d.natAbs ≤ r * (t + 1) := by
    rw [Nat.mul_succ]
    exact hsum
  exact Nat.le_trans htri hsum'

/-- Finite-support propagation on the 1D integer grid: after `t` steps of a
local radius-`r` mask, every supported site lies in the `r*t` cone of the
initial support. -/
theorem evolveSupport1_subset_cone {r : Nat} {mask : Int → Bool}
    (hr : IsRadiusMask1 r mask) (S : Int → Prop) :
    ∀ t y, evolveSupport1 mask t S y → cone1 r t S y := by
  intro t
  induction t with
  | zero =>
      intro y hy
      exact ⟨y, hy, by simp⟩
  | succ t ih =>
      intro y hy
      have hcone : stepSupport1 mask (cone1 r t S) y := by
        rcases hy with ⟨x, hx, d, hd, rfl⟩
        exact ⟨x, ih x hx, d, hd, rfl⟩
      exact stepSupport1_subset_cone hr hcone

/-- A 2D local mask has radius `r` in the coordinatewise (L-infinity) norm. -/
def IsRadiusMask2 (r : Nat) (mask : Int × Int → Bool) : Prop :=
  ∀ d : Int × Int, mask d = true →
    d.1.natAbs ≤ r ∧ d.2.natAbs ≤ r

/-- One step of local support evolution on the 2D integer grid. -/
def stepSupport2 (mask : Int × Int → Bool)
    (S : Int × Int → Prop) : Int × Int → Prop :=
  fun y => ∃ x : Int × Int, S x ∧
    ∃ d : Int × Int, mask d = true ∧ y = (x.1 + d.1, x.2 + d.2)

/-- `t`-fold evolution of support on the 2D integer grid. -/
def evolveSupport2 (mask : Int × Int → Bool) :
    Nat → (Int × Int → Prop) → (Int × Int → Prop)
  | 0, S => S
  | t + 1, S => stepSupport2 mask (evolveSupport2 mask t S)

/-- L-infinity forward cone of a 2D support predicate. -/
def cone2 (r t : Nat) (S : Int × Int → Prop) : Int × Int → Prop :=
  fun y => ∃ x : Int × Int, S x ∧
    Nat.max (y.1 - x.1).natAbs (y.2 - x.2).natAbs ≤ r * t

private theorem stepSupport2_subset_cone2_coord
    {r t : Nat} {mask : Int × Int → Bool} (hr : IsRadiusMask2 r mask)
    {S : Int × Int → Prop} {y x d : Int × Int}
    (hcone : cone2 r t S x) (hmask : mask d = true)
    (hy : y = (x.1 + d.1, x.2 + d.2)) :
    cone2 r (t + 1) S y := by
  rcases hcone with ⟨z, hz, hxz⟩
  have hx1 : (x.1 - z.1).natAbs ≤ r * t :=
    Nat.le_trans (Nat.le_max_left _ _) hxz
  have hx2 : (x.2 - z.2).natAbs ≤ r * t :=
    Nat.le_trans (Nat.le_max_right _ _) hxz
  have hd := hr d hmask
  have hd1 : d.1.natAbs ≤ r := hd.1
  have hd2 : d.2.natAbs ≤ r := hd.2
  have htri1 : (y.1 - z.1).natAbs ≤ (x.1 - z.1).natAbs + d.1.natAbs := by
    have h : y.1 - z.1 = (x.1 - z.1) + d.1 := by rw [hy]; omega
    rw [h]
    exact Int.natAbs_add_le (x.1 - z.1) d.1
  have htri2 : (y.2 - z.2).natAbs ≤ (x.2 - z.2).natAbs + d.2.natAbs := by
    have h : y.2 - z.2 = (x.2 - z.2) + d.2 := by rw [hy]; omega
    rw [h]
    exact Int.natAbs_add_le (x.2 - z.2) d.2
  have hsum1 : (x.1 - z.1).natAbs + d.1.natAbs ≤ r * t + r :=
    Nat.add_le_add hx1 hd1
  have hsum2 : (x.2 - z.2).natAbs + d.2.natAbs ≤ r * t + r :=
    Nat.add_le_add hx2 hd2
  have hsum1' : (x.1 - z.1).natAbs + d.1.natAbs ≤ r * (t + 1) := by
    rw [Nat.mul_succ]
    exact hsum1
  have hsum2' : (x.2 - z.2).natAbs + d.2.natAbs ≤ r * (t + 1) := by
    rw [Nat.mul_succ]
    exact hsum2
  have h1 : (y.1 - z.1).natAbs ≤ r * (t + 1) := Nat.le_trans htri1 hsum1'
  have h2 : (y.2 - z.2).natAbs ≤ r * (t + 1) := Nat.le_trans htri2 hsum2'
  exact ⟨z, hz, Nat.max_le.mpr ⟨h1, h2⟩⟩

/-- One local radius-`r` step on the 2D grid preserves inclusion in the
L-infinity radius-`r*(t+1)` cone. -/
theorem stepSupport2_subset_cone2 {r t : Nat} {mask : Int × Int → Bool}
    (hr : IsRadiusMask2 r mask) {S : Int × Int → Prop} {y : Int × Int} :
    stepSupport2 mask (cone2 r t S) y → cone2 r (t + 1) S y := by
  intro hy
  rcases hy with ⟨x, hx, d, hd, hy⟩
  exact stepSupport2_subset_cone2_coord hr hx hd hy

/-- Finite-support propagation on the 2D integer grid: after `t` steps of a
local radius-`r` mask, every supported site lies in the L-infinity `r*t` cone
of the initial support. -/
theorem evolveSupport2_subset_cone2 {r : Nat} {mask : Int × Int → Bool}
    (hr : IsRadiusMask2 r mask) (S : Int × Int → Prop) :
    ∀ t y, evolveSupport2 mask t S y → cone2 r t S y := by
  intro t
  induction t with
  | zero =>
      intro y hy
      exact ⟨y, hy, by simp⟩
  | succ t ih =>
      intro y hy
      have hcone : stepSupport2 mask (cone2 r t S) y := by
        rcases hy with ⟨x, hx, d, hd, rfl⟩
        exact ⟨x, ih x hx, d, hd, rfl⟩
      exact stepSupport2_subset_cone2 hr hcone

/-- A 1D support predicate is bounded by `B` when every supported site lies
in `[-B, B]`. -/
def IsBoundedSupport1 (B : Nat) (S : Int → Prop) : Prop :=
  ∀ x : Int, S x → x.natAbs ≤ B

/-- Finite-support corollary: an initial support bounded by `B` stays bounded
by `B + r*t` after `t` radius-`r` steps. -/
theorem evolveSupport1_bounded {r : Nat} {mask : Int → Bool}
    (hr : IsRadiusMask1 r mask) {S : Int → Prop} {B : Nat}
    (hB : IsBoundedSupport1 B S) (t : Nat) {y : Int}
    (hy : evolveSupport1 mask t S y) :
    y.natAbs ≤ B + r * t := by
  rcases evolveSupport1_subset_cone hr S t y hy with ⟨x, hxS, hxy⟩
  have hx : x.natAbs ≤ B := hB x hxS
  have htri : y.natAbs ≤ x.natAbs + (y - x).natAbs := by
    have h : y = (y - x) + x := by omega
    have h1 : y.natAbs = ((y - x) + x).natAbs := congrArg Int.natAbs h
    calc
      y.natAbs = ((y - x) + x).natAbs := h1
      _ ≤ (y - x).natAbs + x.natAbs := Int.natAbs_add_le (y - x) x
      _ = x.natAbs + (y - x).natAbs := Nat.add_comm _ _
  exact Nat.le_trans htri (Nat.add_le_add hx hxy)

/-! ## Causal influence preorder from the cone predicate -/

/-- Cone reachability in time `t` for speed `r` on `Int`. -/
def InCone1 (r t : Nat) (x y : Int) : Prop :=
  (y - x).natAbs ≤ r * t

/-- Causal influence: `y` is in the forward cone of `x` at some time
`t : Nat`. -/
def CausalInfluences (r : Nat) (x y : Int) : Prop :=
  ∃ t : Nat, InCone1 r t x y

theorem causalInfluences_refl (r : Nat) (x : Int) :
    CausalInfluences r x x :=
  ⟨0, by simp [InCone1]⟩

theorem causalInfluences_trans {r : Nat} {x y z : Int}
    (hxy : CausalInfluences r x y) (hyz : CausalInfluences r y z) :
    CausalInfluences r x z := by
  rcases hxy with ⟨t1, ht1⟩
  rcases hyz with ⟨t2, ht2⟩
  refine ⟨t1 + t2, ?_⟩
  have htri : (z - x).natAbs ≤ (y - x).natAbs + (z - y).natAbs := by
    have h : z - x = (y - x) + (z - y) := by omega
    rw [h]
    exact Int.natAbs_add_le (y - x) (z - y)
  have hsum : (y - x).natAbs + (z - y).natAbs ≤ r * t1 + r * t2 :=
    Nat.add_le_add ht1 ht2
  have hsum' : (y - x).natAbs + (z - y).natAbs ≤ r * (t1 + t2) := by
    rw [Nat.mul_add]
    exact hsum
  change (z - x).natAbs ≤ r * (t1 + t2)
  exact Nat.le_trans htri hsum'

/-- The cone-induced causal influence relation is a preorder (reflexive and
transitive) on `Int`. -/
theorem causalInfluences_preorder (r : Nat) :
    (∀ x : Int, CausalInfluences r x x) ∧
      (∀ x y z : Int, CausalInfluences r x y →
        CausalInfluences r y z → CausalInfluences r x z) :=
  ⟨causalInfluences_refl r,
   fun _ _ _ h1 h2 => causalInfluences_trans h1 h2⟩

/-- At zero speed the causal influence relation collapses to equality. -/
theorem causalInfluences_zero_iff (x y : Int) :
    CausalInfluences 0 x y ↔ x = y := by
  constructor
  · rintro ⟨t, ht⟩
    have hzero : (y - x).natAbs = 0 := by
      have ht0 : (y - x).natAbs ≤ 0 := by simpa [InCone1] using ht
      exact Nat.eq_zero_of_le_zero ht0
    have hyx : y - x = 0 := Int.natAbs_eq_zero.mp hzero
    omega
  · intro h
    subst h
    exact causalInfluences_refl 0 x

/-! ## Rational discrete boosts on null coordinates -/

/-- A point in null coordinates `(u, v) = (t + x, t - x)` with rational
entries. -/
abbrev NullCoord := Rat × Rat

/-- Discrete rational boost with parameter `lam ≠ 0`: scale `u` by `lam` and
`v` by `lam⁻¹`. -/
def boost (lam : Rat) (p : NullCoord) : NullCoord :=
  (lam * p.1, lam⁻¹ * p.2)

theorem boost_one (p : NullCoord) : boost 1 p = p := by
  have hinv1 : (1 : Rat)⁻¹ = 1 := Rat.inv_eq_of_mul_eq_one (by rw [Rat.mul_one])
  cases p with
  | mk u v =>
      apply Prod.ext
      · simp only [boost, Rat.one_mul]
      · simp only [boost, hinv1, Rat.one_mul]

/-- Group law: composing boosts with parameters `lam` and `mu` is the boost
with parameter `lam * mu`. -/
theorem boost_comp (lam mu : Rat) (p : NullCoord) :
    boost (lam * mu) p = boost lam (boost mu p) := by
  cases p with
  | mk u v =>
      apply Prod.ext
      · simp only [boost]
        rw [Rat.mul_assoc]
      · simp only [boost, Rat.inv_mul_rev]
        rw [Rat.mul_comm mu⁻¹ lam⁻¹, Rat.mul_assoc lam⁻¹ mu⁻¹ v]

/-- Inverse law: the boost with parameter `lam⁻¹` is a left inverse of the
boost with parameter `lam` for `lam ≠ 0`. -/
theorem boost_inv_left (lam : Rat) (hlam : lam ≠ 0) (p : NullCoord) :
    boost lam⁻¹ (boost lam p) = p := by
  cases p with
  | mk u v =>
      apply Prod.ext
      · simp only [boost]
        rw [← Rat.mul_assoc, Rat.inv_mul_cancel lam hlam, Rat.one_mul]
      · simp only [boost]
        rw [Rat.inv_inv, ← Rat.mul_assoc, Rat.mul_inv_cancel lam hlam, Rat.one_mul]

/-- Inverse law: the boost with parameter `lam` is a left inverse of the
boost with parameter `lam⁻¹` for `lam ≠ 0`. -/
theorem boost_inv_right (lam : Rat) (hlam : lam ≠ 0) (p : NullCoord) :
    boost lam (boost lam⁻¹ p) = p := by
  have hinv : lam⁻¹ ≠ 0 := by
    intro h
    have h1 := Rat.mul_inv_cancel lam hlam
    rw [h, Rat.mul_zero] at h1
    exact (by decide : (1 : Rat) ≠ 0) h1.symm
  simpa [Rat.inv_inv] using boost_inv_left lam⁻¹ hinv p

theorem boost_injective (lam : Rat) (hlam : lam ≠ 0) :
    Function.Injective (boost lam) := by
  intro p q hpq
  have h := congrArg (boost lam⁻¹) hpq
  rw [boost_inv_left lam hlam p, boost_inv_left lam hlam q] at h
  exact h

/-- Lorentz interval in null coordinates is the product `u * v`. -/
def interval (p : NullCoord) : Rat := p.1 * p.2

/-- Exact interval preservation: `u' * v' = u * v`. -/
theorem boost_preserves_interval (lam : Rat) (hlam : lam ≠ 0)
    (p : NullCoord) :
    (boost lam p).1 * (boost lam p).2 = p.1 * p.2 := by
  cases p with
  | mk u v =>
      simp only [boost]
      calc
        lam * u * (lam⁻¹ * v) = lam * (u * (lam⁻¹ * v)) := Rat.mul_assoc _ _ _
        _ = lam * ((u * lam⁻¹) * v) := by rw [← Rat.mul_assoc u lam⁻¹ v]
        _ = lam * ((lam⁻¹ * u) * v) := by rw [Rat.mul_comm u lam⁻¹]
        _ = (lam * (lam⁻¹ * u)) * v := (Rat.mul_assoc _ _ _).symm
        _ = ((lam * lam⁻¹) * u) * v := by rw [Rat.mul_assoc lam lam⁻¹ u]
        _ = (1 * u) * v := by rw [Rat.mul_inv_cancel lam hlam]
        _ = u * v := by rw [Rat.one_mul]

theorem boost_preserves_null (lam : Rat) (hlam : lam ≠ 0) (p : NullCoord)
    (h : p.1 * p.2 = 0) :
    (boost lam p).1 * (boost lam p).2 = 0 := by
  rw [boost_preserves_interval lam hlam p, h]

theorem boost_preserves_timelike (lam : Rat) (hlam : lam ≠ 0)
    (p : NullCoord) (h : 0 < p.1 * p.2) :
    0 < (boost lam p).1 * (boost lam p).2 := by
  rw [boost_preserves_interval lam hlam p]
  exact h

theorem boost_preserves_spacelike (lam : Rat) (hlam : lam ≠ 0)
    (p : NullCoord) (h : p.1 * p.2 < 0) :
    (boost lam p).1 * (boost lam p).2 < 0 := by
  rw [boost_preserves_interval lam hlam p]
  exact h

/-- Future-cone orientation preservation for a positive boost parameter. -/
theorem boost_pos_preserves_future (lam : Rat) (hlam : 0 < lam)
    (p : NullCoord) (hu : 0 < p.1) (hv : 0 < p.2) :
    0 < (boost lam p).1 ∧ 0 < (boost lam p).2 := by
  have hinv : 0 < lam⁻¹ := Rat.inv_pos.mpr hlam
  exact ⟨Rat.mul_pos hlam hu, Rat.mul_pos hinv hv⟩

/-! ## Exact integral-Lorentz obstruction on `Int^2` -/

/-- A linear map `(t, x) ↦ (a*t + b*x, c*t + d*x)` over `Int` preserves the
Minkowski form `t^2 - x^2` identically. -/
def LorentzEqInt (a b c d : Int) : Prop :=
  ∀ t x : Int,
    (a * t + b * x) * (a * t + b * x) -
        (c * t + d * x) * (c * t + d * x)
      = t * t - x * x

private theorem int_sq_sub_sq_eq_one (a c : Int) (h : a * a - c * c = 1) :
    (a = 1 ∨ a = -1) ∧ c = 0 := by
  have hfac : (a - c) * (a + c) = 1 := by
    rw [Int.sub_mul, Int.mul_add, Int.mul_add]
    rw [Int.mul_comm c a]
    omega
  have h1 : (a - c).natAbs * (a + c).natAbs = 1 := by
    rw [← Int.natAbs_mul, hfac, Int.natAbs_one]
  have hA : (a - c).natAbs = 1 := Nat.eq_one_of_mul_eq_one_right h1
  have hB : (a + c).natAbs = 1 := Nat.eq_one_of_mul_eq_one_left h1
  have hcA : a - c = 1 ∨ a - c = -1 := by
    have h' := Int.natAbs_eq (a - c)
    rw [hA] at h'
    simp at h'
    exact h'
  have hcB : a + c = 1 ∨ a + c = -1 := by
    have h' := Int.natAbs_eq (a + c)
    rw [hB] at h'
    simp at h'
    exact h'
  rcases hcA with h1 | h1 <;> rcases hcB with h2 | h2
  · exact ⟨Or.inl (by omega), by omega⟩
  · exfalso
    rw [h1, h2] at hfac
    omega
  · exfalso
    rw [h1, h2] at hfac
    omega
  · exact ⟨Or.inr (by omega), by omega⟩

private theorem int_sq_sub_sq_eq_neg_one (a c : Int) (h : a * a - c * c = -1) :
    (c = 1 ∨ c = -1) ∧ a = 0 := by
  have hneg := congrArg (fun z : Int => -z) h
  simp only [Int.neg_neg] at hneg
  rw [Int.neg_sub] at hneg
  exact int_sq_sub_sq_eq_one c a hneg

/-- Exact integral-Lorentz obstruction: no non-diagonal integral linear map
can preserve `t^2 - x^2`.  Both off-diagonal entries vanish. -/
theorem integral_lorentz_offdiag_zero {a b c d : Int}
    (h : LorentzEqInt a b c d) : b = 0 ∧ c = 0 := by
  have h10 := h 1 0
  have h01 := h 0 1
  simp at h10 h01
  have hc := (int_sq_sub_sq_eq_one a c h10).2
  have hb := (int_sq_sub_sq_eq_neg_one b d h01).2
  exact ⟨hb, hc⟩

/-- Exact integral-Lorentz classification: every integral linear map
preserving `t^2 - x^2` is diagonal with entries `±1`. -/
theorem integral_lorentz_diagonal {a b c d : Int}
    (h : LorentzEqInt a b c d) :
    a * a = 1 ∧ b = 0 ∧ c = 0 ∧ d * d = 1 := by
  have hoff := integral_lorentz_offdiag_zero h
  have h10 := h 1 0
  have h01 := h 0 1
  simp at h10 h01
  have ha : a * a = 1 := by
    rw [hoff.2] at h10
    simpa using h10
  have hd : d * d = 1 := by
    rw [hoff.1] at h01
    omega
  exact ⟨ha, hoff.1, hoff.2, hd⟩

/-! ## GF(2) additive CA and symplectic transvection -/

/-- Linear radius-one GF(2) additive CA on the integer line with declared
coefficients `a` (left), `b` (centre), `c` (right). -/
def linCA (a b c : Bool) (u : Int → Bool) (i : Int) : Bool :=
  (a && u (i + (-1))) ^^ (b && u i) ^^ (c && u (i + 1))

private theorem xor_rearrange (p q r s t w : Bool) :
    (((p ^^ q) ^^ (r ^^ s)) ^^ (t ^^ w))
      = (((p ^^ r) ^^ t) ^^ ((q ^^ s) ^^ w)) := by
  cases p <;> cases q <;> cases r <;> cases s <;> cases t <;> cases w <;> decide

private theorem linCA_square_bool
    (a b c p0 p1 p2 p3 p4 : Bool) :
    (((a && (((a && p0) ^^ (b && p1)) ^^ (c && p2)))
        ^^ (b && (((a && p1) ^^ (b && p2)) ^^ (c && p3))))
        ^^ (c && (((a && p2) ^^ (b && p3)) ^^ (c && p4))))
      = (((a && p0) ^^ (b && p2)) ^^ (c && p4)) := by
  cases a <;> cases b <;> cases c <;>
    cases p0 <;> cases p1 <;> cases p2 <;> cases p3 <;> cases p4 <;> decide

/-- Additivity (GF(2) linearity) of `linCA`. -/
theorem linCA_xor (a b c : Bool) (u v : Int → Bool) (i : Int) :
    linCA a b c (fun j => u j ^^ v j) i
      = (linCA a b c u i ^^ linCA a b c v i) := by
  simp only [linCA, Bool.and_xor_distrib_left]
  exact xor_rearrange (a && u (i + (-1))) (a && v (i + (-1)))
    (b && u i) (b && v i) (c && u (i + 1)) (c && v (i + 1))

/-- Frobenius squaring of the radius-one additive CA: in characteristic two,
`(aL + bI + cR)^2 = aL^2 + bI + cR^2`. -/
theorem linCA_square (a b c : Bool) (u : Int → Bool) :
    linCA a b c (linCA a b c u) =
      fun i => (a && u (i + (-2))) ^^ (b && u i) ^^ (c && u (i + 2)) := by
  funext i
  have h1 : (i + (-1)) + (-1) = i + (-2) := by omega
  have h2 : (i + (-1)) + 1 = i := by omega
  have h3 : (i + 1) + (-1) = i := by omega
  have h4 : (i + 1) + 1 = i + 2 := by omega
  simp only [linCA]
  rw [h1, h2, h3, h4]
  exact linCA_square_bool a b c (u (i + (-2))) (u (i + (-1))) (u i)
    (u (i + 1)) (u (i + 2))

/-- Standard symplectic form on `Bool^2` over GF(2). -/
def symp2 (x y : Bool × Bool) : Bool :=
  (x.1 && y.2) ^^ (x.2 && y.1)

/-- Vector addition over GF(2) on `Bool^2`. -/
def vadd2 (x y : Bool × Bool) : Bool × Bool :=
  (x.1 ^^ y.1, x.2 ^^ y.2)

/-- Scalar multiplication over GF(2). -/
def smul2 (b : Bool) (x : Bool × Bool) : Bool × Bool :=
  (b && x.1, b && x.2)

/-- Symplectic transvection `T_v(x) = x + ω(x, v) v` on `Bool^2`. -/
def transvection2 (v x : Bool × Bool) : Bool × Bool :=
  vadd2 x (smul2 (symp2 x v) v)

theorem symplectic2_alternating (x : Bool × Bool) : symp2 x x = false := by
  cases x with
  | mk p q =>
      cases p <;> cases q <;> decide

/-- The GF(2) symplectic transvection preserves the symplectic form. -/
theorem transvection2_preserves_form (v x y : Bool × Bool) :
    symp2 (transvection2 v x) (transvection2 v y) = symp2 x y := by
  cases v with
  | mk v1 v2 =>
      cases x with
      | mk x1 x2 =>
          cases y with
          | mk y1 y2 =>
              cases v1 <;> cases v2 <;> cases x1 <;> cases x2 <;>
                cases y1 <;> cases y2 <;> decide

/-- The GF(2) symplectic transvection is an involution. -/
theorem transvection2_involutive (v x : Bool × Bool) :
    transvection2 v (transvection2 v x) = x := by
  cases v with
  | mk v1 v2 =>
      cases x with
      | mk x1 x2 =>
          cases v1 <;> cases v2 <;> cases x1 <;> cases x2 <;> decide

/-! ## Finite rational amplitudes, orthogonal matrices and Born weights -/

/-- Real rational inner product of finite vectors. -/
def dot {n : Nat} (x y : Fin n → Rat) : Rat :=
  sumFin (fun i => x i * y i)

/-- Squared norm of a finite rational amplitude vector. -/
def normSq {n : Nat} (x : Fin n → Rat) : Rat :=
  dot x x

/-- Matrix-vector action `x ↦ U x`. -/
def applyMat {m n : Nat} (U : Mat m n) (x : Fin n → Rat) : Fin m → Rat :=
  fun i => sumFin (fun j => U i j * x j)

/-- Orthogonal rational matrix: all columns are orthonormal. -/
def IsOrthogonal {n : Nat} (U : Mat n n) : Prop :=
  ∀ i j : Fin n,
    sumFin (fun k : Fin n => U k i * U k j) =
      if i = j then (1 : Rat) else 0

private theorem sumFin_mul_sumFin {n : Nat} (f g : Fin n → Rat) :
    sumFin f * sumFin g =
      sumFin (fun j => sumFin (fun k => f j * g k)) := by
  rw [← sumFin_mul_right f (sumFin g)]
  apply congrArg sumFin
  funext j
  exact (sumFin_mul_left (f j) g).symm

/-- A rational orthogonal matrix preserves the finite inner product. -/
theorem orthogonal_preserves_inner {n : Nat} {U : Mat n n}
    (hU : IsOrthogonal U) (x y : Fin n → Rat) :
    dot (applyMat U x) (applyMat U y) = dot x y := by
  unfold dot applyMat
  have hprod : ∀ i : Fin n,
      (sumFin (fun j => U i j * x j)) * (sumFin (fun k => U i k * y k))
        = sumFin (fun j => sumFin (fun k => (U i j * x j) * (U i k * y k))) :=
    fun i => sumFin_mul_sumFin (fun j => U i j * x j) (fun k => U i k * y k)
  rw [show
      sumFin (fun i => (sumFin (fun j => U i j * x j)) *
          (sumFin (fun k => U i k * y k)))
        = sumFin (fun i => sumFin (fun j =>
            sumFin (fun k => (U i j * x j) * (U i k * y k)))) from
      congrArg sumFin (funext hprod)]
  rw [sumFin_swap (fun i j =>
    sumFin (fun k => (U i j * x j) * (U i k * y k)))]
  have hswap2 : ∀ j : Fin n,
      sumFin (fun i => sumFin (fun k => (U i j * x j) * (U i k * y k)))
        = sumFin (fun k =>
            sumFin (fun i => (U i j * x j) * (U i k * y k))) :=
    fun j => sumFin_swap (fun i k => (U i j * x j) * (U i k * y k))
  rw [show
      sumFin (fun j => sumFin (fun i =>
          sumFin (fun k => (U i j * x j) * (U i k * y k))))
        = sumFin (fun j => sumFin (fun k =>
            sumFin (fun i => (U i j * x j) * (U i k * y k)))) from
      congrArg sumFin (funext hswap2)]
  have hcell : ∀ j k : Fin n,
      sumFin (fun i => (U i j * x j) * (U i k * y k))
        = (if j = k then (1 : Rat) else 0) * (x j * y k) := by
    intro j k
    have hterm : (fun i : Fin n => (U i j * x j) * (U i k * y k))
        = (fun i : Fin n => (U i j * U i k) * (x j * y k)) := by
      funext i
      grind
    rw [hterm, sumFin_mul_right (fun i => U i j * U i k) (x j * y k),
      hU j k]
  rw [show
      sumFin (fun j => sumFin (fun k =>
          sumFin (fun i => (U i j * x j) * (U i k * y k))))
        = sumFin (fun j => sumFin (fun k =>
            (if j = k then (1 : Rat) else 0) * (x j * y k))) from by
      apply congrArg sumFin
      funext j
      apply congrArg sumFin
      funext k
      exact hcell j k]
  have hrow : ∀ j : Fin n,
      sumFin (fun k : Fin n =>
          (if j = k then (1 : Rat) else 0) * (x j * y k))
        = x j * y j := by
    intro j
    have hrewrite :
        (fun k : Fin n =>
            (if j = k then (1 : Rat) else 0) * (x j * y k))
          = (fun k : Fin n =>
              (x j * y k) * (if k = j then (1 : Rat) else 0)) := by
      funext k
      by_cases hjk : j = k
      · subst hjk
        simp
      · have hkj : k ≠ j := fun h => hjk h.symm
        simp [hjk, hkj]
    rw [hrewrite]
    exact sumFin_delta (fun k => x j * y k) j
  rw [show
      sumFin (fun j => sumFin (fun k =>
          (if j = k then (1 : Rat) else 0) * (x j * y k)))
        = sumFin (fun j => x j * y j) from by
      apply congrArg sumFin
      funext j
      exact hrow j]

/-- A rational orthogonal matrix preserves the squared norm of a finite
amplitude vector. -/
theorem orthogonal_preserves_normSq {n : Nat} {U : Mat n n}
    (hU : IsOrthogonal U) (x : Fin n → Rat) :
    normSq (applyMat U x) = normSq x :=
  orthogonal_preserves_inner hU x x

private theorem rat_mul_self_nonneg (x : Rat) : 0 ≤ x * x := by
  rcases Rat.nonneg_total x with hx | hx
  · exact Rat.mul_nonneg hx hx
  · have hsq : (-x) * (-x) = x * x := by grind
    rw [← hsq]
    exact Rat.mul_nonneg hx hx

private theorem list_sum_nonneg {α : Type} (l : List α) {f : α → Rat}
    (hf : ∀ a ∈ l, 0 ≤ f a) : 0 ≤ (l.map f).sum := by
  induction l with
  | nil => simp
  | cons a as ih =>
      rw [List.map_cons, List.sum_cons]
      have ha : 0 ≤ f a := hf a (by simp)
      have has : 0 ≤ (as.map f).sum :=
        ih (fun b hb => hf b (by simp [hb]))
      exact Rat.add_nonneg ha has

private theorem sumFin_nonneg {n : Nat} {f : Fin n → Rat}
    (hf : ∀ i, 0 ≤ f i) : 0 ≤ sumFin f := by
  unfold sumFin
  exact list_sum_nonneg (List.finRange n) (fun i _ => hf i)

/-- Born weight of outcome `e` for a finite diagonal POVM with weights `W`
acting on the squared amplitudes of `ψ`. -/
def BornWeight {n m : Nat} (W : Fin m → Fin n → Rat)
    (ψ : Fin n → Rat) (e : Fin m) : Rat :=
  sumFin (fun i => W e i * (ψ i * ψ i))

/-- A finite diagonal POVM: nonnegative weights summing to one at each site. -/
def IsFinitePOVM {n m : Nat} (W : Fin m → Fin n → Rat) : Prop :=
  (∀ e i, 0 ≤ W e i) ∧ (∀ i, sumFin (fun e => W e i) = 1)

/-- Born probabilities for a finite POVM are nonnegative. -/
theorem bornWeight_nonneg {n m : Nat} {W : Fin m → Fin n → Rat}
    (hW : IsFinitePOVM W) (ψ : Fin n → Rat) (e : Fin m) :
    0 ≤ BornWeight W ψ e := by
  unfold BornWeight
  apply sumFin_nonneg
  intro i
  exact Rat.mul_nonneg (hW.1 e i) (rat_mul_self_nonneg (ψ i))

/-- Born probabilities for a finite POVM sum to the squared norm of the
state. -/
theorem bornWeight_sum_eq_normSq {n m : Nat} {W : Fin m → Fin n → Rat}
    (hW : IsFinitePOVM W) (ψ : Fin n → Rat) :
    sumFin (fun e => BornWeight W ψ e) = normSq ψ := by
  unfold BornWeight normSq dot
  rw [sumFin_swap (fun e i => W e i * (ψ i * ψ i))]
  apply congrArg sumFin
  funext i
  rw [sumFin_mul_right (fun e => W e i) (ψ i * ψ i), hW.2 i, Rat.one_mul]

/-- Born probabilities for a normalized state and a finite POVM sum to
one. -/
theorem bornWeight_normalized {n m : Nat} {W : Fin m → Fin n → Rat}
    (hW : IsFinitePOVM W) (ψ : Fin n → Rat) (hnorm : normSq ψ = 1) :
    sumFin (fun e => BornWeight W ψ e) = 1 := by
  rw [bornWeight_sum_eq_normSq hW ψ, hnorm]

/-! ## Gaussian-rational phase unitary -/

/-- Gaussian rational number `re + im * i`. -/
structure GaussRat where
  re : Rat
  im : Rat

/-- Squared modulus `re^2 + im^2`. -/
def GaussRat.normSq (z : GaussRat) : Rat :=
  z.re * z.re + z.im * z.im

/-- Complex multiplication of Gaussian rationals. -/
def GaussRat.mul (z w : GaussRat) : GaussRat :=
  ⟨z.re * w.re - z.im * w.im, z.re * w.im + z.im * w.re⟩

private theorem gaussNormSq_mul (z w : GaussRat) :
    GaussRat.normSq (z.mul w) =
      GaussRat.normSq z * GaussRat.normSq w := by
  cases z with
  | mk a b =>
      cases w with
      | mk c d =>
          simp only [GaussRat.mul, GaussRat.normSq]
          grind

/-- A two-component Gaussian-rational phase unitary with unit-modulus phases
preserves the squared norm. -/
theorem gaussPhase2_preserves_normSq (z w x y : GaussRat)
    (hz : GaussRat.normSq z = 1) (hw : GaussRat.normSq w = 1) :
    GaussRat.normSq (z.mul x) + GaussRat.normSq (w.mul y)
      = GaussRat.normSq x + GaussRat.normSq y := by
  rw [gaussNormSq_mul, gaussNormSq_mul, hz, hw, Rat.one_mul, Rat.one_mul]

/-! ## Finite bipartite no-signaling under local unitaries -/

/-- Reduced marginal weight on the `B` subsystem at site `j`. -/
def marginalB {n m : Nat} (ψ : Fin n → Fin m → Rat) (j : Fin m) : Rat :=
  sumFin (fun i => ψ i j * ψ i j)

/-- Local orthogonal action on subsystem `A`. -/
def applyLocalA {n m : Nat} (U : Mat n n) (ψ : Fin n → Fin m → Rat) :
    Fin n → Fin m → Rat :=
  fun i j => sumFin (fun k => U i k * ψ k j)

/-- No-signaling: a local unitary on `A` leaves every `B` marginal invariant. -/
theorem localUnitary_marginalB_invariant {n m : Nat} {U : Mat n n}
    (hU : IsOrthogonal U) (ψ : Fin n → Fin m → Rat) (j : Fin m) :
    marginalB (applyLocalA U ψ) j = marginalB ψ j := by
  unfold marginalB applyLocalA
  exact orthogonal_preserves_normSq hU (fun k => ψ k j)

/-- Total squared norm of a bipartite rational state, grouped by the `B`
coordinate. -/
def totalNormB {n m : Nat} (ψ : Fin n → Fin m → Rat) : Rat :=
  sumFin (fun j => marginalB ψ j)

/-- A local unitary on `A` preserves the total squared norm. -/
theorem localUnitary_totalNormB_invariant {n m : Nat} {U : Mat n n}
    (hU : IsOrthogonal U) (ψ : Fin n → Fin m → Rat) :
    totalNormB (applyLocalA U ψ) = totalNormB ψ := by
  unfold totalNormB
  apply congrArg sumFin
  funext j
  exact localUnitary_marginalB_invariant hU ψ j

/-- Reduced marginal weight on the `A` subsystem at site `i`. -/
def marginalA {n m : Nat} (ψ : Fin n → Fin m → Rat) (i : Fin n) : Rat :=
  sumFin (fun j => ψ i j * ψ i j)

/-- Local orthogonal action on subsystem `B`. -/
def applyLocalB {n m : Nat} (V : Mat m m) (ψ : Fin n → Fin m → Rat) :
    Fin n → Fin m → Rat :=
  fun i j => sumFin (fun l => V j l * ψ i l)

/-- No-signaling: a local unitary on `B` leaves every `A` marginal invariant. -/
theorem localUnitaryB_marginalA_invariant {n m : Nat} {V : Mat m m}
    (hV : IsOrthogonal V) (ψ : Fin n → Fin m → Rat) (i : Fin n) :
    marginalA (applyLocalB V ψ) i = marginalA ψ i := by
  unfold marginalA applyLocalB
  exact orthogonal_preserves_normSq hV (fun l => ψ i l)

end Round10
end ContextualProofs
