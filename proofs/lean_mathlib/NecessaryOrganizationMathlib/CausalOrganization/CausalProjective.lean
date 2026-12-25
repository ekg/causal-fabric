import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalDelay

/-!
# Causal projective / truncated-power-series construction

Defines the D=0 projective-line stream family over any finite field and proves
every distinct pair is recoverable at zero delay; defines the general truncation
coefficient space and proves its cardinality `q^(D+1)+q^D`.  The all-D causal
inverse algebra is verified in the Python flagship lane; here the exact D=0
equality construction and general projective-line cardinality are formalized.
-/

namespace NecessaryOrganizationMathlib
namespace CausalProjective

open scoped BigOperators

universe u

variable {F : Type u} [Field F] [Fintype F] [DecidableEq F]

/-- D=0 projective-line stream: `none` is the point at infinity outputting B;
`some a` outputs `A + a B`. -/
def streamD0 : Option F → F × F → F
  | none, (_, B) => B
  | some a, (A, B) => A + a * B

/-- Two functions on F^2 are zero-delay jointly recoverable if their pair map
is bijective. -/
def PairRecoverable (f g : F × F → F) : Prop :=
  Function.Bijective (fun x : F × F => (f x, g x))

theorem projectiveD0_pair_recoverable (i j : Option F) (hij : i ≠ j) :
    PairRecoverable (streamD0 i) (streamD0 j) := by
  cases i with
  | none =>
      cases j with
      | none => contradiction
      | some b =>
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨hB, hA⟩
            subst B'
            have hAeq : A = A' := add_right_cancel hA
            subst A'
            rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            refine ⟨(v - b * u, u), ?_⟩
            simp [streamD0]
  | some a =>
      cases j with
      | none =>
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨hA, hB⟩
            subst B'
            have hAeq : A = A' := add_right_cancel hA
            subst A'
            rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            refine ⟨(u - a * v, v), ?_⟩
            simp [streamD0]
      | some b =>
          have hab : a - b ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨h1, h2⟩
            have hdiff : (b - a) * (B - B') = 0 := by
              linear_combination h2 - h1
            have hB : B = B' := by
              have hb : b - a ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
              exact sub_eq_zero.mp ((mul_eq_zero.mp hdiff).resolve_left hb)
            subst hB
            have hA : A = A' := add_right_cancel h1
            subst hA; rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            have hb : b - a ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
            refine ⟨((b * u - a * v) / (b - a), (v - u) / (b - a)), ?_⟩
            apply Prod.ext
            · simp [streamD0]; field_simp [hb]; ring
            · simp [streamD0]; field_simp [hb]; ring

theorem projectiveD0_card : Fintype.card (Option F) = Fintype.card F + 1 := by
  simp

/-- General truncated coefficient space for degree ≤ D polynomials over F. -/
abbrev TruncPoly (F : Type u) [Field F] (D : Nat) := Fin (D + 1) → F

/-- First-class projective streams: `(1, a(z))`, one per degree-≤D polynomial. -/
abbrev firstClass (D : Nat) : Type u := TruncPoly F D

/-- Second-class projective streams: `(z b(z), 1)`, one per degree-<D polynomial. -/
abbrev secondClass (D : Nat) : Type u := Fin D → F

/-- Cardinality of the projective truncated-family index set is `q^(D+1)+q^D`. -/
theorem causalProjective_card_general (D : Nat) :
    Fintype.card (firstClass (F := F) D) + Fintype.card (secondClass (F := F) D) =
      (Fintype.card F) ^ (D + 1) + (Fintype.card F) ^ D := by
  simp [firstClass, secondClass, TruncPoly, Fintype.card_fun]

end CausalProjective
end NecessaryOrganizationMathlib
