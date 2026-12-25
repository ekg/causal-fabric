import Mathlib
import NecessaryOrganization.Realization
import NecessaryOrganization.SharedInterface

namespace NecessaryOrganizationMathlib
namespace MultiInterface

open NecessaryOrganization Partition Network Realization SharedInterface

noncomputable section

private theorem norm_eq_of_msg_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : p x = p y) : normalize p x = normalize p y := by
  apply Fin.ext
  have hnat := (normalizeNat_kernel_iff p x y).mpr h
  change (normalizeNat p x).val = (normalizeNat p y).val
  exact congrArg (fun z : Fin n => z.val) hnat

/-- Adjacent executable interface tables along a finite list of boundary ports. -/
inductive MultiTables {n : Nat} : List (Part n) → Prop
  | nil : MultiTables []
  | single (p : Part n) : MultiTables [p]
  | cons {a b : Part n} {rest : List (Part n)}
      (h : ∃ g : Fin (classCount a) → Fin (classCount b),
        ∀ x : Fin n, g (normalize a x) = normalize b x)
      (ht : MultiTables (b :: rest)) : MultiTables (a :: b :: rest)

/-- Adjacent refinement chain. -/
inductive MultiRefines {n : Nat} : List (Part n) → Prop
  | nil : MultiRefines []
  | single (p : Part n) : MultiRefines [p]
  | cons {a b : Part n} {rest : List (Part n)}
      (h : Refines a b) (ht : MultiRefines (b :: rest)) : MultiRefines (a :: b :: rest)

/-- Multi-boundary gluing: executable interface tables between consecutive
ports are equivalent to pairwise kernel refinement along the chain. -/
theorem multi_interface_tables_iff {n : Nat} (ports : List (Part n)) :
    MultiRefines ports ↔ MultiTables ports := by
  induction ports with
  | nil => exact ⟨fun _ => MultiTables.nil, fun _ => MultiRefines.nil⟩
  | cons p ps ih =>
    cases ps with
    | nil => exact ⟨fun _ => MultiTables.single p, fun _ => MultiRefines.single p⟩
    | cons q qs =>
      constructor
      · intro h
        cases h with
        | cons href htail =>
          have htab : ∃ g : Fin (classCount p) → Fin (classCount q),
              ∀ x : Fin n, g (normalize p x) = normalize q x := by
            have h' : Refines p (normalize q) := by
              intro x y hxy
              exact norm_eq_of_msg_eq (href x y hxy)
            exact local_quotient_factorization p (normalize q) h'
          exact MultiTables.cons htab (ih.mp htail)
      · intro h
        cases h with
        | cons htab htail =>
          rcases htab with ⟨g, hg⟩
          have href : Refines p q := by
            intro x y hxy
            have hpx : normalize p x = normalize p y := norm_eq_of_msg_eq hxy
            have hqx : normalize q x = normalize q y := by
              rw [← hg x, ← hg y, hpx]
            apply (normalizeNat_kernel_iff q x y).mp
            apply Fin.ext
            change (normalize q x).val = (normalize q y).val
            exact congrArg (fun z : Fin (classCount q) => z.val) hqx
          exact MultiRefines.cons href (ih.mpr htail)

/-- The multi-boundary product counts every boundary class count exactly once. -/
theorem multi_interface_cost_product {n : Nat} (p : Part n) (ps : List (Part n)) :
    productList (classCount p :: ps.map classCount) =
      classCount p * productList (ps.map classCount) := by
  simp [productList]

def multiInterfaceStatus : Gluing.TheoremStatus := .proved

theorem multiInterfaceStatus_eq : multiInterfaceStatus = .proved := rfl

end

end MultiInterface
end NecessaryOrganizationMathlib
