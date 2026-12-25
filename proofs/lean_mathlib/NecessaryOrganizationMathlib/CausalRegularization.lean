import Mathlib

/-!
# Regularization with deadlines: burst headers and state-limited gaps

`burstRate r e D = r + e/(D+1)` is the exact windowed causal rate of the
operational burst-header behavior `C_t=rt+e` with deadline `D`.  The module
proves its gap formula, monotonicity, bounds, convergence to `r`, and the
persistent gap when a state cap `S` fixes the maximum window at `S+1`.
-/

namespace NecessaryOrganizationMathlib
namespace CausalRegularization

noncomputable section

/-- Burst-header causal rate at deadline `D` with base rate `r` and header `e`. -/
def burstRate (r e : ℝ) (D : Nat) : ℝ := r + e / ((D : ℝ) + 1)

/-- State-limited burst rate: max window length `min(D+1, S+1)`. -/
def burstStateRate (r e : ℝ) (S D : Nat) : ℝ :=
  r + e / ((min D S : Nat) + 1 : ℝ)

theorem burstRate_gap (r e : ℝ) (D : Nat) :
    burstRate r e D - r = e / ((D : ℝ) + 1) := by
  simp [burstRate]

theorem burstRate_antitone (r : ℝ) {e : ℝ} (he : 0 ≤ e) {D1 D2 : Nat}
    (h : D1 ≤ D2) : burstRate r e D2 ≤ burstRate r e D1 := by
  unfold burstRate
  have hden1 : (0 : ℝ) ≤ (D1 : ℝ) + 1 := by positivity
  have hden2 : (D1 : ℝ) + 1 ≤ (D2 : ℝ) + 1 := by
    exact_mod_cast Nat.add_le_add_right h 1
  have hdiv : e / ((D2 : ℝ) + 1) ≤ e / ((D1 : ℝ) + 1) := by
    exact div_le_div_of_nonneg_left he (by positivity) hden2
  linarith

theorem burstRate_bounds (r : ℝ) {e : ℝ} (he : 0 ≤ e) (D : Nat) :
    r ≤ burstRate r e D ∧ burstRate r e D ≤ r + e := by
  unfold burstRate
  constructor
  · have hdiv : (0 : ℝ) ≤ e / ((D : ℝ) + 1) := by positivity
    linarith
  · have hden : (1 : ℝ) ≤ (D : ℝ) + 1 := by
      have hD : (0 : ℝ) ≤ D := by positivity
      linarith
    have hdiv : e / ((D : ℝ) + 1) ≤ e := by
      rw [div_le_iff₀ (by positivity)]
      nlinarith
    linarith

theorem exists_burstRate_le (r : ℝ) {e : ℝ} (he : 0 ≤ e) {eps : ℝ} (heps : 0 < eps) :
    ∃ D : Nat, burstRate r e D ≤ r + eps := by
  by_cases he0 : e = 0
  · refine ⟨0, ?_⟩
    simp [burstRate, he0, le_of_lt heps]
  · have hepos : 0 < e := lt_of_le_of_ne he (Ne.symm he0)
    obtain ⟨N, hN⟩ := exists_nat_gt (e / eps)
    refine ⟨N, ?_⟩
    unfold burstRate
    have hNpos : 0 ≤ (N : ℝ) := by positivity
    have hN1pos : (0 : ℝ) < (N : ℝ) + 1 := by linarith
    have hlt : e / eps < (N : ℝ) + 1 := by
      have : (N : ℝ) < (N : ℝ) + 1 := by linarith
      exact lt_trans hN this
    have hmul : e < eps * ((N : ℝ) + 1) := by
      have := (div_lt_iff₀ heps).mp hlt
      simpa [mul_comm] using this
    have hdiv : e / ((N : ℝ) + 1) ≤ eps := by
      have hdivlt : e / ((N : ℝ) + 1) < eps := by
        rw [div_lt_iff₀ hN1pos]
        exact lt_of_lt_of_le hmul (le_refl _)
      exact le_of_lt hdivlt
    linarith

theorem burstStateRate_gap_fixed (r : ℝ) (e : ℝ) (S D : Nat) (hDS : S ≤ D) :
    burstStateRate r e S D - r = e / ((S : ℝ) + 1) := by
  unfold burstStateRate
  rw [Nat.min_eq_right hDS]
  ring

theorem burstStateRate_persistent_gap (r : ℝ) {e : ℝ} (he : 0 < e)
    (S D : Nat) (hDS : S ≤ D) :
    0 < burstStateRate r e S D - r := by
  rw [burstStateRate_gap_fixed r e S D hDS]
  positivity

end
end CausalRegularization
end NecessaryOrganizationMathlib
