import NecessaryOrganization.Realization

/-!
# NecessaryOrganization.Relaxation

Exact integer cost/product framework, valid local bounds, the organization-gap
nonnegativity theorem, and chain/product exact cost laws.  Tree and diamond
exactness are recorded as explicit open statements rather than assumed.
-/

namespace NecessaryOrganization
namespace Relaxation

open Partition Network

/-- Exact product class cost of a realization. -/
def ProductCost {n : Nat} {V E O : Type} (N : Network n V E O)
    (R : Realization N) : Nat :=
  totalClasses N R

/-- `P` is the exact minimum realizable class product for `N`. -/
def RealizableMinimum {n : Nat} {V E O : Type} (N : Network n V E O)
    (P : Nat) : Prop :=
  (∃ R : Realization N, ProductCost N R = P) ∧
  (∀ R : Realization N, P ≤ ProductCost N R)

/-- A valid local product lower bound for `N`. -/
def LocalBound {n : Nat} {V E O : Type} (N : Network n V E O)
    (B : Nat) : Prop :=
  ∀ R : Realization N, B ≤ ProductCost N R

/-- A named valid relaxation bound. -/
structure Relaxation {n : Nat} {V E O : Type} (N : Network n V E O) where
  bound : Nat
  valid : LocalBound N bound

theorem Relaxation.bound_valid {n : Nat} {V E O : Type} {N : Network n V E O}
    (r : Relaxation N) : LocalBound N r.bound :=
  r.valid

/-- Nonnegative exact organization gap: every valid local lower bound is at
most any realizable minimum. -/
theorem gap_nonneg {n : Nat} {V E O : Type} {N : Network n V E O}
    {P B : Nat} (hmin : RealizableMinimum N P) (hbound : LocalBound N B) :
    B ≤ P := by
  rcases hmin with ⟨⟨R, hR⟩, _⟩
  rw [← hR]
  exact hbound R

/-- A relaxation can never exceed a realizable minimum. -/
theorem relaxation_le_min {n : Nat} {V E O : Type} {N : Network n V E O}
    {P : Nat} (hmin : RealizableMinimum N P) (r : Relaxation N) :
    r.bound ≤ P :=
  gap_nonneg hmin r.valid

/-! ## Exact chain cost law -/

/-- Lower bound for a chain of `L` edge partitions all refining the output
kernel `theta`: product of class counts is at least `|theta|^L`. -/
theorem chain_product_lower {n : Nat} (theta : Part n) (ps : List (Part n))
    (h : ∀ p ∈ ps, Refines p theta) :
    classCount theta ^ ps.length ≤ productList (List.map classCount ps) := by
  induction ps with
  | nil => simp [productList]
  | cons p ps ih =>
    have hp : Refines p theta := h p (by simp)
    have hcount : classCount theta ≤ classCount p :=
      classCount_mono_of_refines hp
    have htail : ∀ q ∈ ps, Refines q theta :=
      fun q hq => h q (by simp [hq])
    have ih' := ih htail
    rw [List.length_cons, Nat.pow_succ, List.map_cons, productList]
    have hmul : classCount theta ^ ps.length * classCount theta ≤
        productList (List.map classCount ps) * classCount p := by
      apply Nat.mul_le_mul
      · exact ih'
      · exact hcount
    simpa [Nat.mul_comm] using hmul

theorem productList_replicate (a : Nat) (t : Nat) :
    productList (List.replicate t a) = a ^ t := by
  induction t with
  | zero => simp [productList]
  | succ t ih =>
    rw [List.replicate_succ, productList, ih, Nat.pow_succ]
    rw [Nat.mul_comm]

/-- Chain equality: repeating the output kernel attains `|theta|^L`. -/
theorem chain_product_attained {n : Nat} (theta : Part n) (L : Nat) :
    productList (List.map classCount (List.replicate L theta)) =
      classCount theta ^ L := by
  rw [List.map_replicate]
  exact productList_replicate (classCount theta) L

theorem chain_cost_exact {n : Nat} (theta : Part n) (L : Nat) :
    classCount theta ^ L ≤
      productList (List.map classCount (List.replicate L theta)) ∧
    productList (List.map classCount (List.replicate L theta)) =
      classCount theta ^ L := by
  constructor
  · rw [chain_product_attained]
    exact Nat.le_refl _
  · exact chain_product_attained theta L

/-! ## Open status for general tree/diamond exactness -/

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

def tree_diamond_exactnessStatus : TheoremStatus := .open

theorem tree_diamond_exactnessStatus_eq :
    tree_diamond_exactnessStatus = .open := rfl

end Relaxation
end NecessaryOrganization
