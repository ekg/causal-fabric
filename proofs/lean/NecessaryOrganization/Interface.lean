import NecessaryOrganization.Realization

/-!
# NecessaryOrganization.Interface

Residual equivalence, sufficiency of messages for behaviors, uniqueness of
factorizing maps, and finite separating representative families.
-/

namespace NecessaryOrganization
namespace Interface

open Partition

/-- Two inputs are residual-equivalent for `F` when they have the same output. -/
def ResidualEq {n : Nat} {α : Type} (F : FMap n α) (x y : Fin n) : Prop :=
  F x = F y

theorem residualEq_equiv {n : Nat} {α : Type} (F : FMap n α) :
    Equivalence (ResidualEq F) where
  refl := fun _ => rfl
  symm := fun h => h.symm
  trans := fun h₁ h₂ => h₁.trans h₂

/-- A message `m` is sufficient for `F` if `F` factors through `m`. -/
def Sufficient {n : Nat} {α β : Type} (m : FMap n α) (F : FMap n β) : Prop :=
  ∀ x y : Fin n, m x = m y → F x = F y

theorem sufficient_iff_refines_residual {n : Nat} {α β : Type}
    [BEq α] [LawfulBEq α] [BEq β] [LawfulBEq β]
    (m : FMap n α) (F : FMap n β) :
    Sufficient m F ↔ Refines (normalizeNat m) (normalizeNat F) := by
  constructor
  · intro h x y hxy
    have hm := (normalizeNat_kernel_iff m x y).mp hxy
    exact (normalizeNat_kernel_iff F x y).mpr (h x y hm)
  · intro h x y hxy
    have hxy' : normalizeNat m x = normalizeNat m y :=
      (normalizeNat_kernel_iff m x y).mpr hxy
    exact (normalizeNat_kernel_iff F x y).mp (h x y hxy')

theorem factor_unique {n : Nat} {α β : Type} [BEq α] [LawfulBEq α]
    {m : FMap n α} {F : FMap n β}
    {g h : Fin (classCount m) → β}
    (hg : ∀ x : Fin n, g (normalize m x) = F x)
    (hh : ∀ x : Fin n, h (normalize m x) = F x) :
    g = h := by
  funext k
  rcases normalize_surjective m k with ⟨x, hx⟩
  rw [← hx]
  exact (hg x).trans (hh x).symm

/-- Canonical quotient map of a partition. -/
def quotientMap {n : Nat} (F : Part n) : Part n := normalizeNat F

theorem quotientMap_kernel_iff {n : Nat} (F : Part n) (x y : Fin n) :
    quotientMap F x = quotientMap F y ↔ F x = F y :=
  normalizeNat_kernel_iff F x y

/-- A finite family of class representatives. -/
def classReps {n : Nat} (F : Part n) : List (Fin n) :=
  List.pmap (fun v (hv : v ∈ values F) => repIndex F v hv)
    ((values F).eraseDups) (fun v hv => List.mem_eraseDups.mp hv)

theorem classReps_length {n : Nat} (F : Part n) :
    (classReps F).length = classCount F := by
  rw [classReps, List.length_pmap]
  rfl

theorem classReps_separates {n : Nat} (F : Part n) (x : Fin n) :
    ∃ r ∈ classReps F, F r = F x := by
  let L := (values F).eraseDups
  have hmem : F x ∈ L := by
    rw [List.mem_eraseDups]
    exact mem_values F x
  have hmemL : F x ∈ L := hmem
  have hvals : F x ∈ values F := List.mem_eraseDups.mp hmemL
  have hpmem : repIndex F (F x) hvals ∈ classReps F := by
    rw [classReps]
    apply List.mem_pmap.mpr
    refine ⟨F x, hmemL, ?_⟩
    rfl
  refine ⟨repIndex F (F x) hvals, hpmem, ?_⟩
  exact map_repIndex F (F x) hvals

end Interface
end NecessaryOrganization
