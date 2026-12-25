import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalDelay
import NecessaryOrganizationMathlib.CausalOrganization.CausalGraphDefs

/-!
# Weighted collision bound for causal compatibility graphs

This module formalizes the weighted collision upper bound in the
source-indexed causal class.  Given any graph weights `w` (represented by the
total weight `W`) and maximum independent-set weight `alpha`, the weighted
collision profile satisfies the same finite-average recurrence with terminal
bound `alpha`; the CausalDelay finite-horizon/limit theorem then yields
`W <= (q+1) q^D alpha`.  Taking the supremum over weights is the
fractional-chromatic obstruction `chi_f(H) <= (q+1) q^D`.
-/

namespace NecessaryOrganizationMathlib
namespace CausalGraph

open NecessaryOrganizationMathlib.CausalDelay

noncomputable section

theorem weighted_collision_limit_bound {q : Nat} (hq : 2 ≤ q)
    (_W alpha : ℝ) (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ (1 - ((q : ℝ)⁻¹) ^ 2) * alpha +
      ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ alpha) :
    ∀ h, C h ≤ (((q : ℝ) + 1) / (q : ℝ)) * alpha := by
  intro h
  have hqpos : (0 : ℝ) < (q : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hq)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hqpos
  have hq2r : (2 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
  have hq1 : (q : ℝ) - 1 ≠ 0 := by linarith
  have hlim := collision_limit_bound hq ((1 - ((q : ℝ)⁻¹) ^ 2) * alpha) alpha C hrec hbound h
  have ha : (((1 - ((q : ℝ)⁻¹) ^ 2) * alpha) / (1 - (q : ℝ)⁻¹)) =
      (((q : ℝ) + 1) / (q : ℝ)) * alpha := by
    have hcoef : (1 - ((q : ℝ)⁻¹) ^ 2) / (1 - (q : ℝ)⁻¹) =
        ((q : ℝ) + 1) / (q : ℝ) := by
      rw [show (1 - ((q : ℝ)⁻¹) ^ 2) = 1 - ((q : ℝ) ^ 2)⁻¹ by rw [inv_pow]]
      field_simp [hqne, hq1]
      ring
    calc
      (((1 - ((q : ℝ)⁻¹) ^ 2) * alpha) / (1 - (q : ℝ)⁻¹))
          = ((1 - ((q : ℝ)⁻¹) ^ 2) / (1 - (q : ℝ)⁻¹)) * alpha := by
              field_simp [hq1]
      _ = (((q : ℝ) + 1) / (q : ℝ)) * alpha := by rw [hcoef]
  rw [ha] at hlim
  exact hlim

theorem weighted_collision_upper_bound {q D : Nat} (hq : 2 ≤ q)
    (W alpha : ℝ) (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ (1 - ((q : ℝ)⁻¹) ^ 2) * alpha +
      ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ alpha)
    (hlower : W / ((q : ℝ) ^ (D + 1)) ≤ C []) :
    W ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D * alpha := by
  have hqpos : (0 : ℝ) < (q : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hq)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hqpos
  have hq2r : (2 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
  have hq1 : (q : ℝ) - 1 ≠ 0 := by linarith
  have hC := weighted_collision_limit_bound hq W alpha C hrec hbound []
  have hle : W / ((q : ℝ) ^ (D + 1)) ≤ (((q : ℝ) + 1) / (q : ℝ)) * alpha :=
    le_trans hlower hC
  have hqpow : (0 : ℝ) < (q : ℝ) ^ (D + 1) := pow_pos hqpos (D + 1)
  have hmul : W ≤ ((((q : ℝ) + 1) / (q : ℝ)) * alpha) * (q : ℝ) ^ (D + 1) := by
    have := (div_le_iff₀ hqpow).mp hle
    simpa [mul_comm, mul_left_comm, mul_assoc] using this
  calc
    W ≤ ((((q : ℝ) + 1) / (q : ℝ)) * alpha) * (q : ℝ) ^ (D + 1) := hmul
    _ = ((q : ℝ) + 1) * (q : ℝ) ^ D * alpha := by
      rw [pow_succ]
      field_simp [hqne]

/-- Weighted collision recurrence consequence in the fractional-chromatic
form: any nonnegative weight vector satisfying the graph collision recurrence
and independent-set terminal bound obeys `W <= (q+1) q^D alpha`. -/
theorem fractional_chromatic_necessary_bound {q D : Nat} (hq : 2 ≤ q)
    (W alpha : ℝ) (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤ (1 - ((q : ℝ)⁻¹) ^ 2) * alpha +
      ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ alpha)
    (hlower : W / ((q : ℝ) ^ (D + 1)) ≤ C []) :
    W ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D * alpha :=
  weighted_collision_upper_bound hq W alpha C hrec hbound hlower


/-- Graph-parameterized form of the weighted collision bound: for a finite
simple graph `G`, a nonnegative weight vector `w` with positive weighted
independence number, and collision profiles bounded by that weighted
independent-set number, the weighted ratio obeys the fractional-chromatic
upper bound `W/alpha <= (q+1)q^D`. -/
theorem graph_weighted_ratio_upper_bound {V : Type} [Fintype V]
    (G : CausalGraphDefs.FinGraph V) {q D : Nat} (hq : 2 ≤ q)
    (w : V → ℝ) (hw : ∀ v, 0 ≤ w v) (hpos : 0 < CausalGraphDefs.alphaWeighted G w)
    (C : List (Fin (q * q)) → ℝ)
    (hrec : ∀ h, C h ≤
      (1 - ((q : ℝ)⁻¹) ^ 2) * CausalGraphDefs.alphaWeighted G w +
      ((q : ℝ)⁻¹) * avgE (fun x : Fin (q * q) => C (h ++ [x])))
    (hbound : ∀ h, C h ≤ CausalGraphDefs.alphaWeighted G w)
    (hlower : (∑ v : V, w v) / ((q : ℝ) ^ (D + 1)) ≤ C []) :
    CausalGraphDefs.weightedRatio G w ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D := by
  have h := weighted_collision_upper_bound hq (∑ v : V, w v)
    (CausalGraphDefs.alphaWeighted G w) C hrec hbound hlower
  unfold CausalGraphDefs.weightedRatio
  rw [div_le_iff₀ hpos]
  exact h

end
end CausalGraph
end NecessaryOrganizationMathlib
