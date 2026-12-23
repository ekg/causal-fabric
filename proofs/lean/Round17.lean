import Contextual

/-!
# Round-17 Lean core (compact): planar support/valuation algebra, U_2/U_3
# finite profile models, scalar GL price invariance, and Wave-1 identities

Mathlib-free Lean 4.37.1 core importing only `Contextual`.  No `sorry`, no
`admit`, no Mathlib.  All statements are exact rational/integer/Boolean finite
identities or declared-axiom order theory.  Analytic steps (Hausdorff
continuity, polygon squeeze, Riesz/cosine transform, spectral-point existence,
and the unverified source Euclidean Theorem 1.1) are deliberately NOT
formalized; see `proofs/lean/round17/notes.md`.
-/

namespace ContextualProofs
namespace Round17

private theorem rat_sq (a : Rat) : a ^ 2 = a * a := by
  rw [show (2 : Nat) = 1 + 1 by decide, Rat.pow_succ, Rat.pow_succ]
  simp

private theorem rat_cube (a : Rat) : a ^ 3 = a ^ 2 * a := by
  rw [show (3 : Nat) = 2 + 1 by decide, Rat.pow_succ]

/-! ## 1. Conjecture F planar/algebraic core and tetrahedral obstruction -/

/-- A rational point/vector in `Q^2`. -/
structure Vec2 where
  x : Rat
  y : Rat
deriving DecidableEq

namespace Vec2
def add (u v : Vec2) : Vec2 := ⟨u.x + v.x, u.y + v.y⟩
def sub (u v : Vec2) : Vec2 := ⟨u.x - v.x, u.y - v.y⟩
def neg (u : Vec2) : Vec2 := ⟨-u.x, -u.y⟩
def dot (u v : Vec2) : Rat := u.x * v.x + u.y * v.y
end Vec2

/-- Zonotope support `h_{[0,u]+[0,v]+[0,v-u]}(w)`. -/
def zonoSupport (u v w : Vec2) : Rat :=
  max 0 (Vec2.dot u w) + max 0 (Vec2.dot v w) + max 0 (Vec2.dot (Vec2.sub v u) w)

/-- Oriented zero-sum edge zonotope support `h_{[0,u]+[0,v-u]+[0,-v]}(w)`. -/
def orientedSupport (u v w : Vec2) : Rat :=
  max 0 (Vec2.dot u w) + max 0 (Vec2.dot (Vec2.sub v u) w) + max 0 (- Vec2.dot v w)

/-- Difference-body support `h_{T-T}(w) = width(T,w)`. -/
def diffBodySupport (u v w : Vec2) : Rat :=
  max (max 0 (Vec2.dot u w)) (Vec2.dot v w) -
    min (min 0 (Vec2.dot u w)) (Vec2.dot v w)

/-- Scalar Conjecture F Step F1 identity: `[0,u]+[0,v]+[0,v-u]` is a translate
of `T-T` by `v`, so its support is the width support plus `y = w·v`. -/
theorem scalar_zonotope_support_identity (x y : Rat) :
    max 0 x + max 0 y + max 0 (y - x) =
      (max (max 0 x) y - min (min 0 x) y) + y := by
  by_cases hx : 0 ≤ x <;> by_cases hy : 0 ≤ y <;> by_cases hxy : x ≤ y
  all_goals
    simp [Rat.max_def, Rat.min_def, hx, hy, hxy]
    try grind
    try (have hyx : y - x ≤ 0 := by grind
         have hyx' : ¬ 0 ≤ y - x := by grind
         simp [Rat.max_def, Rat.min_def, hx, hy, hxy, hyx, hyx'])
    try grind

/-- Scalar oriented-edge identity: the zero-sum edge cycle gives exactly the
width support function of `T-T` (no translation). -/
theorem scalar_oriented_support_identity (x y : Rat) :
    max 0 x + max 0 (y - x) + max 0 (-y) =
      max (max 0 x) y - min (min 0 x) y := by
  by_cases hx : 0 ≤ x <;> by_cases hy : 0 ≤ y <;> by_cases hxy : x ≤ y
  all_goals
    simp [Rat.max_def, Rat.min_def, hx, hy, hxy]
    try grind
    try (have hyx : y - x ≤ 0 := by grind
         have hyx' : ¬ 0 ≤ y - x := by grind
         simp [Rat.max_def, Rat.min_def, hx, hy, hxy, hyx, hyx'])
    try grind

theorem vec2_dot_sub (a b w : Vec2) :
    Vec2.dot (Vec2.sub a b) w = Vec2.dot a w - Vec2.dot b w := by
  simp [Vec2.sub, Vec2.dot]
  grind

theorem vec2_oriented_edges_sum_zero (u v : Vec2) :
    Vec2.add (Vec2.add u (Vec2.sub v u)) (Vec2.neg v) = ⟨0, 0⟩ := by
  cases u with
  | mk ux uy =>
    cases v with
    | mk vx vy =>
      simp [Vec2.add, Vec2.sub, Vec2.neg]
      grind

/-- Vector Conjecture F Step F1: `h_{[0,u]+[0,v]+[0,v-u]} = h_{T-T} + w·v`. -/
theorem vec2_zonotope_support_translate (u v w : Vec2) :
    zonoSupport u v w = diffBodySupport u v w + Vec2.dot v w := by
  unfold zonoSupport diffBodySupport
  rw [vec2_dot_sub]
  exact scalar_zonotope_support_identity (Vec2.dot u w) (Vec2.dot v w)

/-- Vector oriented identity: `[0,u]+[0,v-u]+[0,-v]` has support `h_{T-T}`. -/
theorem vec2_oriented_support_eq_diffbody (u v w : Vec2) :
    orientedSupport u v w = diffBodySupport u v w := by
  unfold orientedSupport diffBodySupport
  rw [vec2_dot_sub]
  exact scalar_oriented_support_identity (Vec2.dot u w) (Vec2.dot v w)

/-- Integer squared-length certificate for the rational `3-4-5` right triangle
`(0,0),(3,0),(0,4)`: squared sides `9, 25, 16`. -/
theorem tri345_sq_dists_int :
    (3 : Int) * (3 : Int) + (0 : Int) * (0 : Int) = 9 ∧
    ((-3 : Int) * (-3 : Int)) + (4 : Int) * (4 : Int) = 25 ∧
    (0 : Int) * (0 : Int) + ((-4 : Int) * (-4 : Int)) = 16 := by
  decide

/-- Exact rational half-perimeter of the `3-4-5` triangle: `(3+4+5)/2 = 6`. -/
theorem tri345_half_perimeter :
    ((3 : Rat) + 4 + 5) / 2 = 6 ∧ (3 : Rat) + 4 + 5 = 12 := by
  constructor
  · simp [Rat.div_def]; grind
  · grind


/-- Exact denominator-cleared `3-4-5` Fourier cos(3 theta) certificate: the
`eps = 1/2` mode shifts `W_2 = 6` to `159/25 > 6` and its reflection to
`141/25 < 6`; clearing denominators by `50` gives integer identities. -/
theorem tri345_fourier_integer_certificate :
    (300 : Int) + 18 = 318 ∧ (318 : Int) > 300 ∧
    (300 : Int) - 18 = 282 ∧ (282 : Int) < 300 ∧
    (318 : Int) + 282 = 600 := by
  decide

/-- Conjecture F Step F5 fan triangulation algebra (quadrilateral), cleared of
the factor `2`: `(a+b+e)+(e+c+d)-2e = a+b+c+d`. -/
theorem quad_fan_half_perimeter_cleared (a b c d e : Int) :
    (a + b + e) + (e + c + d) - 2 * e = a + b + c + d := by
  omega

/-- Conjecture F Step F5 fan triangulation algebra (pentagon), cleared of `2`. -/
theorem pentagon_fan_half_perimeter_cleared (a b c d e x y : Int) :
    (a + b + x) + (x + c + y) + (y + d + e) - 2 * x - 2 * y =
      a + b + c + d + e := by
  omega

/-- Conjecture F Step F3 forcing: if `f(T)+f(-T)=p` and both satisfy the
universal half-perimeter bound `<= p/2`, then both are equalities. -/
theorem conjecture_F_triangle_forcing (fT fNeg p : Rat)
    (hsum : fT + fNeg = p) (hbT : fT ≤ p / 2) (hbNeg : fNeg ≤ p / 2) :
    fT = p / 2 ∧ fNeg = p / 2 := by
  constructor <;> grind

/-- Given `f(T)+f(-T)=p`, equality at `T` iff equality at `-T`. -/
theorem conjecture_F_triangle_equality_iff (fT fNeg p : Rat)
    (hsum : fT + fNeg = p) : fT = p / 2 ↔ fNeg = p / 2 := by
  constructor <;> intro h <;> grind

/-- Regular tetrahedron vertices `(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)` in
direction `n=(1,1,1)`: dot values `3,-1,-1,-1`, so the difference-body width
is `3 - (-1) = 4` and the exposed face value is `4`. -/
theorem tetra_width_and_exposed_values_int :
    (1 + 1 + 1 : Int) = 3 ∧ (1 + (-1) + (-1) : Int) = -1 ∧
    ((-1) + 1 + (-1) : Int) = -1 ∧ ((-1) + (-1) + 1 : Int) = -1 ∧
    (3 : Int) - (-1) = 4 := by
  decide

/-- Denominator-cleared (by `3`) tetrahedral facet non-central-symmetry
witness: with centroid `(4/3,4/3,4/3)` and facet vertex `(0,2,2)`, the
reflection `2*centroid - vertex = (8/3,2/3,2/3)` is not any of the three facet
vertices `(0,2,2),(2,0,2),(2,2,0)`. -/
theorem tetra_facet_not_centrally_symmetric_int :
    (2 * 4 - 3 * 0 : Int) = 8 ∧ (2 * 4 - 3 * 2 : Int) = 2 ∧
    (2 * 4 - 3 * 2 : Int) = 2 ∧
    (8, 2, 2) ≠ ((0, 6, 6) : Int × Int × Int) ∧
    (8, 2, 2) ≠ ((6, 0, 6) : Int × Int × Int) ∧
    (8, 2, 2) ≠ ((6, 6, 0) : Int × Int × Int) := by
  decide

/-! ## 2. Finite profiles `U_d`/`Y_d`, balanced condition, scalar GL prices -/

/-- Normalized `d=2` profile weights (pair). -/
abbrev Prof2 := Rat × Rat

/-- Normalized `d=3` profile weights (triple, right-nested pair). -/
abbrev Prof3 := Rat × (Rat × Rat)

/-- `U_2` normalized squared spectrum `(1/3,2/3)`. -/
def profU2 : Prof2 := ((1 : Rat) / 3, 2 / 3)

/-- `Y_2` flat normalized spectrum `(1/2,1/2)`. -/
def profY2 : Prof2 := ((1 : Rat) / 2, 1 / 2)

/-- `U_3` normalized squared spectrum `(1/3,1/3,1/3)`. -/
def profU3 : Prof3 := ((1 : Rat) / 3, (1 / 3, 1 / 3))

/-- `Y_3` flat normalized spectrum `(1/3,1/3,1/3)`. -/
def profY3 : Prof3 := ((1 : Rat) / 3, (1 / 3, 1 / 3))

/-- `D_3` normalized profile (squared scale `2` relative to `Y_3`). -/
def profD3 : Prof3 := ((1 : Rat) / 3, (1 / 3, 1 / 3))

/-- Complete `d=3` profiles agree: `B(U_3)=B(Y_3)=B(D_3)` and all are flat. -/
theorem profiles_d3_equal :
    profU3 = profY3 ∧ profY3 = profD3 ∧ profU3 = ((1 : Rat) / 3, (1 / 3, 1 / 3)) := by
  refine ⟨rfl, rfl, rfl⟩

/-- `d=2` profiles differ: `U_2` has `(1/3,2/3)`, `Y_2` has `(1/2,1/2)`. -/
theorem profiles_d2_differ :
    profU2 = ((1 : Rat) / 3, 2 / 3) ∧ profY2 = ((1 : Rat) / 2, 1 / 2) ∧
    profU2 ≠ profY2 ∧ (1 / 3 : Rat) ≠ 1 / 2 ∧ (2 / 3 : Rat) ≠ 1 / 2 := by
  refine ⟨rfl, rfl, ?_, ?_, ?_⟩
  · intro h
    have h1 : ((1 : Rat) / 3) = 1 / 2 := by
      have := congrArg Prod.fst h
      simpa [profU2, profY2] using this
    have hne : ((1 : Rat) / 3) ≠ 1 / 2 := by simp [Rat.div_def]; grind
    exact hne h1
  · simp [Rat.div_def]; grind
  · simp [Rat.div_def]; grind

/-- General symbolic trace weight identity: `(d-1) + 2(d-1) = 3(d-1)`
(one `d-1` weight and `d-1` weights `2`, total `3(d-1)`). -/
theorem gram_weight_sum_general (d : Int) :
    (d - 1) + 2 * (d - 1) = 3 * (d - 1) := by
  omega

/-- Normalized `1/3` and `2/3` weights sum to `1`; `3*(1/3)=1`. -/
theorem normalized_weight_sum_one :
    (1 : Rat) / 3 + 2 / 3 = 1 ∧ (3 : Rat) * (1 / 3) = 1 := by
  constructor <;> simp [Rat.div_def] <;> grind

/-- `Y_d` flat-weight difference: at `d=3`, `1/3 = 1/3` and `2/(3*(3-1)) = 1/3`. -/
theorem d3_flat_weight_identity :
    (1 : Rat) / 3 = 1 / 3 ∧ (2 : Rat) / (3 * (3 - 1)) = 1 / 3 := by
  constructor
  · rfl
  · simp [Rat.div_def]; grind

/-! ### Concrete finite `d=2` and `d=3` Gram models -/

inductive I3 | z0 | z1 | z2 deriving DecidableEq

abbrev Tensor2 := Bool → Bool → Bool → Rat
abbrev Tensor3 := I3 → I3 → I3 → Rat

/-- Party-`A` Gram entry for a 2-level tensor, expanding the sum over the two
values `false, true` explicitly. -/
def gramA2 (T : Tensor2) (a a' : Bool) : Rat :=
  T a false false * T a' false false + T a false true * T a' false true +
  T a true false * T a' true false + T a true true * T a' true true

/-- Sum over the three indices `z0,z1,z2`. -/
def sum3 (f : I3 → Rat) : Rat := f I3.z0 + f I3.z1 + f I3.z2

/-- Party-`A` Gram entry for a 3-level tensor. -/
def gramA3 (T : Tensor3) (a a' : I3) : Rat :=
  sum3 (fun b => sum3 (fun c => T a b c * T a' b c))

/-- 2-level `U_2 = |011> + |101> + |110>` (indices `false=0`, `true=1`). -/
def U2b : Tensor2 := fun a b c =>
  if (a = false ∧ b = true ∧ c = true) ∨ (a = true ∧ b = false ∧ c = true) ∨
     (a = true ∧ b = true ∧ c = false) then 1 else 0

/-- 2-level diagonal `Y_2 = |000> + |111>`. -/
def Y2b : Tensor2 := fun a b c => if a = b ∧ b = c then 1 else 0

/-- 3-level `U_3 = sum_{j=1}^2 (|0,j,j>+|j,0,j>+|j,j,0>)`. -/
def U3i : Tensor3 := fun a b c =>
  if (a = I3.z0 ∧ b = c ∧ b ≠ I3.z0) ∨
     (b = I3.z0 ∧ a = c ∧ a ≠ I3.z0) ∨
     (c = I3.z0 ∧ a = b ∧ a ≠ I3.z0) then 1 else 0

/-- 3-level diagonal `Y_3 = sum_{j=0}^2 |j,j,j>`. -/
def Y3i : Tensor3 := fun a b c => if a = b ∧ b = c then 1 else 0

/-- `U_2` party-`A` Gram matrix: `diag(1,2)` (unnormalized). -/
theorem gramA_U2_exact :
    ∀ a a' : Bool,
      gramA2 U2b a a' = (if a = a' then (if a = false then 1 else 2) else 0) := by
  intro a a'
  cases a <;> cases a' <;> simp [gramA2, U2b] <;> grind

/-- `Y_2` party-`A` Gram matrix: `I_2`. -/
theorem gramA_Y2_exact :
    ∀ a a' : Bool, gramA2 Y2b a a' = (if a = a' then 1 else 0) := by
  intro a a'
  cases a <;> cases a' <;> simp [gramA2, Y2b] <;> grind

/-- `U_3` party-`A` Gram matrix: `2 I_3` (unnormalized); `d=3` is the balanced
case where `2/(3(d-1)) = 1/3` and `Y_3`/`D_3` also have flat normalized profile. -/
theorem gramA_U3_exact :
    ∀ a a' : I3, gramA3 U3i a a' = (if a = a' then 2 else 0) := by
  intro a a'
  cases a <;> cases a' <;> simp [gramA3, sum3, U3i] <;> grind

/-- `Y_3` party-`A` Gram matrix: `I_3`. -/
theorem gramA_Y3_exact :
    ∀ a a' : I3, gramA3 Y3i a a' = (if a = a' then 1 else 0) := by
  intro a a'
  cases a <;> cases a' <;> simp [gramA3, sum3, Y3i] <;> grind

/-! ### Local scalar GL action and conditional price monotonicity -/

/-- Global scalar multiplication of a 2-level tensor. -/
def scaleTensor2 (c : Rat) (T : Tensor2) : Tensor2 := fun a b cc => c * T a b cc

/-- Squared-amplitude scaling: Gram entries scale by `c^2`, explaining why
`D_3 = sqrt(2) Y_3` (represented by squared weight `2`) shares the normalized
profile while changing the unnormalized Gram by `2`. -/
theorem scale_gram_homogeneous (c : Rat) (T : Tensor2) (a a' : Bool) :
    gramA2 (scaleTensor2 c T) a a' = c ^ 2 * gramA2 T a a' := by
  simp [gramA2, scaleTensor2]
  rw [rat_sq]
  grind

theorem scaleTensor2_comp (c d : Rat) (T : Tensor2) :
    scaleTensor2 c (scaleTensor2 d T) = scaleTensor2 (c * d) T := by
  funext a b cc
  simp [scaleTensor2]
  grind

theorem scaleTensor2_inv (c : Rat) (hc : c ≠ 0) (T : Tensor2) :
    scaleTensor2 c⁻¹ (scaleTensor2 c T) = T := by
  funext a b cc
  simp [scaleTensor2]
  have hcinv : c⁻¹ * c = 1 := Rat.inv_mul_cancel c hc
  have hassoc : c⁻¹ * (c * T a b cc) = (c⁻¹ * c) * T a b cc := by grind
  rw [hassoc, hcinv]
  simp

/-- A declared rational restriction-monotone price on an abstract model. -/
structure MonotonePrice (α : Type) where
  le : α → α → Prop
  val : α → Rat
  mono : ∀ {x y : α}, le x y → val x ≤ val y

/-- Prices are constant on mutual-restriction (GL-local equivalence) classes. -/
theorem price_eq_of_mutual_restriction {α : Type} (P : MonotonePrice α)
    {x y : α} (hxy : P.le x y) (hyx : P.le y x) : P.val x = P.val y :=
  Rat.le_antisymm (P.mono hxy) (P.mono hyx)

/-- Scalar-orbit restriction relation on 2-level tensors. -/
def ScalarLe (S T : Tensor2) : Prop :=
  ∃ c : Rat, c ≠ 0 ∧ S = scaleTensor2 c T

/-- Conditional price invariance on nonzero scalar `GL` orbits: if `P` is
monotone for `ScalarLe`, then `P(c • T) = P(T)` for every `c ≠ 0`. -/
theorem price_scale_invariant (P : Tensor2 → Rat)
    (hmono : ∀ {S T : Tensor2}, ScalarLe S T → P S ≤ P T)
    (c : Rat) (hc : c ≠ 0) (T : Tensor2) :
    P (scaleTensor2 c T) = P T := by
  have hcinv : c⁻¹ ≠ 0 := by
    intro hz
    have h1 : c⁻¹ * c = 1 := Rat.inv_mul_cancel c hc
    rw [hz] at h1
    simp at h1
  have h1 : ScalarLe (scaleTensor2 c T) T := ⟨c, hc, rfl⟩
  have h2 : ScalarLe T (scaleTensor2 c T) :=
    ⟨c⁻¹, hcinv, (scaleTensor2_inv c hc T).symm⟩
  exact Rat.le_antisymm (hmono h1) (hmono h2)

/-! ### Conditional cubic price gap and U_3 slice rank obstruction -/

private theorem cube_lt_cube_of_nonneg {c d : Rat} (hc : 0 ≤ c) (h : c < d) :
    c ^ 3 < d ^ 3 := by
  have hdc : 0 < d - c := (Rat.lt_iff_sub_pos c d).mp h
  have hd0 : 0 < d := by grind
  have hd2 : 0 < d ^ 2 := Rat.pow_pos (n := 2) hd0
  have hc2 : 0 ≤ c ^ 2 := Rat.pow_nonneg (n := 2) hc
  have hdc_nonneg : 0 ≤ d * c := Rat.mul_nonneg (Rat.le_of_lt hd0) hc
  have hsum : 0 < d ^ 2 + d * c + c ^ 2 := by grind
  have hprod : 0 < (d - c) * (d ^ 2 + d * c + c ^ 2) := Rat.mul_pos hdc hsum
  have hfac : d ^ 3 - c ^ 3 = (d - c) * (d ^ 2 + d * c + c ^ 2) := by
    simp only [rat_cube, rat_sq]
    grind
  rw [← hfac] at hprod
  exact (Rat.lt_iff_sub_pos (c ^ 3) (d ^ 3)).mpr hprod

private theorem cube_le_cube_of_nonneg_le {c d : Rat} (hc : 0 ≤ c) (hcd : c ≤ d) :
    c ^ 3 ≤ d ^ 3 := by
  by_cases heq : c = d
  · subst heq; exact Rat.le_refl
  · have hlt : c < d := Rat.lt_of_le_of_ne hcd heq
    exact Rat.le_of_lt (cube_lt_cube_of_nonneg hc hlt)

/-- Correctly scoped conditional price gap: if a nonnegative rational `c`
satisfies the cubed ordinary-sum bound `c^3 <= 27 q^2` and the sufficient
inequality `27 q^2 < d^3`, then `c < d`.  Existence of the Euclidean spectral
point and source Theorem 1.1 are NOT proved here. -/
theorem conditional_price_gap {c d q : Rat} (_hc : 0 ≤ c) (hd : 0 < d)
    (hbound : c ^ 3 ≤ 27 * q ^ 2) (hgap : 27 * q ^ 2 < d ^ 3) : c < d := by
  have hcd3 : c ^ 3 < d ^ 3 := by grind
  by_cases hcd : c ≤ d
  · by_cases heq : c = d
    · subst heq
      exact absurd hcd3 (Rat.lt_irrefl (a := c ^ 3))
    · exact Rat.lt_of_le_of_ne hcd heq
  · have hdc : d < c := by grind
    have hd0 : 0 ≤ d := Rat.le_of_lt hd
    have hle := cube_le_cube_of_nonneg_le hd0 (Rat.le_of_lt hdc)
    grind

private theorem rat_sq_zero {x : Rat} (h : x ^ 2 = 0) : x = 0 := by
  rw [rat_sq] at h
  rcases Rat.mul_eq_zero.mp h with h0 | h0
  · exact h0
  · exact h0

private theorem sumFin_fin_one (f : Fin 1 → Rat) : sumFin f = f 0 := by
  unfold sumFin
  rw [show List.finRange 1 = [0] by decide]
  simp [Rat.add_zero]

/-- Generic `U_3` party-`A` slice: `[[0,c1,c2],[c1,c0,0],[c2,0,c0]]`. -/
def sliceU3 (c0 c1 c2 : Rat) : Mat 3 3 := fun i j =>
  if i = 0 ∧ j = 0 then 0
  else if (i = 0 ∧ j = 1) ∨ (i = 1 ∧ j = 0) then c1
  else if (i = 0 ∧ j = 2) ∨ (i = 2 ∧ j = 0) then c2
  else if (i = 1 ∧ j = 1) ∨ (i = 2 ∧ j = 2) then c0
  else 0

private theorem rankLE_one_minor_zero {M : Mat 3 3} (h : rankLE M 1)
    (i j k l : Fin 3) :
    M i j * M k l - M i l * M k j = 0 := by
  rcases h with ⟨B, C, hBC⟩
  have hi : ∀ r s : Fin 3, M r s = B r 0 * C 0 s := by
    intro r s
    rw [hBC]
    simp [Mat.comp, sumFin_fin_one]
  rw [hi i j, hi k l, hi i l, hi k j]
  grind

/-- `U_3` slice obstruction: no nonzero rational linear combination of the
three party-`A` slices has factorization rank `<= 1`; the principal `2 x 2`
minors are `-c1^2`, `-c2^2`, `c0^2`. -/
theorem sliceU3_rank_one_forces_zero (c0 c1 c2 : Rat)
    (h : rankLE (sliceU3 c0 c1 c2) 1) : c0 = 0 ∧ c1 = 0 ∧ c2 = 0 := by
  have h01 := rankLE_one_minor_zero h 0 0 1 1
  have h02 := rankLE_one_minor_zero h 0 0 2 2
  have h12 := rankLE_one_minor_zero h 1 1 2 2
  simp [sliceU3] at h01 h02 h12
  constructor
  · exact rat_sq_zero (by grind : c0 ^ 2 = 0)
  constructor
  · exact rat_sq_zero (by grind : c1 ^ 2 = 0)
  · exact rat_sq_zero (by grind : c2 ^ 2 = 0)

/-! ## 3. Wave-1 exact algebraic identities -/

/-- `d=25` sufficient-inequality polynomial values: `g(24) = -459` and
`g(25) = 73` for `g(d) = d^3 - 27(d-1)^2`. -/
theorem threshold_polynomial_24_25 :
    (24 : Rat) ^ 3 - 27 * ((24 : Rat) - 1) ^ 2 = -459 ∧
    (25 : Rat) ^ 3 - 27 * ((25 : Rat) - 1) ^ 2 = 73 := by
  constructor <;> (simp only [rat_cube, rat_sq]; grind)

/-- First-difference factorization:
`g(d+1)-g(d) = 3d^2 - 51d + 28 = (d-17)*(3d) + 28`. -/
theorem threshold_difference_factor (d : Rat) :
    ((d + 1) ^ 3 - 27 * ((d + 1) - 1) ^ 2) - (d ^ 3 - 27 * (d - 1) ^ 2) =
      (d - 17) * (3 * d) + 28 := by
  simp only [rat_cube, rat_sq]
  grind

/-- For every rational `k >= 0`, `g(25+k) = 73 + 579k + 48k^2 + k^3 > 0`;
this proves the sufficient inequality `d^3 > 27(d-1)^2` for all integers
`d >= 25` (bounded exact scan in foundations lane certifies `2..24`). -/
theorem threshold_polynomial_ge_25 (k : Rat) (hk : 0 ≤ k) :
    (25 + k) ^ 3 - 27 * ((25 + k) - 1) ^ 2 =
      73 + 579 * k + 48 * k ^ 2 + k ^ 3 ∧
    0 < (25 + k) ^ 3 - 27 * ((25 + k) - 1) ^ 2 := by
  have hpoly : (25 + k) ^ 3 - 27 * ((25 + k) - 1) ^ 2 =
      73 + 579 * k + 48 * k ^ 2 + k ^ 3 := by
    simp only [rat_cube, rat_sq]
    grind
  refine ⟨hpoly, ?_⟩
  rw [hpoly]
  have hk2 : 0 ≤ k ^ 2 := Rat.pow_nonneg (n := 2) hk
  have hk3 : 0 ≤ k ^ 3 := Rat.pow_nonneg (n := 3) hk
  have h1 : 0 ≤ 579 * k := Rat.mul_nonneg (by decide) hk
  have h2 : 0 ≤ 48 * k ^ 2 := Rat.mul_nonneg (by decide) hk2
  have h73 : (0 : Rat) < 73 := by decide
  grind

/-- Entropy sign factorization: `4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)`. -/
theorem entropy_polynomial_factor (d : Rat) :
    4 * d ^ 3 - 27 * (d - 1) ^ 2 = (d - 3) ^ 2 * (4 * d - 3) := by
  simp only [rat_cube, rat_sq]
  grind

/-- Exact `U_2` entropy certificate: probabilities `(1/3,2/3)` sum to `1`;
`log2 3 - 2/3 < 1` is equivalent to `27 < 32` (`3^3 < 2^5`). -/
theorem entropy_U2_certificate :
    (1 : Rat) / 3 + 2 / 3 = 1 ∧ (1 : Rat) / 3 < 2 / 3 ∧
    (3 : Nat) ^ 3 = 27 ∧ (2 : Nat) ^ 5 = 32 ∧ (27 : Rat) < 32 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · simp [Rat.div_def]; grind
  · simp [Rat.div_def]; grind
  · decide
  · decide
  · decide

/-- Complete `d=3` profile multiplicity certificate: three nonzero `1/3`
weights sum to `1`, and a two-party `9`-dimensional cut has `3` nonzero plus
`6` zero eigenvalues. -/
theorem complete_profile_d3_multiplicities :
    3 * ((1 : Rat) / 3) = 1 ∧ 3 + 6 = 9 ∧ ((1 : Rat) / 3) = 1 / 3 := by
  refine ⟨?_, ?_, ?_⟩
  · simp [Rat.div_def]; grind
  · decide
  · rfl

/-- Flat-spectrum multiplicity identity: if `lambda <= k` is the code
connectivity, `2^{k-lambda} * 2^{lambda} = 2^k`; hence rank `2^{lambda}`
and nonzero eigenvalue `2^{-lambda}` give unit trace. -/
theorem flat_spectrum_multiplicity_identity (lam k : Nat) (h : lam ≤ k) :
    (2 : Nat) ^ (k - lam) * (2 : Nat) ^ lam = (2 : Nat) ^ k ∧
    k - lam + lam = k := by
  constructor
  · rw [← Nat.pow_add]
    congr 1
    omega
  · omega

/-- Code-duality connectivity identity:
`(|A|-k+r(A^c)) + (|A^c|-k+r(A)) - (|E|-k) = r(A)+r(A^c)-k`. -/
theorem code_duality_connectivity_identity (a e k rA rAc : Rat) :
    (a - k + rAc) + ((e - a) - k + rA) - (e - k) = rA + rAc - k := by
  grind

/-- Rational `2 x 2` orthogonal-vs-nonunitary filter certificate: the rational
orthogonal `Q = [[3/5,-4/5],[4/5,3/5]]` satisfies `Q^T Q = I`, while the
nonunitary diagonal `diag(2,1)` sends `I_2` to `diag(4,1)` and normalized
spectrum `(1/2,1/2)` to `(4/5,1/5)`. -/
theorem local_filter_vs_orthogonal_certificate :
    (3 / 5 : Rat) * (3 / 5) + (4 / 5) * (4 / 5) = 1 ∧
    (- (4 / 5) : Rat) * (- (4 / 5)) + (3 / 5) * (3 / 5) = 1 ∧
    (3 / 5 : Rat) * (- (4 / 5)) + (4 / 5) * (3 / 5) = 0 ∧
    (4 : Rat) / (4 + 1) = 4 / 5 ∧ (1 : Rat) / (4 + 1) = 1 / 5 ∧
    (4 / 5 : Rat) ≠ 1 / 2 ∧ (1 / 5 : Rat) ≠ 1 / 2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [Rat.div_def] <;> grind

/-- Complete labeled nontrivial bipartition count for `n = 4` parties:
`2^4 - 2 = 14` labeled cuts, `7` complementary pairs. -/
theorem complete_labeled_partitions_four :
    (2 : Nat) ^ 4 - 2 = 14 ∧ ((2 : Nat) ^ 4 - 2) / 2 = 7 := by
  decide

/-! ## 12. Minimum-support-function identity for convex unions -/

/-- Abstract minimum-support-function identity: if for every direction the
support function of a convex union K = A ∪ B is `h_K = max h_A h_B` and that
of the intersection D = A ∩ B is `h_D = min h_A h_B`, then
`h_A + h_B = h_K + h_D` pointwise.  This is the exact algebraic core of the
convex-union valuation step used in the Conjecture F triangulation argument. -/
theorem support_union_min_identity (α : Type) (hA hB hK hD : α → Rat)
    (hK_eq : ∀ w, hK w = max (hA w) (hB w))
    (hD_eq : ∀ w, hD w = min (hA w) (hB w)) (w : α) :
    hA w + hB w = hK w + hD w := by
  rw [hK_eq w, hD_eq w]
  by_cases h : hA w ≤ hB w <;> simp [Rat.max_def, Rat.min_def, h] <;> grind

/-- Integer planar point for the explicit convex-union support instance. -/
structure Vec2I where
  x : Int
  y : Int
deriving DecidableEq

namespace Vec2I
def dot (u v : Vec2I) : Int := u.x * v.x + u.y * v.y
end Vec2I

def triSuppI (p q r : Vec2I) (w : Vec2I) : Int :=
  max (max (Vec2I.dot p w) (Vec2I.dot q w)) (Vec2I.dot r w)

def segSuppI (p q : Vec2I) (w : Vec2I) : Int :=
  max (Vec2I.dot p w) (Vec2I.dot q w)

def sqI0 : Vec2I := ⟨0, 0⟩
def sqI1 : Vec2I := ⟨1, 0⟩
def sqI2 : Vec2I := ⟨1, 1⟩
def sqI3 : Vec2I := ⟨0, 1⟩

/-- Concrete convex-union support identity for the unit square split along
the diagonal (0,0)-(1,1) into triangles A = conv{(0,0),(1,0),(1,1)},
B = conv{(0,0),(1,1),(0,1)} with D = conv{(0,0),(1,1)}; checked in four
integer directions (east, north, northeast, and mixed). -/
theorem square_split_support_identity :
    (triSuppI sqI0 sqI1 sqI2 ⟨1, 0⟩ + triSuppI sqI0 sqI2 sqI3 ⟨1, 0⟩ =
      max (Vec2I.dot sqI1 ⟨1, 0⟩) (max (Vec2I.dot sqI3 ⟨1, 0⟩) (Vec2I.dot sqI2 ⟨1, 0⟩)) +
        segSuppI sqI0 sqI2 ⟨1, 0⟩) ∧
    (triSuppI sqI0 sqI1 sqI2 ⟨0, 1⟩ + triSuppI sqI0 sqI2 sqI3 ⟨0, 1⟩ =
      max (Vec2I.dot sqI1 ⟨0, 1⟩) (max (Vec2I.dot sqI3 ⟨0, 1⟩) (Vec2I.dot sqI2 ⟨0, 1⟩)) +
        segSuppI sqI0 sqI2 ⟨0, 1⟩) ∧
    (triSuppI sqI0 sqI1 sqI2 ⟨1, 1⟩ + triSuppI sqI0 sqI2 sqI3 ⟨1, 1⟩ =
      max (Vec2I.dot sqI1 ⟨1, 1⟩) (max (Vec2I.dot sqI3 ⟨1, 1⟩) (Vec2I.dot sqI2 ⟨1, 1⟩)) +
        segSuppI sqI0 sqI2 ⟨1, 1⟩) ∧
    (triSuppI sqI0 sqI1 sqI2 ⟨-1, 2⟩ + triSuppI sqI0 sqI2 sqI3 ⟨-1, 2⟩ =
      max (Vec2I.dot sqI1 ⟨-1, 2⟩) (max (Vec2I.dot sqI3 ⟨-1, 2⟩) (Vec2I.dot sqI2 ⟨-1, 2⟩)) +
        segSuppI sqI0 sqI2 ⟨-1, 2⟩) := by
  decide

end Round17
end ContextualProofs
