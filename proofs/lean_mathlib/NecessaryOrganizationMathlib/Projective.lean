import Mathlib.FieldTheory.Finite.GaloisField
import NecessaryOrganization.ConstantsForbidden
import NecessaryOrganization.JointEncoding

/-!
# Mathlib-backed all-t finite fields and projective-direction families

Uses `GaloisField 2 t` (cardinality `2^t`) and 2-dimensional vector geometry to
construct an explicit `JointEncoding.ProjectiveFamily t` for every `t >= 1`.
This discharges the finite-field/projective-family supplied certificate used
by the Round-21 weighted joint-encoding theorem.
-/

namespace NecessaryOrganizationMathlib
namespace Projective

open NecessaryOrganization
open Partition Network Graph Gstar JointEncoding ConstantsForbidden

noncomputable section

noncomputable instance factPrime2 : Fact (Nat.Prime 2) := ⟨by decide⟩

abbrev F (t : Nat) := GaloisField 2 t

noncomputable instance fintypeF (t : Nat) : Fintype (F t) := Fintype.ofFinite (F t)

private theorem card_F (t : Nat) (ht : 1 ≤ t) : Fintype.card (F t) = 2 ^ t := by
  have h := GaloisField.card (p := 2) (n := t) (by omega : t ≠ 0)
  rw [Nat.card_eq_fintype_card] at h
  exact h

private theorem card_prod_F (t : Nat) (ht : 1 ≤ t) :
    Fintype.card (F t × F t) = 4 ^ t := by
  rw [Fintype.card_prod, card_F t ht]
  rw [show (4 : Nat) = 2 ^ 2 by norm_num, ← Nat.pow_mul, ← Nat.pow_add]
  congr 1
  omega

private def pairEquiv (t : Nat) (ht : 1 ≤ t) : (F t × F t) ≃ Fin (4 ^ t) :=
  Fintype.equivFinOfCardEq (card_prod_F t ht)

private theorem card_option_F (t : Nat) (ht : 1 ≤ t) :
    Fintype.card (Option (F t)) = 2 ^ t + 1 := by
  rw [Fintype.card_option, card_F t ht]

private def dirEquiv (t : Nat) (ht : 1 ≤ t) : Fin (2 ^ t + 1) ≃ Option (F t) :=
  (Fintype.equivFinOfCardEq (card_option_F t ht)).symm

private def functional (t : Nat) (d : Option (F t)) (z : F t × F t) : F t :=
  match d with
  | none => z.2
  | some c => z.1 + c * z.2

private def rawDir (t : Nat) (ht : 1 ≤ t) (i : Fin (2 ^ t + 1)) :
    FMap (4 ^ t) (Fin (2 ^ t)) :=
  fun x => (Fintype.equivFinOfCardEq (card_F t ht)) (functional t ((dirEquiv t ht) i) ((pairEquiv t ht).symm x))

private def dirPart (t : Nat) (ht : 1 ≤ t) (i : Fin (2 ^ t + 1)) : TPart t :=
  normalizeNat (rawDir t ht i)

private theorem rawDir_surjective (t : Nat) (ht : 1 ≤ t) (i : Fin (2 ^ t + 1)) :
    ∀ k : Fin (2 ^ t), ∃ x : Fin (4 ^ t), rawDir t ht i x = k := by
  intro k
  let eF := Fintype.equivFinOfCardEq (card_F t ht)
  let v : F t := eF.symm k
  let d := (dirEquiv t ht) i
  have hsurj : ∃ z : F t × F t, functional t d z = v := by
    cases d with
    | none => exact ⟨(0, v), rfl⟩
    | some c => exact ⟨(v, 0), by simp [functional]⟩
  rcases hsurj with ⟨z, hz⟩
  refine ⟨(pairEquiv t ht) z, ?_⟩
  simp only [rawDir]
  change eF (functional t ((dirEquiv t ht) i) ((pairEquiv t ht).symm ((pairEquiv t ht) z))) = k
  rw [Equiv.symm_apply_apply]
  rw [show (dirEquiv t ht) i = d from rfl]
  rw [hz]
  exact eF.apply_symm_apply k

private theorem dirPart_classCount (t : Nat) (ht : 1 ≤ t) (i : Fin (2 ^ t + 1)) :
    classCount (dirPart t ht i) = 2 ^ t := by
  unfold dirPart
  rw [classCount_normalizeNat]
  exact classCount_eq_of_surjective (rawDir_surjective t ht i)

private theorem functional_kernel_trivial (t : Nat) (ht : 1 ≤ t)
    (d₁ d₂ : Option (F t)) (hne : d₁ ≠ d₂) :
    ∀ z : F t × F t, functional t d₁ z = 0 → functional t d₂ z = 0 → z = 0 := by
  intro z h1 h2
  cases d₁ with
  | none =>
    cases d₂ with
    | none => exact absurd rfl hne
    | some c =>
      simp only [functional] at h1 h2
      have hz1 : z.2 = 0 := h1
      have hz2 : z.1 + c * z.2 = 0 := h2
      rw [hz1] at hz2
      simp at hz2
      exact Prod.ext hz2 hz1
  | some c₁ =>
    cases d₂ with
    | none =>
      simp only [functional] at h1 h2
      have hz2 : z.2 = 0 := h2
      have hz1 : z.1 + c₁ * z.2 = 0 := h1
      rw [hz2] at hz1
      simp at hz1
      exact Prod.ext hz1 hz2
    | some c₂ =>
      have hc : c₁ ≠ c₂ := by
        intro hcc
        apply hne
        rw [hcc]
      simp only [functional] at h1 h2
      have hsub : (c₁ - c₂) * z.2 = 0 := by
        calc
          (c₁ - c₂) * z.2 = (z.1 + c₁ * z.2) - (z.1 + c₂ * z.2) := by ring
          _ = 0 := by rw [h1, h2]; ring
      have hdiff : c₁ - c₂ ≠ 0 := sub_ne_zero.mpr hc
      have hz2 : z.2 = 0 := by
        exact (mul_eq_zero.mp hsub).resolve_left hdiff
      have hz1 : z.1 = 0 := by
        rw [hz2] at h1
        simpa using h1
      exact Prod.ext hz1 hz2

private theorem dirPart_pairwise (t : Nat) (ht : 1 ≤ t)
    (i j : Fin (2 ^ t + 1)) (hij : i ≠ j) :
    MeetDiscrete (dirPart t ht i) (dirPart t ht j) := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin (4 ^ t) => (dirPart t ht i z, dirPart t ht j z)) x y).mp hxy
  have hi : dirPart t ht i x = dirPart t ht i y := congrArg Prod.fst hpair
  have hj : dirPart t ht j x = dirPart t ht j y := congrArg Prod.snd hpair
  unfold dirPart at hi hj
  have hri : rawDir t ht i x = rawDir t ht i y :=
    (normalizeNat_kernel_iff (rawDir t ht i) x y).mp hi
  have hrj : rawDir t ht j x = rawDir t ht j y :=
    (normalizeNat_kernel_iff (rawDir t ht j) x y).mp hj
  let eF := Fintype.equivFinOfCardEq (card_F t ht)
  let zx := (pairEquiv t ht).symm x
  let zy := (pairEquiv t ht).symm y
  have hd1 : (dirEquiv t ht) i ≠ (dirEquiv t ht) j := by
    intro h
    apply hij
    exact (dirEquiv t ht).injective h
  have hvi : functional t ((dirEquiv t ht) i) zx = functional t ((dirEquiv t ht) i) zy :=
    eF.injective hri
  have hvj : functional t ((dirEquiv t ht) j) zx = functional t ((dirEquiv t ht) j) zy :=
    eF.injective hrj
  have hz := functional_kernel_trivial t ht _ _ hd1 (zx - zy) (by
    have hlin : functional t ((dirEquiv t ht) i) (zx - zy) =
        functional t ((dirEquiv t ht) i) zx - functional t ((dirEquiv t ht) i) zy := by
      cases (dirEquiv t ht) i with
      | none => simp [functional]
      | some c => simp [functional]; ring
    rw [hlin, hvi, sub_self])
    (by
    have hlin : functional t ((dirEquiv t ht) j) (zx - zy) =
        functional t ((dirEquiv t ht) j) zx - functional t ((dirEquiv t ht) j) zy := by
      cases (dirEquiv t ht) j with
      | none => simp [functional]
      | some c => simp [functional]; ring
    rw [hlin, hvj, sub_self])
  have hxy' : zx = zy := sub_eq_zero.mp hz
  have hxzy : (pairEquiv t ht) zx = x := Equiv.apply_symm_apply _ _
  have hyzy : (pairEquiv t ht) zy = y := Equiv.apply_symm_apply _ _
  have hxy'' : x = y := by
    rw [← hxzy, ← hyzy, hxy']
  simpa [discrete] using hxy''

/-- Unconditional all-t projective direction family over `GF(2^t)`. -/
theorem projectiveFamily_exists (t : Nat) (ht : 1 ≤ t) : Nonempty (ProjectiveFamily t) := by
  refine ⟨{ dir := dirPart t ht
            class_count := dirPart_classCount t ht
            pairwise := dirPart_pairwise t ht }⟩

end

end Projective
end NecessaryOrganizationMathlib
