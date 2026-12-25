import Mathlib

/-!
# Causal delay: finite-horizon collision recurrence and upper bound

This module formalizes the clock-free/finite-average collision recurrence used
for the Round-24 delayed-compatibility theorem.  It does not assume a probability
space or a global time coordinate: histories are finite lists of source
symbols, `avgE` is an exact finite average over `Fin (q*q)`, and the horizon
bound is proved by elementary induction.  The limiting step uses `b=1/q`,
`0<b<1` and the elementary bound `q^L >= L` for `L>=1.
-/

namespace NecessaryOrganizationMathlib
namespace CausalDelay

noncomputable section

open scoped BigOperators

/-- Exact finite average of a real-valued function on a finite type. -/
def avgE {α : Type*} [Fintype α] (f : α → ℝ) : ℝ :=
  (∑ x : α, f x) / (Fintype.card α : ℝ)

theorem avgE_le {α : Type*} [Fintype α] [Nonempty α] {f : α → ℝ} {B : ℝ}
    (h : ∀ x, f x ≤ B) : avgE f ≤ B := by
  have hcard : (0 : ℝ) < (Fintype.card α : ℝ) := by
    exact_mod_cast Fintype.card_pos
  have hsum : (∑ x : α, f x) ≤ ∑ _x : α, B := by
    exact Finset.sum_le_sum (fun x _ => h x)
  have hsum' : (∑ x : α, f x) ≤ (Fintype.card α : ℝ) * B := by
    simpa [Finset.sum_const, nsmul_eq_mul] using hsum
  unfold avgE
  rw [div_le_iff₀ hcard]
  simpa [mul_comm] using hsum'

/-- A terminal bound iterated `L` times by `X ↦ a + b X`. -/
def iterBound (a b m : ℝ) : Nat → ℝ
  | 0 => m
  | L + 1 => a + b * iterBound a b m L

theorem iterBound_sub_fixed (a b m : ℝ) (hb1 : b ≠ 1) (L : Nat) :
    iterBound a b m L - a / (1 - b) =
      b ^ L * (m - a / (1 - b)) := by
  have hb1' : (1 - b) ≠ 0 := by
    intro h
    apply hb1
    linarith
  induction L with
  | zero => simp [iterBound]
  | succ L ih =>
      unfold iterBound
      calc
        a + b * iterBound a b m L - a / (1 - b)
            = b * (iterBound a b m L - a / (1 - b)) := by
                field_simp [hb1']
                ring
        _ = b * (b ^ L * (m - a / (1 - b))) := by rw [ih]
        _ = b ^ (L + 1) * (m - a / (1 - b)) := by ring

theorem iterBound_le_fixed_add (a b m : ℝ) (hb0 : 0 ≤ b) (hb1 : b < 1) (L : Nat) :
    iterBound a b m L ≤ a / (1 - b) + |m - a / (1 - b)| * b ^ L := by
  have hbne : b ≠ 1 := by linarith
  have hpow : 0 ≤ b ^ L := pow_nonneg hb0 L
  have h := iterBound_sub_fixed a b m hbne L
  have habs : b ^ L * (m - a / (1 - b)) ≤ |m - a / (1 - b)| * b ^ L := by
    have h1 : (m - a / (1 - b)) ≤ |m - a / (1 - b)| := le_abs_self _
    nlinarith
  linarith

theorem collision_horizon_bound {q : Nat} (hq : 2 ≤ q) (a b m : ℝ)
    (hb0 : 0 ≤ b) (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ a + b * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ m) :
    ∀ (h : List (Fin (q * q))) (L : Nat), C h ≤ iterBound a b m L := by
  haveI : Nonempty (Fin (q * q)) := ⟨⟨0, by
    have hqpos : 0 < q := by omega
    exact Nat.mul_pos hqpos hqpos⟩⟩
  intro h L
  induction L generalizing h with
  | zero => simpa [iterBound] using hbound h
  | succ L ih =>
      have hstep : C h ≤ a + b * avgE (fun x : Fin (q * q) => C (h ++ [x])) := hrec h
      have havg : avgE (fun x : Fin (q * q) => C (h ++ [x])) ≤ iterBound a b m L := by
        apply avgE_le
        intro x
        exact ih (h ++ [x])
      have hmul : b * avgE (fun x : Fin (q * q) => C (h ++ [x])) ≤ b * iterBound a b m L := by
        exact mul_le_mul_of_nonneg_left havg hb0
      unfold iterBound
      linarith

theorem pow_nat_le_pow_two (L : Nat) : (L : ℝ) ≤ (2 : ℝ) ^ L := by
  induction L with
  | zero => norm_num
  | succ L ih =>
      rcases Nat.eq_zero_or_pos L with rfl | hL
      · norm_num
      · have hLr : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
        have hpow : (1 : ℝ) ≤ (2 : ℝ) ^ L := one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 2)
        have h2L : (L : ℝ) + 1 ≤ 2 * (L : ℝ) := by linarith
        calc
          ((L + 1 : Nat) : ℝ) = (L : ℝ) + 1 := by norm_num
          _ ≤ 2 * (L : ℝ) := h2L
          _ ≤ 2 * (2 : ℝ) ^ L := by nlinarith
          _ = (2 : ℝ) ^ (L + 1) := by ring

theorem q_pow_ge_nat {q : Nat} (hq : 2 ≤ q) {L : Nat} (_hL : 1 ≤ L) :
    (L : ℝ) ≤ (q : ℝ) ^ L := by
  have hq2 : (2 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
  have hq0 : (0 : ℝ) ≤ (q : ℝ) := by positivity
  have hbase : (L : ℝ) ≤ (2 : ℝ) ^ L := pow_nat_le_pow_two L
  have hmono : (2 : ℝ) ^ L ≤ (q : ℝ) ^ L := pow_le_pow_left₀ (by norm_num) hq2 L
  linarith

theorem inv_pow_le_inv_nat {q : Nat} (hq : 2 ≤ q) {L : Nat} (hL : 1 ≤ L) :
    ((q : ℝ)⁻¹) ^ L ≤ (L : ℝ)⁻¹ := by
  have hqpos : (0 : ℝ) < (q : ℝ) := by exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hq)
  have hLpos : (0 : ℝ) < (L : ℝ) := by exact_mod_cast hL
  have hpow : (L : ℝ) ≤ (q : ℝ) ^ L := q_pow_ge_nat hq hL
  rw [inv_pow, inv_eq_one_div, inv_eq_one_div]
  exact one_div_le_one_div_of_le hLpos hpow

theorem collision_limit_bound {q : Nat} (hq : 2 ≤ q) (a m : ℝ)
    (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ a + ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ m) :
    ∀ h, C h ≤ a / (1 - (q : ℝ)⁻¹) := by
  intro h
  have hqpos : (0 : ℝ) < (q : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hq)
  have hb0 : 0 ≤ ((q : ℝ)⁻¹) := by positivity
  have hb1 : ((q : ℝ)⁻¹) < 1 := by
    rw [inv_lt_one₀ hqpos]
    exact_mod_cast (lt_of_lt_of_le (by decide : 1 < 2) hq)
  apply le_of_forall_pos_le_add
  intro eps heps
  set K : ℝ := a / (1 - (q : ℝ)⁻¹)
  by_cases hD0 : |m - K| = 0
  · have hmK : m = K := by
      have hzero : m - K = 0 := abs_eq_zero.mp hD0
      linarith
    have hb := collision_horizon_bound hq a ((q : ℝ)⁻¹) m hb0 C hrec hbound h 0
    have hiter : C h ≤ m := by
      simpa [iterBound] using hb
    linarith
  · have hDpos : 0 < |m - K| := lt_of_le_of_ne (abs_nonneg _) (Ne.symm hD0)
    obtain ⟨L0, hL0⟩ := exists_nat_gt (|m - K| / eps)
    let L : Nat := max 1 L0
    have hL1 : 1 ≤ L := le_max_left _ _
    have hLge : |m - K| / eps < (L : ℝ) := by
      have hle : (L0 : ℝ) ≤ (L : ℝ) := by
        exact_mod_cast le_max_right 1 L0
      exact lt_of_lt_of_le hL0 hle
    have hLpos : (0 : ℝ) < (L : ℝ) := by
      exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 1) hL1)
    have hmul : |m - K| < eps * (L : ℝ) := by
      have := (div_lt_iff₀ heps).mp hLge
      simpa [mul_comm] using this
    have hratio : |m - K| * (L : ℝ)⁻¹ < eps := by
      have hdiv : |m - K| / (L : ℝ) < eps := (div_lt_iff₀ hLpos).2 hmul
      simpa [div_eq_mul_inv] using hdiv
    have hhor := collision_horizon_bound hq a ((q : ℝ)⁻¹) m hb0 C hrec hbound h L
    have hiter := iterBound_le_fixed_add a ((q : ℝ)⁻¹) m hb0 hb1 L
    have hinv := inv_pow_le_inv_nat hq hL1
    have hpow_mul : |m - K| * ((q : ℝ)⁻¹) ^ L ≤ |m - K| * (L : ℝ)⁻¹ := by
      exact mul_le_mul_of_nonneg_left hinv (abs_nonneg _)
    have hK : K = a / (1 - (q : ℝ)⁻¹) := rfl
    change C h ≤ K + eps
    have hiterK : iterBound a ((q : ℝ)⁻¹) m L ≤ K + |m - K| * ((q : ℝ)⁻¹) ^ L := by
      simpa [K] using hiter
    linarith

theorem collision_upper_bound {q D m : Nat} (hq : 2 ≤ q)
    (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ (1 - ((q : ℝ)⁻¹) ^ 2) +
      ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ (m : ℝ))
    (hlower : (m : ℝ) / ((q : ℝ) ^ (D + 1)) ≤ C []) :
    (m : ℝ) ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D := by
  have hqpos : (0 : ℝ) < (q : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hq)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hqpos
  have hlim := collision_limit_bound hq (1 - ((q : ℝ)⁻¹) ^ 2) (m : ℝ) C hrec hbound []
  have hq2r : (2 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
  have hq1 : (q : ℝ) - 1 ≠ 0 := by linarith
  have ha : (1 - ((q : ℝ) ^ 2)⁻¹) / (1 - (q : ℝ)⁻¹) = ((q : ℝ) + 1) / (q : ℝ) := by
    field_simp [hqne, hq1]
    ring
  have hC : C [] ≤ ((q : ℝ) + 1) / (q : ℝ) := by
    have hlim' : C [] ≤ (1 - ((q : ℝ) ^ 2)⁻¹) / (1 - (q : ℝ)⁻¹) := by
      simpa [inv_pow] using hlim
    simpa [ha] using hlim'
  have hle : (m : ℝ) / ((q : ℝ) ^ (D + 1)) ≤ ((q : ℝ) + 1) / (q : ℝ) := le_trans hlower hC
  have hqpow : (0 : ℝ) < (q : ℝ) ^ (D + 1) := pow_pos hqpos (D + 1)
  have hmul : (m : ℝ) ≤ (((q : ℝ) + 1) / (q : ℝ)) * (q : ℝ) ^ (D + 1) := by
    have := (div_le_iff₀ hqpow).mp hle
    simpa [mul_comm] using this
  calc
    (m : ℝ) ≤ (((q : ℝ) + 1) / (q : ℝ)) * (q : ℝ) ^ (D + 1) := hmul
    _ = ((q : ℝ) + 1) * (q : ℝ) ^ D := by
      rw [pow_succ]
      field_simp [hqne]

end
end CausalDelay
end NecessaryOrganizationMathlib
