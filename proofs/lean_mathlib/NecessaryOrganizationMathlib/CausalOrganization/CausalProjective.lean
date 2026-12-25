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



/-- Constant polynomial coefficient vector (degree 0). -/
def constVec (D : Nat) : Fin (D + 1) → F :=
  fun n => if n.val = 0 then 1 else 0

/-- Coefficient vector of `z b(z)` in degrees `0..D`. -/
def secondP (D : Nat) (b : Fin D → F) : Fin (D + 1) → F :=
  fun n => if h : 0 < n.val then b ⟨n.val - 1, by omega⟩ else 0

/-- First polynomial coordinate of a projective stream. -/
def pVec (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → Fin (D + 1) → F
  | Sum.inl _ => constVec D
  | Sum.inr b => secondP D b

/-- Second polynomial coordinate of a projective stream. -/
def qVec (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → Fin (D + 1) → F
  | Sum.inl a => a
  | Sum.inr _ => constVec D

/-- Truncated polynomial multiplication. -/
def mulTrunc (D : Nat) (u v : Fin (D + 1) → F) (n : Fin (D + 1)) : F :=
  ∑ k : Fin (D + 1), if h : k.val ≤ n.val then
    u k * v ⟨n.val - k.val, by omega⟩ else 0

private theorem mulTrunc_const_left (D : Nat) (v : Fin (D + 1) → F) (n : Fin (D + 1)) :
    mulTrunc D (constVec D) v n = v n := by
  unfold mulTrunc
  rw [Finset.sum_eq_single (⟨0, Nat.succ_pos D⟩ : Fin (D + 1))]
  · have h0 : (⟨0, Nat.succ_pos D⟩ : Fin (D + 1)).val = 0 := rfl
    simp [constVec, h0]
  · intro k _ hk
    have hkpos : k.val ≠ 0 := by intro h; apply hk; exact Fin.ext h
    simp [constVec, hkpos]
  · intro hnot; exact absurd (Finset.mem_univ _) hnot

private theorem mulTrunc_right_const (D : Nat) (u : Fin (D + 1) → F) (n : Fin (D + 1)) :
    mulTrunc D u (constVec D) n = u n := by
  unfold mulTrunc
  rw [Finset.sum_eq_single n]
  · have hle : n.val ≤ n.val := le_rfl
    have hzero : n.val - n.val = 0 := by omega
    simp [constVec, hle, hzero]
  · intro k _ hk
    by_cases hle : k.val ≤ n.val
    · have hne : n.val - k.val ≠ 0 := by
        have hkn : k.val ≠ n.val := by intro h; apply hk; exact Fin.ext h
        omega
      simp [hle, constVec, hne]
    · simp [hle]
  · intro hnot; exact absurd (Finset.mem_univ n) hnot

/-- Multiplication by `z b(z)` has zero constant term. -/
private theorem mulTrunc_secondP_zero (D : Nat) (b : Fin D → F) (v : Fin (D + 1) → F) :
    mulTrunc (F := F) D (secondP D b) v (⟨0, Nat.succ_pos D⟩ : Fin (D + 1)) = 0 := by
  unfold mulTrunc secondP
  apply Finset.sum_eq_zero
  intro k _
  by_cases hk : k.val ≤ 0
  · have hkz : k.val = 0 := by omega
    simp [hkz]
  · simp [hk]

/-- The 2x2 transfer determinant of two projective streams is nonzero in the
truncated polynomial ring of degree `≤ D`.  This is the algebraic nonvanishing
half of the all-D prime-power projective construction (the causal inverse
decoder identity is checked in the exact Python flagship lane). -/
theorem projective_pair_det_nonzero (D : Nat)
    (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) (hij : i ≠ j) :
    (fun n : Fin (D + 1) => mulTrunc (F := F) D (pVec D i) (qVec D j) n -
      mulTrunc (F := F) D (pVec D j) (qVec D i) n) ≠ 0 := by
  intro hzero
  let n0 : Fin (D + 1) := ⟨0, Nat.succ_pos D⟩
  have h00 : mulTrunc (F := F) D (constVec (F := F) D) (constVec (F := F) D) n0 = (1 : F) := by
    have := mulTrunc_const_left (F := F) D (constVec (F := F) D) n0
    simpa [n0, constVec] using this
  cases i with
  | inl a =>
      cases j with
      | inl a' =>
          have hne : a ≠ a' := by intro h; apply hij; rw [h]
          apply hne
          ext n
          have hn := congrFun hzero n
          simp only [Pi.zero_apply] at hn
          have hleft := mulTrunc_const_left (F := F) D a' n
          have hright := mulTrunc_const_left (F := F) D a n
          simp [pVec, qVec, hleft, hright] at hn
          exact sub_eq_zero.mp (by linear_combination -hn)
      | inr b =>
          have hn := congrFun hzero n0
          simp only [Pi.zero_apply] at hn
          have h2 : mulTrunc (F := F) D (secondP D b) a n0 = 0 :=
            mulTrunc_secondP_zero (F := F) D b a
          have hleft : mulTrunc (F := F) D (constVec (F := F) D) (constVec (F := F) D) n0 = 1 := by
            simpa [n0, constVec] using mulTrunc_const_left (F := F) D (constVec (F := F) D) n0
          simp only [pVec, qVec] at hn
          rw [hleft, h2] at hn
          simp at hn
  | inr b =>
      cases j with
      | inl a =>
          have hn := congrFun hzero n0
          simp only [Pi.zero_apply] at hn
          have h1 : mulTrunc (F := F) D (secondP D b) a n0 = 0 :=
            mulTrunc_secondP_zero (F := F) D b a
          have h2 := h00
          simp only [pVec, qVec] at hn
          rw [h1, h2] at hn
          have h10 : (1 : F) = 0 := by linear_combination -hn
          exact one_ne_zero h10
      | inr b' =>
          have hne : b ≠ b' := by intro h; apply hij; rw [h]
          obtain ⟨k, hk⟩ : ∃ k : Fin D, b k ≠ b' k := Function.ne_iff.mp hne
          let n : Fin (D + 1) := ⟨k.val + 1, by omega⟩
          have hn := congrFun hzero n
          simp only [Pi.zero_apply] at hn
          have hleft := mulTrunc_right_const (F := F) D (secondP D b) n
          have hright := mulTrunc_right_const (F := F) D (secondP D b') n
          simp [pVec, qVec, hleft, hright, n, secondP] at hn
          exact hk (sub_eq_zero.mp hn)

end CausalProjective
end NecessaryOrganizationMathlib
