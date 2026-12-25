import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalEvent

/-!
# Intrinsic causal line metric and finite path causal order

A simple but genuine spatial layer for Round 24: the interaction-path metric on
a line satisfies the metric laws (in particular the triangle inequality), and
finite directed paths form strict causal orders compatible with `EventStructure`.
No physical-spacetime embedding is asserted.
-/

namespace NecessaryOrganizationMathlib
namespace CausalSpatial

open NecessaryOrganizationMathlib.CausalEvent

/-- Distance on the integer interaction line. -/
def lineDist (a b : ℤ) : ℕ := Int.natAbs (a - b)

theorem lineDist_self (a : ℤ) : lineDist a a = 0 := by
  simp [lineDist]

theorem lineDist_comm (a b : ℤ) : lineDist a b = lineDist b a := by
  unfold lineDist
  rw [show a - b = -(b - a) by ring, Int.natAbs_neg]

theorem lineDist_eq_zero_iff (a b : ℤ) : lineDist a b = 0 ↔ a = b := by
  unfold lineDist
  constructor
  · intro h
    have : a - b = 0 := Int.natAbs_eq_zero.mp h
    linarith
  · intro h
    subst b
    simp

theorem lineDist_triangle (a b c : ℤ) :
    lineDist a c ≤ lineDist a b + lineDist b c := by
  unfold lineDist
  have h : a - c = (a - b) + (b - c) := by ring
  rw [h]
  exact Int.natAbs_add_le (a - b) (b - c)

/-- Strict causal order on a finite directed path of `L` edges. -/
def pathPrec (L : Nat) (i j : Fin (L + 1)) : Prop := i.val < j.val

theorem pathPrec_irrefl (L : Nat) (i : Fin (L + 1)) : ¬ pathPrec L i i := by
  unfold pathPrec
  exact Nat.lt_irrefl i.val

theorem pathPrec_trans (L : Nat) {i j k : Fin (L + 1)}
    (hij : pathPrec L i j) (hjk : pathPrec L j k) : pathPrec L i k := by
  unfold pathPrec at *
  omega

def pathEventStructure (L : Nat) : EventStructure where
  Event := Fin (L + 1)
  prec := pathPrec L
  irrefl := pathPrec_irrefl L
  trans := by
    intro a b c hab hbc
    exact pathPrec_trans L hab hbc

theorem path_order_reach_iff (L : Nat) (i j : Fin (L + 1)) :
    (pathEventStructure L).reach i j ↔ i.val ≤ j.val := by
  unfold EventStructure.reach pathEventStructure pathPrec
  constructor
  · rintro (rfl | h)
    · exact le_refl _
    · exact Nat.le_of_lt h
  · intro h
    by_cases heq : i = j
    · exact Or.inl heq
    · exact Or.inr (lt_of_le_of_ne h (by intro hh; exact heq (Fin.ext hh)))

end CausalSpatial
end NecessaryOrganizationMathlib
