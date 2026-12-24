import NecessaryOrganization.Realization
import NecessaryOrganization.Gluing

/-!
# NecessaryOrganization.SharedInterface

Executable shared-interface transducer gluing: a source partition factors
through a shared boundary partition, which in turn factors into the output
and right-component messages.  Local tables on the interface are produced by
the constructive quotient factorization, and the cost counts the shared
boundary once through the product formula.
-/

namespace NecessaryOrganization
namespace SharedInterface

open Partition Network Realization Gluing

private theorem normalize_eq_of_part_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : p x = p y) : normalize p x = normalize p y := by
  apply Fin.ext
  have hnat : normalizeNat p x = normalizeNat p y :=
    (normalizeNat_kernel_iff p x y).mpr h
  change (normalizeNat p x).val = (normalizeNat p y).val
  exact congrArg (fun z : Fin n => z.val) hnat

/-- Factorization through an interface gives executable left/right tables. -/
theorem interface_tables_iff {n : Nat} (src b out : Part n) :
    (Refines src b ∧ Refines b out) ↔
      (∃ leftTable : Fin (classCount src) → Fin (classCount b),
          ∀ x : Fin n, leftTable (normalize src x) = normalize b x) ∧
      (∃ rightTable : Fin (classCount b) → Fin (classCount out),
          ∀ x : Fin n, rightTable (normalize b x) = normalize out x) := by
  constructor
  · intro h
    constructor
    · have hb : Refines src (normalize b) := by
        intro x y hxy
        exact normalize_eq_of_part_eq (h.1 x y hxy)
      exact local_quotient_factorization src (normalize b) hb
    · have ho : Refines b (normalize out) := by
        intro x y hxy
        exact normalize_eq_of_part_eq (h.2 x y hxy)
      exact local_quotient_factorization b (normalize out) ho
  · intro h
    constructor
    · intro x y hxy
      rcases h.1 with ⟨gl, hgl⟩
      have hnx : normalize src x = normalize src y := by
        apply Fin.ext
        change (normalizeNat src x).val = (normalizeNat src y).val
        exact congrArg (fun z : Fin n => z.val)
          ((normalizeNat_kernel_iff src x y).mpr hxy)
      have hnb : normalize b x = normalize b y := by
        rw [← hgl x, ← hgl y, hnx]
      exact (normalizeNat_kernel_iff b x y).mp (by
        apply Fin.ext
        have hv : (normalizeNat b x).val = (normalizeNat b y).val := by
          change (normalize b x).val = (normalize b y).val
          exact congrArg (fun z : Fin (classCount b) => z.val) hnb
        exact hv)
    · intro x y hxy
      rcases h.2 with ⟨gr, hgr⟩
      have hnb : normalize b x = normalize b y := by
        apply Fin.ext
        change (normalizeNat b x).val = (normalizeNat b y).val
        exact congrArg (fun z : Fin n => z.val)
          ((normalizeNat_kernel_iff b x y).mpr hxy)
      have hno : normalize out x = normalize out y := by
        rw [← hgr x, ← hgr y, hnb]
      exact (normalizeNat_kernel_iff out x y).mp (by
        apply Fin.ext
        have hv : (normalizeNat out x).val = (normalizeNat out y).val := by
          change (normalize out x).val = (normalize out y).val
          exact congrArg (fun z : Fin (classCount out) => z.val) hno
        exact hv)

/-- Two-component shared-interface transducer cost: shared boundary `b`
counted once together with the declared internal message products. -/
def transducerGlueCost {n : Nat} (b : Part n) (ls rs : List (Part n)) : Nat :=
  sharedGlueCost b ls rs

theorem transducerGlueCost_product {n : Nat} (b : Part n)
    (ls rs : List (Part n)) :
    productList (classCount b :: (ls.map classCount ++ rs.map classCount)) =
      transducerGlueCost b ls rs :=
  shared_interface_cost_product b ls rs

def sharedInterfaceTableStatus : Gluing.TheoremStatus := .proved

theorem sharedInterfaceTableStatus_eq : sharedInterfaceTableStatus = .proved := rfl

end SharedInterface
end NecessaryOrganization
