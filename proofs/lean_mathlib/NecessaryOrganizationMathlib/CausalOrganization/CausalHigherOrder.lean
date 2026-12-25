import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalDelay

/-!
# Higher-order causal recovery and binary k=3 MDS example

Defines the k-out-of-m collision-bound expression, proves its k=2 reduction to
the delayed-compatibility bound, and verifies the explicit 4-stream binary
k=3,D=0 MDS code: any three of `(x0,x1,x2,x0+x1+x2)` recover the three source
bits.
-/

namespace NecessaryOrganizationMathlib
namespace CausalHigherOrder

open scoped BigOperators

/-- Proposed higher-order collision upper bound expression. -/
noncomputable def higherOrderBound (q k D : Nat) : ℝ :=
  ((k : ℝ) - 1) * (q : ℝ) ^ (D + 1) *
    (1 - (1 / (q : ℝ) ^ k)) / (1 - (1 / (q : ℝ) ^ (k - 1)))

theorem higherOrderBound_k2 {q : Nat} (hq : 2 ≤ q) (D : Nat) :
    higherOrderBound q 2 D = ((q : ℝ) + 1) * (q : ℝ) ^ D := by
  unfold higherOrderBound
  have hqne : (q : ℝ) ≠ 0 := by positivity
  have hq1 : (q : ℝ) - 1 ≠ 0 := by
    have h1 : (1 : ℝ) < (q : ℝ) := by
      exact_mod_cast (Nat.lt_of_lt_of_le (by decide : 1 < 2) hq)
    linarith
  have hqt : (q : ℝ) ^ (2 - 1) = (q : ℝ) := by norm_num
  rw [hqt]
  have hfac : (1 : ℝ) - 1 / (q : ℝ) ^ 2 = (1 - 1 / (q : ℝ)) * (1 + 1 / (q : ℝ)) := by
    field_simp [hqne]; ring
  rw [hfac]
  field_simp [hqne, hq1]
  ring

/-- 4-stream binary k=3 zero-delay code: `(x0,x1,x2,x0+x1+x2)`. -/
def encode3 (x : Fin 3 → ZMod 2) : Fin 4 → ZMod 2
  | 0 => x 0
  | 1 => x 1
  | 2 => x 2
  | 3 => x 0 + x 1 + x 2

def recoverOmit (omitted : Fin 4) (y : Fin 4 → ZMod 2) : Fin 3 → ZMod 2 :=
  match omitted with
  | 0 => fun i => match i with
      | 0 => y 1 + y 2 + y 3
      | 1 => y 1
      | 2 => y 2
  | 1 => fun i => match i with
      | 0 => y 0
      | 1 => y 0 + y 2 + y 3
      | 2 => y 2
  | 2 => fun i => match i with
      | 0 => y 0
      | 1 => y 1
      | 2 => y 0 + y 1 + y 3
  | 3 => fun i => match i with
      | 0 => y 0
      | 1 => y 1
      | 2 => y 2

theorem binary_k3_m4_recover (x : Fin 3 → ZMod 2) (omitted : Fin 4) :
    recoverOmit omitted (encode3 x) = x := by
  funext i
  have h2 : (2 : ZMod 2) = 0 := by decide
  fin_cases omitted <;> fin_cases i <;> simp [recoverOmit, encode3] <;>
    ring_nf <;> simp [h2]

end CausalHigherOrder
end NecessaryOrganizationMathlib
