import NecessaryOrganization.Network

/-!
# NecessaryOrganization.Realization

Local factorization through class quotients, relation assignments, forced
closures, and capacity-free realizability.
-/

namespace NecessaryOrganization
namespace Realization

open Partition Network

/-- Computable local gate factoring `f` through the class count of `m`. -/
def localGate {n : Nat} {α β : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (f : FMap n β) (_h : Refines m f) :
    Fin (classCount m) → β := fun k =>
  let L := (values m).eraseDups
  have hidx : k.val < L.length := k.isLt
  let v := L[k.val]'hidx
  have hmemv : v ∈ values m := List.mem_eraseDups.mp (List.getElem_mem hidx)
  f (repIndex m v hmemv)

theorem localGate_spec {n : Nat} {α β : Type}
    [BEq α] [LawfulBEq α] (m : FMap n α) (f : FMap n β) (h : Refines m f)
    (x : Fin n) : localGate m f h (normalize m x) = f x := by
  let L := (values m).eraseDups
  let idx := List.idxOf (m x) L
  have hmem : m x ∈ L := by
    rw [List.mem_eraseDups]
    exact mem_values m x
  have hidx : idx < L.length := List.idxOf_lt_length_iff.mpr hmem
  have hget : L[idx]'hidx = m x := List.getElem_idxOf hidx
  have hnorm : normalize m x = (⟨idx, hidx⟩ : Fin (classCount m)) := by
    apply Fin.ext
    rfl
  rw [hnorm]
  simp only [localGate]
  have hrep : m (repIndex m (L[idx]'hidx)
      (List.mem_eraseDups.mp (List.getElem_mem hidx))) = m x := by
    have hm := map_repIndex m (L[idx]'hidx)
      (List.mem_eraseDups.mp (List.getElem_mem hidx))
    exact hm.trans hget
  exact (h x _ hrep.symm).symm

theorem local_quotient_factorization {n : Nat} {α β : Type}
    [BEq α] [LawfulBEq α] (m : FMap n α) (f : FMap n β) (h : Refines m f) :
    ∃ g : Fin (classCount m) → β, ∀ x, g (normalize m x) = f x :=
  ⟨localGate m f h, fun x => localGate_spec m f h x⟩

/-- Alias for the local gate built from kernel containment. -/
def localGateOfContainment {n : Nat} {α β : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (f : FMap n β) (h : Refines m f) :=
  localGate m f h

theorem localGateOfContainment_spec {n : Nat} {α β : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (f : FMap n β) (h : Refines m f) (x : Fin n) :
    localGateOfContainment m f h (normalize m x) = f x :=
  localGate_spec m f h x

/-- Relation assignment: message family satisfying vertex and output
constraints, without capacity constraints. -/
structure RelationAssignment {n : Nat} {V E O : Type} (N : Network n V E O) where
  msg : E → Part n
  vertexOK : ∀ (v : V) (e : E), e ∈ N.outEdges v → N.sourceEdge e = false →
    Refines (meetList (List.map msg (N.inEdges v))) (msg e)
  outputOK : ∀ j : O,
    Refines (meetList (List.map msg (N.outputEdges j))) (N.outputKernel j)

def RelationAssignment.toRealization {n : Nat} {V E O : Type} {N : Network n V E O}
    (A : RelationAssignment N)
    (hcap : ∀ e : E, e ∈ N.edges → classCount (A.msg e) ≤ N.cap e) :
    Realization N :=
  { msg := A.msg
    vertexOK := A.vertexOK
    outputOK := A.outputOK
    capOK := hcap }

def relationAssignmentOfRealization {n : Nat} {V E O : Type} {N : Network n V E O}
    (R : Realization N) : RelationAssignment N :=
  { msg := R.msg
    vertexOK := R.vertexOK
    outputOK := R.outputOK }

theorem relationAssignment_realization_iff {n : Nat} {V E O : Type}
    (N : Network n V E O) :
    Realizable N ↔
      ∃ A : RelationAssignment N, ∀ e : E, e ∈ N.edges → classCount (A.msg e) ≤ N.cap e := by
  constructor
  · intro h
    rcases h with ⟨R⟩
    exact ⟨relationAssignmentOfRealization R, R.capOK⟩
  · intro h
    rcases h with ⟨A, hcap⟩
    exact ⟨A.toRealization hcap⟩

theorem realization_cost_eq {n : Nat} {V E O : Type} {N : Network n V E O}
    (A : RelationAssignment N) (hcap : ∀ e : E, e ∈ N.edges → classCount (A.msg e) ≤ N.cap e) :
    totalClasses N (A.toRealization hcap) =
      productList (N.edges.map (fun e => classCount (A.msg e))) := rfl

private theorem refines_foldl_meet_iff {n : Nat} (p init : Part n) (qs : List (Part n)) :
    Refines p (List.foldl meet init qs) ↔
      Refines p init ∧ ∀ q ∈ qs, Refines p q := by
  induction qs generalizing init with
  | nil => simp
  | cons q qs ih =>
    simp only [List.foldl_cons, List.mem_cons, forall_eq_or_imp]
    rw [ih (meet init q), meet_refines_iff p init q]
    constructor
    · intro h
      exact ⟨h.1.1, h.1.2, h.2⟩
    · intro h
      exact ⟨⟨h.1, h.2.1⟩, h.2.2⟩

/-- Forced closure of a finite family of required output kernels: their
common refinement. -/
def forcedClosure {n : Nat} (ls : List (Part n)) : Part n := meetList ls

theorem forcedClosure_refines_iff {n : Nat} (p : Part n) (ls : List (Part n)) :
    Refines p (forcedClosure ls) ↔ ∀ q ∈ ls, Refines p q := by
  cases ls with
  | nil =>
    simp [forcedClosure, meetList, refines_top]
  | cons q qs =>
    simp only [forcedClosure, meetList, List.mem_cons, forall_eq_or_imp]
    rw [refines_foldl_meet_iff p q qs]

theorem forcedClosure_least {n : Nat} {p : Part n} {ls : List (Part n)}
    (h : ∀ q ∈ ls, Refines p q) : Refines p (forcedClosure ls) :=
  (forcedClosure_refines_iff p ls).mpr h

/-- Capacity-free realization structure (no capacity field used). -/
structure CapacityFreeRealization {n : Nat} {V E O : Type} (N : Network n V E O) where
  msg : E → Part n
  vertexOK : ∀ (v : V) (e : E), e ∈ N.outEdges v → N.sourceEdge e = false →
    Refines (meetList (List.map msg (N.inEdges v))) (msg e)
  outputOK : ∀ j : O,
    Refines (meetList (List.map msg (N.outputEdges j))) (N.outputKernel j)

theorem classCount_le_domain {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) : classCount m ≤ n := by
  have hnod := eraseDups_nodup (values m)
  have hsub : (values m).eraseDups ⊆ values m := by
    intro x hx; exact List.mem_eraseDups.mp hx
  have hle := List.Nodup.length_le_of_subset hnod hsub
  simpa [classCount, values, List.length_map, List.length_finRange] using hle

theorem capacityFree_realizable_iff {n : Nat} {V E O : Type}
    (N : Network n V E O) :
    Nonempty (CapacityFreeRealization N) ↔
      Nonempty (Realization { N with cap := fun _ => n }) := by
  constructor
  · intro h
    rcases h with ⟨A⟩
    refine ⟨{ msg := A.msg
              vertexOK := A.vertexOK
              outputOK := A.outputOK
              capOK := ?_ }⟩
    intro e _
    exact classCount_le_domain (A.msg e)
  · intro h
    rcases h with ⟨R⟩
    exact ⟨{ msg := R.msg, vertexOK := R.vertexOK, outputOK := R.outputOK }⟩

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

def capacityFreePartialExtensionStatus : TheoremStatus := .open

theorem capacityFreePartialExtensionStatus_eq :
    capacityFreePartialExtensionStatus = .open := rfl

/-- The partition/relation-assignment equivalence above is not by itself a
full operational DAG-with-executable-local-tables equivalence; that stronger
statement is explicitly open (local single-gate factorization is proved). -/
def operationalDagEquivalenceStatus : TheoremStatus := .open

theorem operationalDagEquivalenceStatus_eq :
    operationalDagEquivalenceStatus = .open := rfl

end Realization
end NecessaryOrganization
