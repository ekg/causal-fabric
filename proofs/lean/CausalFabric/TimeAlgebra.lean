import Mathlib

/-!
# Finite time algebra: linear extensions, additive support, Rule-90 cancellation, cut capacity

Self-contained Lean companion for the Wave-2/Wave-3 finite core of
*Computation as Spacetime*.  Four load-bearing files are collected here:

1. **Finite linear extensions and retiming.**  The causal partial order is the
   intersection of all linear extensions; incomparable pairs admit extensions
   in both orders; strictly increasing reparameterizations of a discrete clock
   preserve the induced temporal order.  The two-event antichain is an explicit
   finite non-vacuous witness (Szpilrajn 1930; Lamport 1978, §2).
2. **Additive Boolean rules (degree-1 ANF) and essential support.**  For the
   finite class of additive Boolean rules `c ⊕ ∑ aᵢ xᵢ` over `ZMod 2`, a
   variable is essential iff its ANF coefficient is nonzero.  Rules 90, 150
   and 204 of T6 §2.2 are explicit instances: Rule 90 has fictitious centre,
   Rule 150 has all three essential, Rule 204 has only the centre essential
   (T6 Thm 2(1); Shmulevich–Kauffman 2004).
3. **Rule-90 cancellation is non-transitive.**  Over `ℤ`, `step90` sends an
   impulse at `0` to `±1` in one step, and each of `±1` back to `0` in one
   step, but after two steps the coefficient of `x₀` at site `0` vanishes:
   `run90 2 x i = x (i-2) ≠ x (i+2)`.  This is the exact finite witness for
   T6 Thm 3(3) (Lucas's theorem / binomial cancellation mod 2).
4. **Finite frontier cut bound behind T2 Thm 3.2.**  If the boundary signature
   of `k` events, each carrying at most `b` bits, injectively separates all
   `2^n` values of the `X`-register, then `n ≤ k * b` (and `n ≤ k` for
   one-bit events).  The `n` parallel one-bit channels are the tight witness.

All statements use only standard Lean axioms; `#print axioms` is at the end.
-/

noncomputable section
open Classical

namespace CausalFabric.TimeAlgebra

/-! ## 1. Linear extensions and retiming -/

section LinearExtensions

variable {α : Type*} [PartialOrder α]

/-- A linear extension of `≤` is a total order relation `L` on `α` extending `≤`. -/
def IsLinearExtension (L : α → α → Prop) : Prop :=
  IsLinearOrder α L ∧ ∀ a b : α, a ≤ b → L a b

/-- Two events are incomparable in the causal partial order. -/
def Incomparable (x y : α) : Prop := ¬ x ≤ y ∧ ¬ y ≤ x

private lemma addRel_isPartialOrder {x y : α} (hxy : ¬ x ≤ y) :
    IsPartialOrder α (fun a b => a ≤ b ∨ (a ≤ y ∧ x ≤ b)) := by
  refine { refl := ?_, trans := ?_, antisymm := ?_ }
  · intro a; exact Or.inl le_rfl
  · intro a b c hab hbc
    rcases hab with hab | ⟨hay, hxb⟩
    · rcases hbc with hbc | ⟨hby, hxc⟩
      · exact Or.inl (le_trans hab hbc)
      · exact Or.inr ⟨le_trans hab hby, hxc⟩
    · rcases hbc with hbc | ⟨hby, hxc⟩
      · exact Or.inr ⟨hay, le_trans hxb hbc⟩
      · exact Or.inr ⟨hay, hxc⟩
  · intro a b hab hba
    rcases hab with hab | ⟨hay, hxb⟩
    · rcases hba with hba | ⟨hby, hxa⟩
      · exact le_antisymm hab hba
      · exact False.elim (hxy (le_trans hxa (le_trans hab hby)))
    · rcases hba with hba | ⟨hby, hxa⟩
      · exact False.elim (hxy (le_trans hxb (le_trans hba hay)))
      · exact False.elim (hxy (le_trans hxa hay))

/-- For any pair with `¬ x ≤ y`, some linear extension places `y` before `x`.
Uses Szpilrajn's order-extension theorem (`extend_partialOrder`, valid for all
partial orders; the finite case is topological sorting). -/
theorem exists_linearExtension_of_not_le {x y : α} (hxy : ¬ x ≤ y) :
    ∃ L : α → α → Prop, IsLinearExtension L ∧ L y x ∧ ¬ L x y := by
  by_cases hyx : y ≤ x
  · obtain ⟨L, hLlin, hLext⟩ := extend_partialOrder ((· ≤ ·) : α → α → Prop)
    have hL : IsLinearExtension L := ⟨hLlin, fun a b hab => hLext a b hab⟩
    have hyLx : L y x := hLext y x hyx
    have hnot : ¬ L x y := by
      intro hLxy
      exact hxy (le_of_eq (hLlin.antisymm x y hLxy hyLx))
    exact ⟨L, hL, hyLx, hnot⟩
  · let r : α → α → Prop := fun a b => a ≤ b ∨ (a ≤ y ∧ x ≤ b)
    have hr : IsPartialOrder α r := addRel_isPartialOrder hxy
    obtain ⟨L, hLlin, hLext⟩ := @extend_partialOrder α r hr
    have hL : IsLinearExtension L := ⟨hLlin, fun a b hab => hLext a b (Or.inl hab)⟩
    have hyLx : L y x := hLext y x (Or.inr ⟨le_refl y, le_refl x⟩)
    have hnot : ¬ L x y := by
      intro hLxy
      exact hxy (le_of_eq (hLlin.antisymm x y hLxy hyLx))
    exact ⟨L, hL, hyLx, hnot⟩

/-- **Causal order = intersection of all linear extensions.** -/
theorem le_iff_all_linearExtensions (x y : α) :
    x ≤ y ↔ ∀ L : α → α → Prop, IsLinearExtension L → L x y := by
  constructor
  · intro hxy L hL; exact hL.2 x y hxy
  · intro hall
    by_contra hxy
    obtain ⟨L, hL, _, hnot⟩ := exists_linearExtension_of_not_le hxy
    exact hnot (hall L hL)

/-- The intersection of all admissible linear extensions, as a relation. -/
def linExtIntersection (x y : α) : Prop :=
  ∀ L : α → α → Prop, IsLinearExtension L → L x y

/-- Literal intersection form `≤ = ⋂ Lin(α)`. -/
theorem causalOrder_eq_intersection :
    (fun x y : α => x ≤ y) = linExtIntersection := by
  funext x y
  exact propext (le_iff_all_linearExtensions x y)

/-- Every incomparable pair is ordered both ways by suitable linear extensions. -/
theorem exists_linearExtensions_both_ways {x y : α} (h : Incomparable x y) :
    ∃ L₁ L₂ : α → α → Prop,
      IsLinearExtension L₁ ∧ IsLinearExtension L₂ ∧ L₁ y x ∧ L₂ x y := by
  obtain ⟨L₁, hL₁, hyx, -⟩ := exists_linearExtension_of_not_le h.1
  obtain ⟨L₂, hL₂, hxy, -⟩ := exists_linearExtension_of_not_le h.2
  exact ⟨L₁, L₂, hL₁, hL₂, hyx, hxy⟩

/-- A numerical clock strictly respecting causal order. -/
def IsStrictClock (t : α → ℕ) : Prop :=
  ∀ ⦃x y : α⦄, x < y → t x < t y

/-- A strictly increasing reparameterization of discrete time. -/
def IsStrictRetiming (f : ℕ → ℕ) : Prop :=
  ∀ ⦃a b : ℕ⦄, a < b → f a < f b

theorem retiming_clock {t : α → ℕ} {f : ℕ → ℕ}
    (ht : IsStrictClock t) (hf : IsStrictRetiming f) :
    IsStrictClock (f ∘ t) := fun _ _ hxy => hf (ht hxy)

theorem comp_lt_iff_of_strictRetiming {f : ℕ → ℕ} (hf : IsStrictRetiming f)
    (a b : ℕ) : f a < f b ↔ a < b := by
  constructor
  · intro h
    rcases lt_trichotomy a b with hab | rfl | hba
    · exact hab
    · exact absurd h (lt_irrefl _)
    · exact (lt_asymm h (hf hba)).elim
  · exact fun h => hf h

omit [PartialOrder α] in
/-- **Retiming invariance.**  Strictly increasing reparameterizations preserve
the induced temporal order exactly. -/
theorem retiming_invariant {t : α → ℕ} {f : ℕ → ℕ} (hf : IsStrictRetiming f)
    (x y : α) : (f ∘ t) x < (f ∘ t) y ↔ t x < t y :=
  comp_lt_iff_of_strictRetiming hf (t x) (t y)

theorem retiming_clock_iff {t : α → ℕ} {f : ℕ → ℕ} (hf : IsStrictRetiming f) :
    IsStrictClock (f ∘ t) ↔ IsStrictClock t :=
  ⟨fun h x y hxy => (comp_lt_iff_of_strictRetiming hf (t x) (t y)).1 (h hxy),
    fun ht => retiming_clock ht hf⟩

/-- Equal clock readings cannot be causally ordered. -/
theorem clock_fiber_antichain {t : α → ℕ} (ht : IsStrictClock t)
    {x y : α} (h : t x = t y) : ¬ x < y ∧ ¬ y < x := by
  constructor
  · intro hlt; have := ht hlt; omega
  · intro hlt; have := ht hlt; omega

end LinearExtensions

/-! ### Smallest finite non-vacuous witness: the two-event antichain -/

inductive TwoAntichain : Type
  | a | b
  deriving DecidableEq, Fintype

namespace TwoAntichain

instance : PartialOrder TwoAntichain where
  le x y := x = y
  le_refl := by intro x; rfl
  le_trans := by intro x y z h₁ h₂; exact h₁.trans h₂
  le_antisymm := by intro x y h₁ _; exact h₁

instance : DecidableRel (fun x y : TwoAntichain => x ≤ y) := fun x y => by
  change Decidable (x = y); infer_instance

instance : DecidableRel (fun x y : TwoAntichain => x < y) := fun x y =>
  decidable_of_iff (x ≤ y ∧ x ≠ y) lt_iff_le_and_ne.symm

theorem a_b_incomparable : Incomparable a b := by
  constructor <;> decide

/-- Exact finite check of both-ways extension existence. -/
theorem linearExtensions_both_ways :
    ∃ L₁ L₂ : TwoAntichain → TwoAntichain → Prop,
      IsLinearExtension L₁ ∧ IsLinearExtension L₂ ∧ L₁ b a ∧ L₂ a b :=
  exists_linearExtensions_both_ways a_b_incomparable

/-- Intersection theorem checked on the finite witness. -/
theorem le_iff_all_linearExtensions_finite :
    a ≤ b ↔ ∀ L : TwoAntichain → TwoAntichain → Prop,
      IsLinearExtension L → L a b :=
  le_iff_all_linearExtensions a b

/-- The constant clock and a concrete retiming are invariant on the witness. -/
theorem retiming_example (x y : TwoAntichain) :
    ((fun n : ℕ => 2 * n + 3) ∘ (fun _ : TwoAntichain => (0 : ℕ))) x <
      ((fun n : ℕ => 2 * n + 3) ∘ (fun _ : TwoAntichain => (0 : ℕ))) y ↔
      (fun _ : TwoAntichain => (0 : ℕ)) x < (fun _ : TwoAntichain => (0 : ℕ)) y :=
  retiming_invariant (t := fun _ : TwoAntichain => (0 : ℕ))
    (f := fun n : ℕ => 2 * n + 3)
    (by intro a b hab; change 2 * a + 3 < 2 * b + 3; omega) x y

end TwoAntichain

/-! ## 2. Additive Boolean rules (degree-1 ANF) and essential support -/

section AdditiveRules

/-- Boolean value as `0/1` in `ZMod 2`. -/
def bit : Bool → ZMod 2 := fun b => if b then 1 else 0

lemma zmod2_eq_one_of_ne_zero (a : ZMod 2) (h : a ≠ 0) : a = 1 := by
  revert a; decide

/-- Over `ZMod 2`, adding `1` toggles whether an expression equals `1`. -/
lemma zmod2_decide_add_one_ne (P : ZMod 2) :
    decide (P + 1 = 1) ≠ decide (P = 1) := by
  revert P; decide

lemma bit_not (b : Bool) : bit (!b) = bit b + 1 := by
  cases b <;> decide

/-- A finite additive Boolean rule `c ⊕ ∑ᵢ aᵢ xᵢ`, i.e. a degree-≤1 ANF. -/
structure AdditiveRule (n : ℕ) where
  const : ZMod 2
  coeff : Fin n → ZMod 2

/-- A variable `i` is essential if flipping it in some context changes output. -/
def Essential {n : ℕ} (f : (Fin n → Bool) → Bool) (i : Fin n) : Prop :=
  ∃ x : Fin n → Bool, f x ≠ f (Function.update x i (! x i))

namespace AdditiveRule

variable {n : ℕ}

/-- Evaluation of the additive rule on a Boolean assignment. -/
def eval (r : AdditiveRule n) (x : Fin n → Bool) : Bool :=
  (r.const + ∑ i, r.coeff i * bit (x i)) = 1

/-- The degree-1 ANF support (coefficient support). -/
def anfSupport (r : AdditiveRule n) : Finset (Fin n) :=
  Finset.univ.filter (fun i => r.coeff i ≠ 0)

lemma sum_update_coeff (r : AdditiveRule n) (x : Fin n → Bool) (i : Fin n) :
    (∑ j, r.coeff j * bit (Function.update x i (! x i) j))
      = (∑ j, r.coeff j * bit (x j)) + r.coeff i := by
  have h1 :
      (∑ j : Fin n, r.coeff j * bit (Function.update x i (! x i) j))
        = r.coeff i * bit (! x i) +
            ∑ j ∈ Finset.univ \ {i}, r.coeff j * bit (x j) := by
    have hsum := Finset.sum_update_of_mem (s := (Finset.univ : Finset (Fin n)))
      (i := i) (Finset.mem_univ i) (fun j => r.coeff j * bit (x j))
      (r.coeff i * bit (! x i))
    rw [← hsum]
    refine Finset.sum_congr rfl ?_
    intro j _
    by_cases hji : j = i
    · subst hji; simp [Function.update_self]
    · simp [Function.update_of_ne hji]
  have h2 :
      (∑ j : Fin n, r.coeff j * bit (x j))
        = r.coeff i * bit (x i) +
            ∑ j ∈ Finset.univ \ {i}, r.coeff j * bit (x j) := by
    have hsum := Finset.sum_update_of_mem (s := (Finset.univ : Finset (Fin n)))
      (i := i) (Finset.mem_univ i) (fun j => r.coeff j * bit (x j))
      (r.coeff i * bit (x i))
    rw [← hsum]
    refine Finset.sum_congr rfl ?_
    intro j _
    by_cases hji : j = i
    · subst hji; simp
    · simp [hji]
  rw [h1, h2, bit_not]
  ring

/-- **ANF/additive essential-support theorem.**  In the finite class of
degree-≤1 ANF rules, a variable is essential exactly when its ANF coefficient
is nonzero. -/
theorem essential_iff_coeff_ne_zero (r : AdditiveRule n) (i : Fin n) :
    Essential r.eval i ↔ r.coeff i ≠ 0 := by
  constructor
  · intro h
    by_contra hzero
    rcases h with ⟨x, hx⟩
    apply hx
    have hs := sum_update_coeff r x i
    simp only [eval, hs, hzero, add_zero]
  · intro hne
    let x0 : Fin n → Bool := fun _ => false
    refine ⟨x0, ?_⟩
    have hne' : r.coeff i = 1 := zmod2_eq_one_of_ne_zero _ hne
    have hupd : r.eval (Function.update x0 i (! x0 i)) =
        decide ((r.const + ∑ j, r.coeff j * bit (x0 j)) + r.coeff i = 1) := by
      rw [eval, sum_update_coeff r x0 i, add_assoc]
    rw [hupd, hne']
    have hbase : r.eval x0 =
        decide (r.const + ∑ j, r.coeff j * bit (x0 j) = 1) := rfl
    rw [hbase]
    exact (zmod2_decide_add_one_ne _).symm

/-- The essential set is exactly the ANF support. -/
theorem essential_iff_mem_anfSupport (r : AdditiveRule n) (i : Fin n) :
    Essential r.eval i ↔ i ∈ r.anfSupport := by
  rw [essential_iff_coeff_ne_zero]
  simp [anfSupport]

/-- All variables are essential iff the ANF support is full. -/
theorem all_essential_iff_anfSupport_univ (r : AdditiveRule n) :
    (∀ i, Essential r.eval i) ↔ r.anfSupport = Finset.univ := by
  constructor
  · intro h
    ext i
    simp [← essential_iff_mem_anfSupport r i, h i]
  · intro h i
    rw [essential_iff_mem_anfSupport]
    simp [h]

end AdditiveRule

/-- Rule 90 on the 3-cell radius-1 scope: left ⊕ right; centre fictitious. -/
def rule90 : AdditiveRule 3 :=
  { const := 0, coeff := fun i => if i = 1 then 0 else 1 }

/-- Rule 150: left ⊕ centre ⊕ right. -/
def rule150 : AdditiveRule 3 :=
  { const := 0, coeff := fun _ => 1 }

/-- Rule 204: centre only; both sides fictitious despite radius-1 padding. -/
def rule204 : AdditiveRule 3 :=
  { const := 0, coeff := fun i => if i = 1 then 1 else 0 }

theorem rule90_essential_support :
    Essential rule90.eval 0 ∧ ¬ Essential rule90.eval 1 ∧ Essential rule90.eval 2 := by
  refine ⟨?_, ?_, ?_⟩
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide

theorem rule150_all_essential :
    ∀ i : Fin 3, Essential rule150.eval i := by
  intro i
  rw [AdditiveRule.essential_iff_coeff_ne_zero]
  fin_cases i <;> decide

theorem rule204_essential_support :
    ¬ Essential rule204.eval 0 ∧ Essential rule204.eval 1 ∧ ¬ Essential rule204.eval 2 := by
  refine ⟨?_, ?_, ?_⟩
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide
  · rw [AdditiveRule.essential_iff_coeff_ne_zero]; decide

end AdditiveRules

/-! ## 3. Rule-90 cancellation: exact finite non-transitivity witness -/

section Rule90

/-- One synchronous Rule-90 step on `ℤ`: `xᵢ ↦ x_{i-1} ⊕ x_{i+1}`
(represented by `≠` on `Bool`). -/
def step90 (x : ℤ → Bool) (i : ℤ) : Bool := x (i - 1) ≠ x (i + 1)

/-- Two-step Rule-90 evolution.  The coefficient at the centre cancels. -/
theorem step90_two (x : ℤ → Bool) (i : ℤ) :
    step90 (step90 x) i = (x (i - 2) ≠ x (i + 2)) := by
  have e1 : i - 1 - 1 = i - 2 := by ring
  have e2 : i + 1 + 1 = i + 2 := by ring
  simp only [step90, e1, e2]
  by_cases h1 : x (i - 2) <;> by_cases h2 : x i <;>
    by_cases h3 : x (i + 2) <;> simp [h1, h2, h3]

/-- `t`-step synchronous Rule-90 evolution. -/
def run90 : ℕ → (ℤ → Bool) → (ℤ → Bool)
  | 0, x => x
  | n + 1, x => step90 (run90 n x)

/-- Initial configuration with a single `1` at `i` (all other cells `0`). -/
def single (i : ℤ) : ℤ → Bool := fun j => decide (j = i)

/-- The all-zero initial configuration. -/
def zero90 : ℤ → Bool := fun _ => false

/-- Total effective influence of an initial impulse at `i` on site `j` after
`t` Rule-90 steps, computed by comparing against the all-zero history. -/
def Inf (t : ℕ) (i j : ℤ) : Prop :=
  run90 t (single i) j ≠ run90 t zero90 j

theorem run90_one (x : ℤ → Bool) : run90 1 x = step90 x := rfl

theorem run90_two (x : ℤ → Bool) (i : ℤ) :
    run90 2 x i = (x (i - 2) ≠ x (i + 2)) := by
  change step90 (step90 x) i = _
  exact step90_two x i

theorem run90_zero (t : ℕ) : run90 t zero90 = zero90 := by
  induction t with
  | zero => rfl
  | succ n ih =>
      funext i
      simp [run90, step90, ih, zero90]

-- Exact finite influence table (one- and two-step values are kernel-checked).
theorem inf_0_to_neg1 : Inf 1 0 (-1) := by
  simp [Inf, run90_one, step90, single, zero90]

theorem inf_0_to_pos1 : Inf 1 0 1 := by
  simp [Inf, run90_one, step90, single, zero90]

theorem inf_neg1_to_0 : Inf 1 (-1) 0 := by
  simp [Inf, run90_one, step90, single, zero90]

theorem inf_pos1_to_0 : Inf 1 1 0 := by
  simp [Inf, run90_one, step90, single, zero90]

/-- The cancellation: `(0,0)` has effective influence on `(±1,1)` and each of
those has effective influence on `(0,2)`, yet `(0,0)` does **not** influence
`(0,2)`.  Effective influence is therefore non-transitive. -/
theorem rule90_effective_influence_not_transitive :
    Inf 1 0 (-1) ∧ Inf 1 (-1) 0 ∧ Inf 1 0 1 ∧ Inf 1 1 0 ∧ ¬ Inf 2 0 0 := by
  refine ⟨inf_0_to_neg1, inf_neg1_to_0, inf_0_to_pos1, inf_pos1_to_0, ?_⟩
  simp [Inf, run90_two, single, zero90]

/-- Exact two-step cancellation formula on the impulse: site `0` sees only
the two boundary cells `-2` and `+2`, never the original cell `0`. -/
theorem run90_two_impulse_zero :
    run90 2 (single 0) 0 = false ∧ run90 2 zero90 0 = false := by
  simp [run90_two, single, zero90]

end Rule90

/-! ## 4. Finite frontier cut bound behind T2 Theorem 3.2 -/

section Frontier

/-- **One-bit frontier cut bound.**  An injective boundary signature from the
`2ⁿ` values of the `X`-register to `k` one-bit boundary events requires
`n ≤ k`.  This is the information-theoretic content of the `EQₙ` cut bound in
T2 Thm 3.2 when `B = 1`. -/
theorem frontier_cut_bound_onebit {n k : ℕ}
    (msg : (Fin n → Bool) → (Fin k → Bool))
    (hinj : Function.Injective msg) : n ≤ k := by
  have h := Fintype.card_le_of_injective msg hinj
  simp only [Fintype.card_fun, Fintype.card_fin, Fintype.card_bool] at h
  exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).mp h

/-- **Bit-capacity frontier bound.**  If each of `k` boundary events carries a
symbol in `Fin (2^b)` (at most `b` bits), injectivity on the `2ⁿ` `X`-inputs
forces `n ≤ k * b`. -/
theorem frontier_cut_bound_bits {n k b : ℕ}
    (msg : (Fin n → Bool) → (Fin k → Fin (2 ^ b)))
    (hinj : Function.Injective msg) : n ≤ k * b := by
  have h := Fintype.card_le_of_injective msg hinj
  simp only [Fintype.card_fun, Fintype.card_fin, Fintype.card_bool] at h
  have h' : (2 : ℕ) ^ n ≤ (2 : ℕ) ^ (b * k) := by
    simpa [← pow_mul, mul_comm] using h
  have hnk := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).mp h'
  simpa [mul_comm] using hnk

/-- Tight witness: `n` parallel one-bit channels `x ↦ (x₀,…,xₙ₋₁)`. -/
def eqChannel (n : ℕ) (x : Fin n → Bool) : Fin n → Bool := x

theorem eqChannel_injective (n : ℕ) : Function.Injective (eqChannel n) :=
  fun _ _ h => h

/-- The bound is attained with equality (`n = n * 1`) for every `n`. -/
theorem frontier_cut_bound_tight (n : ℕ) :
    Function.Injective (eqChannel n) ∧ n ≤ n * 1 :=
  ⟨eqChannel_injective n, by simp⟩

end Frontier

/-! ## 5. Axiom audit -/

#print axioms CausalFabric.TimeAlgebra.le_iff_all_linearExtensions
#print axioms CausalFabric.TimeAlgebra.causalOrder_eq_intersection
#print axioms CausalFabric.TimeAlgebra.exists_linearExtensions_both_ways
#print axioms CausalFabric.TimeAlgebra.retiming_invariant
#print axioms CausalFabric.TimeAlgebra.TwoAntichain.linearExtensions_both_ways
#print axioms CausalFabric.TimeAlgebra.TwoAntichain.retiming_example
#print axioms CausalFabric.TimeAlgebra.AdditiveRule.essential_iff_coeff_ne_zero
#print axioms CausalFabric.TimeAlgebra.AdditiveRule.essential_iff_mem_anfSupport
#print axioms CausalFabric.TimeAlgebra.rule90_essential_support
#print axioms CausalFabric.TimeAlgebra.rule150_all_essential
#print axioms CausalFabric.TimeAlgebra.rule204_essential_support
#print axioms CausalFabric.TimeAlgebra.step90_two
#print axioms CausalFabric.TimeAlgebra.rule90_effective_influence_not_transitive
#print axioms CausalFabric.TimeAlgebra.run90_two_impulse_zero
#print axioms CausalFabric.TimeAlgebra.frontier_cut_bound_onebit
#print axioms CausalFabric.TimeAlgebra.frontier_cut_bound_bits
#print axioms CausalFabric.TimeAlgebra.frontier_cut_bound_tight

end CausalFabric.TimeAlgebra
